"""
Deterministic synthetic B2B sales data generator (spec §01 business domain, §04 seed scripts).

Run inside the backend container: `python scripts/seed.py`
Uses a fixed Faker seed so the generated warehouse is identical on every run, which is what
makes `scripts/reset_db.sh` a repeatable reset/seed process (spec §04 database engineering).
"""

import asyncio
import random
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faker import Faker  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.db.session import AsyncSessionLocal, engine  # noqa: E402
from app.models.customer import Customer  # noqa: E402
from app.models.enums import CustomerSegment, OrderStatus, UserRole  # noqa: E402
from app.models.order import Order, OrderItem  # noqa: E402
from app.models.product import Product  # noqa: E402
from app.models.region import Region  # noqa: E402
from app.models.target import Target  # noqa: E402
from app.models.user import User  # noqa: E402

SEED = 20260117
fake = Faker()
Faker.seed(SEED)
random.seed(SEED)

REGION_NAMES = ["North America", "EMEA", "APAC", "LATAM"]
PRODUCT_CATEGORIES = ["Analytics", "Integration", "Security", "Storage", "Support", "Automation"]
DEMO_PASSWORD = "DemoPass123!"

ORDER_STATUS_WEIGHTS = {
    OrderStatus.DELIVERED: 45,
    OrderStatus.CONFIRMED: 20,
    OrderStatus.SHIPPED: 15,
    OrderStatus.PENDING: 12,
    OrderStatus.CANCELLED: 8,
}


# Truncating (rather than dropping/recreating tables) keeps the schema itself owned entirely by
# Alembic migrations — this script only ever resets data, never structure.
TABLES_IN_TRUNCATE_ORDER = [
    "validation_errors",
    "validation_runs",
    "order_items",
    "orders",
    "kpi_snapshots",
    "targets",
    "audit_logs",
    "import_batches",
    "customers",
    "products",
    "regions",
    "users",
]


async def reset_data() -> None:
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE TABLE {', '.join(TABLES_IN_TRUNCATE_ORDER)} CASCADE"))


def first_of_month_n_months_ago(today: date, n: int) -> date:
    month_index = today.month - 1 - n
    year = today.year + month_index // 12
    month = month_index % 12 + 1
    return date(year, month, 1)


def weighted_status() -> OrderStatus:
    statuses = list(ORDER_STATUS_WEIGHTS.keys())
    weights = list(ORDER_STATUS_WEIGHTS.values())
    return random.choices(statuses, weights=weights, k=1)[0]


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        # --- Users: one demo account per role ---
        users = [
            User(
                email="admin@demo.dashboard",
                password_hash=hash_password(DEMO_PASSWORD),
                full_name="Ada Admin",
                role=UserRole.ADMIN,
            ),
            User(
                email="analyst@demo.dashboard",
                password_hash=hash_password(DEMO_PASSWORD),
                full_name="Alex Analyst",
                role=UserRole.ANALYST,
            ),
            User(
                email="manager@demo.dashboard",
                password_hash=hash_password(DEMO_PASSWORD),
                full_name="Morgan Manager",
                role=UserRole.MANAGER,
            ),
        ]
        db.add_all(users)
        await db.flush()

        # --- Regions ---
        regions = [Region(name=name) for name in REGION_NAMES]
        db.add_all(regions)
        await db.flush()

        # --- Customers ---
        segments = list(CustomerSegment)
        customers = []
        for _ in range(60):
            company = fake.unique.company()
            slug = "".join(ch for ch in company.lower() if ch.isalnum())[:20] or fake.unique.uuid4()[:8]
            customers.append(
                Customer(
                    name=company,
                    email=f"contact@{slug}.example",
                    segment=random.choice(segments),
                    region_id=random.choice(regions).id,
                    is_active=random.random() > 0.05,
                )
            )
        db.add_all(customers)
        await db.flush()

        # --- Products ---
        products = []
        for i in range(30):
            category = PRODUCT_CATEGORIES[i % len(PRODUCT_CATEGORIES)]
            products.append(
                Product(
                    sku=f"SKU-{1000 + i}",
                    name=f"{category} {fake.word().capitalize()} {['Standard', 'Pro', 'Enterprise'][i % 3]}",
                    category=category,
                    unit_price=Decimal(random.randrange(500, 25000)) / 100 * 10,
                    is_active=random.random() > 0.05,
                )
            )
        db.add_all(products)
        await db.flush()

        # --- Targets: monthly per region for the last 14 months ---
        today = date.today()
        targets = []
        for months_ago in range(14, -1, -1):
            period = first_of_month_n_months_ago(today, months_ago)
            for region in regions:
                targets.append(
                    Target(
                        region_id=region.id,
                        period=period,
                        target_revenue=Decimal(random.randrange(80_000, 220_000)),
                    )
                )
        db.add_all(targets)
        await db.flush()

        # --- Orders + order items: ~800 orders over the last 14 months ---
        order_number_seq = 1
        active_customers = [c for c in customers if c.is_active]
        active_products = [p for p in products if p.is_active]

        for _ in range(800):
            customer = random.choice(active_customers)
            days_ago = random.randrange(0, 14 * 30)
            order_date = today - timedelta(days=days_ago)
            order = Order(
                order_number=f"ORD-{order_number_seq:06d}",
                customer_id=customer.id,
                region_id=customer.region_id,
                order_date=order_date,
                status=weighted_status(),
            )
            order_number_seq += 1
            db.add(order)
            await db.flush()

            for product in random.sample(active_products, k=random.randint(1, 4)):
                db.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=random.randint(1, 20),
                        unit_price=product.unit_price,
                    )
                )

        await db.commit()
        print(f"Seeded {len(users)} users, {len(regions)} regions, {len(customers)} customers, "
              f"{len(products)} products, {len(targets)} targets, 800 orders.")
        print(f"Demo login password for all seeded users: {DEMO_PASSWORD}")


async def main() -> None:
    await reset_data()
    await seed()


if __name__ == "__main__":
    asyncio.run(main())
