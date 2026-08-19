from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import (
    audit,
    auth,
    customers,
    health,
    imports,
    kpis,
    products,
    reports,
    sales,
    users,
    validation,
)
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(
    title="Business Data Analytics & Cloud Dashboard API",
    description=(
        "Trusted business reporting from validated data. Provides ingestion, validation, "
        "KPI computation and role-based access to a synthetic B2B sales warehouse."
    ),
    version="0.1.0",
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(health.router)
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(imports.router, prefix="/imports", tags=["imports"])
app.include_router(validation.router, prefix="/validation", tags=["validation"])
app.include_router(kpis.router, prefix="/kpis", tags=["kpis"])
app.include_router(sales.router, prefix="/sales", tags=["sales"])
app.include_router(customers.router, prefix="/customers", tags=["customers"])
app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(audit.router, prefix="/audit", tags=["audit"])
