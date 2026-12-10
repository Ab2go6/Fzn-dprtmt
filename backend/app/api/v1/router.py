from fastapi import APIRouter

from app.api.v1 import auth, users, products, suppliers, customers, accounting, packaging, deliveries, inventory
from app.api.v1 import dashboard, settings, notifications, audit, reports, roles

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(products.router, prefix="/products", tags=["Products"])
api_router.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers & Purchasing"])
api_router.include_router(customers.router, prefix="/customers", tags=["Customers & Sales"])
api_router.include_router(accounting.router, prefix="/accounting", tags=["Accounting & Finance"])
api_router.include_router(packaging.router, prefix="/packaging", tags=["Packaging & Production"])
api_router.include_router(deliveries.router, prefix="/deliveries", tags=["Deliveries & Logistics"])
api_router.include_router(inventory.router, prefix="/inventory", tags=["Inventory & Stock"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(settings.router, prefix="/settings", tags=["Settings"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(audit.router, prefix="/audit-logs", tags=["Audit Logs"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(roles.router, prefix="/roles", tags=["Roles & Permissions"])