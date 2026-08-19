import os
import uuid
from collections.abc import AsyncGenerator

import psycopg2
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://analytics_app:change-me-locally@db:5432/analytics_test",
)
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-not-for-production-use-only-tests")

from app.core.config import get_settings  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.customer import Customer  # noqa: E402
from app.models.enums import CustomerSegment, OrderStatus, UserRole  # noqa: E402
from app.models.order import Order, OrderItem  # noqa: E402
from app.models.product import Product  # noqa: E402
from app.models.region import Region  # noqa: E402
from app.models.user import User  # noqa: E402

SYNC_ADMIN_URL = "postgresql://analytics_app:change-me-locally@db:5432/analytics"
SYNC_TEST_URL = "postgresql://analytics_app:change-me-locally@db:5432/analytics_test"
TEST_DB_NAME = "analytics_test"


@pytest.fixture(scope="session")
def _test_database_ready():
    """Creates the disposable test database and its schema once per test session, using plain
    sync psycopg2/SQLAlchemy so this setup never touches (or gets bound to) an asyncio event
    loop — each test's own async fixtures then get their own loop-scoped engine below."""
    conn = psycopg2.connect(SYNC_ADMIN_URL)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}")
        cur.execute(f"CREATE DATABASE {TEST_DB_NAME}")
    conn.close()

    sync_engine = create_engine(SYNC_TEST_URL, future=True)
    Base.metadata.create_all(sync_engine)
    sync_engine.dispose()
    yield


@pytest_asyncio.fixture
async def db_session(_test_database_ready) -> AsyncGenerator[AsyncSession, None]:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, future=True)
    connection = await engine.connect()
    trans = await connection.begin()
    session_factory = async_sessionmaker(bind=connection, expire_on_commit=False, autoflush=False)
    session = session_factory()

    # Real commits inside the request happen against a SAVEPOINT so the outer transaction can
    # always be rolled back at the end of the test, keeping tests isolated from each other.
    await connection.begin_nested()

    @event.listens_for(session.sync_session, "after_transaction_end")
    def restart_savepoint(sess, transaction):
        if connection.closed:
            return
        if not connection.in_nested_transaction():
            connection.sync_connection.begin_nested()

    try:
        yield session
    finally:
        await session.close()
        await trans.rollback()
        await connection.close()
        await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def seed_reference_data(db_session: AsyncSession) -> dict:
    region = Region(name="Test Region")
    db_session.add(region)
    await db_session.flush()

    customer = Customer(
        name="Test Customer Co",
        email="customer@test.example",
        segment=CustomerSegment.MID_MARKET,
        region_id=region.id,
        is_active=True,
    )
    db_session.add(customer)

    product = Product(sku="TEST-SKU-1", name="Test Product", category="Analytics", unit_price=100)
    db_session.add(product)
    await db_session.flush()

    users = {}
    for role in UserRole:
        user = User(
            email=f"{role.value.lower()}@test.example",
            password_hash=hash_password("TestPass123!"),
            full_name=f"Test {role.value.title()}",
            role=role,
        )
        db_session.add(user)
        await db_session.flush()
        users[role] = user

    await db_session.commit()
    await db_session.refresh(region)
    await db_session.refresh(customer)
    await db_session.refresh(product)

    return {"region": region, "customer": customer, "product": product, "users": users}


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient, seed_reference_data: dict):
    async def _login(role: UserRole) -> dict[str, str]:
        user = seed_reference_data["users"][role]
        resp = await client.post(
            "/auth/login", json={"email": user.email, "password": "TestPass123!"}
        )
        assert resp.status_code == 200, resp.text
        token = resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _login


async def make_order(
    db_session: AsyncSession,
    *,
    customer: Customer,
    region: Region,
    product: Product,
    order_number: str,
    order_date,
    status: OrderStatus = OrderStatus.DELIVERED,
    quantity: int = 2,
    unit_price=None,
) -> Order:
    order = Order(
        order_number=order_number,
        customer_id=customer.id,
        region_id=region.id,
        order_date=order_date,
        status=status,
    )
    db_session.add(order)
    await db_session.flush()
    db_session.add(
        OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=quantity,
            unit_price=unit_price if unit_price is not None else product.unit_price,
        )
    )
    await db_session.commit()
    return order


@pytest.fixture
def unique_order_number() -> str:
    return f"ORD-{uuid.uuid4().hex[:10].upper()}"
