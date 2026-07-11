from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.companies import router as companies_router
from app.api.customers import router as customers_router
from app.api.health import router as health_router
from app.api.inventory import router as inventory_router
from app.api.products import router as products_router
from app.api.purchase_orders import router as purchase_orders_router
from app.api.sales_orders import router as sales_orders_router
from app.api.settings import router as settings_router
from app.api.shipping import router as shipping_router
from app.api.users import me_router
from app.api.users import router as users_router
from app.api.vendors import router as vendors_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(companies_router)
    app.include_router(users_router)
    app.include_router(me_router)
    app.include_router(vendors_router)
    app.include_router(products_router)
    app.include_router(purchase_orders_router)
    app.include_router(inventory_router)
    app.include_router(customers_router)
    app.include_router(sales_orders_router)
    app.include_router(shipping_router)
    app.include_router(settings_router)

    return app


app = create_app()
