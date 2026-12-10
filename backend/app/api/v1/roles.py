from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User, UserRole, Permission, get_permissions_for_role, ROLE_PERMISSIONS
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.audit_service import AuditService
from uuid import UUID

router = APIRouter(tags=["Roles & Permissions"])


@router.get("")
async def list_roles(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:read")),
):
    """List all roles with their permissions"""
    # Count users per role
    role_counts = {}
    for role in UserRole:
        count_result = await db.execute(
            select(func.count()).select_from(User).where(
                and_(User.role == role, User.is_deleted == False)
            )
        )
        role_counts[role.value] = count_result.scalar() or 0

    roles_data = []
    for role in UserRole:
        permissions = get_permissions_for_role(role)
        roles_data.append({
            "id": role.value,
            "name": role.value,
            "display_name_fr": ROLE_DISPLAY_NAMES[role]["fr"],
            "display_name_ar": ROLE_DISPLAY_NAMES[role]["ar"],
            "display_name_en": ROLE_DISPLAY_NAMES[role]["en"],
            "description_fr": ROLE_DESCRIPTIONS[role]["fr"],
            "description_ar": ROLE_DESCRIPTIONS[role]["ar"],
            "description_en": ROLE_DESCRIPTIONS[role]["en"],
            "permissions": [p.value for p in permissions],
            "permission_count": len(permissions),
            "user_count": role_counts.get(role.value, 0),
            "is_system": True,
        })

    return PaginatedResponse(
        items=roles_data,
        total=len(roles_data),
        page=page,
        page_size=page_size,
        total_pages=1,
        has_next=False,
        has_prev=False,
    )


@router.get("/permissions")
async def list_all_permissions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:read")),
):
    """List all available permissions grouped by category"""
    permissions_by_category = {}
    for perm in Permission:
        category = perm.value.split(":")[0]
        if category not in permissions_by_category:
            permissions_by_category[category] = []
        permissions_by_category[category].append({
            "id": perm.value,
            "name": perm.value,
            "display_name": PERMISSION_DISPLAY_NAMES.get(perm.value, perm.value),
            "description": PERMISSION_DESCRIPTIONS.get(perm.value, ""),
        })

    return [
        {"category": cat, "permissions": perms}
        for cat, perms in permissions_by_category.items()
    ]


@router.get("/{role_id}")
async def get_role(
    role_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:read")),
):
    """Get role details with permissions"""
    try:
        role = UserRole(role_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Role not found")

    permissions = get_permissions_for_role(role)

    # Count users with this role
    count_result = await db.execute(
        select(func.count()).select_from(User).where(
            and_(User.role == role, User.is_deleted == False)
        )
    )
    user_count = count_result.scalar() or 0

    return {
        "id": role.value,
        "name": role.value,
        "display_name_fr": ROLE_DISPLAY_NAMES[role]["fr"],
        "display_name_ar": ROLE_DISPLAY_NAMES[role]["ar"],
        "display_name_en": ROLE_DISPLAY_NAMES[role]["en"],
        "description_fr": ROLE_DESCRIPTIONS[role]["fr"],
        "description_ar": ROLE_DESCRIPTIONS[role]["ar"],
        "description_en": ROLE_DESCRIPTIONS[role]["en"],
        "permissions": [p.value for p in permissions],
        "permission_count": len(permissions),
        "user_count": user_count,
        "is_system": True,
    }


@router.get("/{role_id}/users")
async def get_role_users(
    role_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:read")),
):
    """Get users assigned to a specific role"""
    try:
        role = UserRole(role_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Role not found")

    query = select(User).where(
        and_(User.role == role, User.is_deleted == False)
    ).order_by(User.full_name)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()

    items = [{
        "id": str(u.id),
        "email": u.email,
        "username": u.username,
        "full_name": u.full_name,
        "phone": u.phone,
        "language": u.language,
        "is_active": u.status == UserStatus.ACTIVE,
        "last_login": u.last_login_at.isoformat() if u.last_login_at else None,
        "created_at": u.created_at.isoformat() if u.created_at else None,
    } for u in users]

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


# Display names and descriptions for roles
ROLE_DISPLAY_NAMES = {
    UserRole.SUPER_ADMIN: {"fr": "Super Administrateur", "ar": "مدير عام", "en": "Super Admin"},
    UserRole.ADMIN: {"fr": "Administrateur", "ar": "مسؤول", "en": "Admin"},
    UserRole.MANAGER: {"fr": "Gestionnaire", "ar": "مدير", "en": "Manager"},
    UserRole.SALES: {"fr": "Commercial", "ar": "مبيعات", "en": "Sales"},
    UserRole.WAREHOUSE: {"fr": "Entrepôt", "ar": "مستودع", "en": "Warehouse"},
    UserRole.ACCOUNTING: {"fr": "Comptabilité", "ar": "محاسبة", "en": "Accounting"},
    UserRole.DRIVER: {"fr": "Livreur", "ar": "سائق", "en": "Driver"},
    UserRole.VIEWER: {"fr": "Observateur", "ar": "مشاهد", "en": "Viewer"},
}

ROLE_DESCRIPTIONS = {
    UserRole.SUPER_ADMIN: {"fr": "Accès complet au système", "ar": "وصول كامل للنظام", "en": "Full system access"},
    UserRole.ADMIN: {"fr": "Gestion complète sauf utilisateurs super_admin", "ar": "إدارة كاملة باستثناء مديري النظام", "en": "Full management except super_admin users"},
    UserRole.MANAGER: {"fr": "Gestion opérationnelle (stocks, ventes, achats)", "ar": "إدارة تشغيلية (مخزون، مبيعات، مشتريات)", "en": "Operational management (stock, sales, purchases)"},
    UserRole.SALES: {"fr": "Gestion clients, commandes, livraisons", "ar": "إدارة العملاء، الطلبات، التسليم", "en": "Customer, orders, deliveries management"},
    UserRole.WAREHOUSE: {"fr": "Gestion stock, réceptions, inventaires", "ar": "إدارة المخزون، الاستلام، الجرد", "en": "Stock, receipts, inventory management"},
    UserRole.ACCOUNTING: {"fr": "Comptabilité, factures, paiements, rapports", "ar": "محاسبة، فواتير، مدفوعات، تقارير", "en": "Accounting, invoices, payments, reports"},
    UserRole.DRIVER: {"fr": "Gestion livraisons assignées", "ar": "إدارة التسليمات المعينة", "en": "Assigned deliveries management"},
    UserRole.VIEWER: {"fr": "Lecture seule sur tous les modules", "ar": "قراءة فقط على جميع الوحدات", "en": "Read-only access to all modules"},
}

PERMISSION_DISPLAY_NAMES = {
    "user:create": "Create Users",
    "user:read": "View Users",
    "user:update": "Update Users",
    "user:delete": "Delete Users",
    "product:create": "Create Products",
    "product:read": "View Products",
    "product:update": "Update Products",
    "product:delete": "Delete Products",
    "supplier:create": "Create Suppliers",
    "supplier:read": "View Suppliers",
    "supplier:update": "Update Suppliers",
    "supplier:delete": "Delete Suppliers",
    "customer:create": "Create Customers",
    "customer:read": "View Customers",
    "customer:update": "Update Customers",
    "customer:delete": "Delete Customers",
    "inventory:read": "View Inventory",
    "inventory:adjust": "Adjust Inventory",
    "inventory:transfer": "Transfer Inventory",
    "purchase:create": "Create Purchases",
    "purchase:read": "View Purchases",
    "purchase:approve": "Approve Purchases",
    "sale:create": "Create Sales",
    "sale:read": "View Sales",
    "sale:approve": "Approve Sales",
    "accounting:read": "View Accounting",
    "accounting:write": "Write Accounting",
    "accounting:approve": "Approve Accounting",
    "report:view": "View Reports",
    "report:export": "Export Reports",
    "settings:read": "View Settings",
    "settings:write": "Edit Settings",
}

PERMISSION_DESCRIPTIONS = {
    "user:create": "Create new user accounts",
    "user:read": "View user list and details",
    "user:update": "Modify user information",
    "user:delete": "Delete user accounts",
    "product:create": "Create new products",
    "product:read": "View product catalog",
    "product:update": "Modify product information",
    "product:delete": "Delete products",
    "supplier:create": "Create new suppliers",
    "supplier:read": "View supplier list",
    "supplier:update": "Modify supplier information",
    "supplier:delete": "Delete suppliers",
    "customer:create": "Create new customers",
    "customer:read": "View customer list",
    "customer:update": "Modify customer information",
    "customer:delete": "Delete customers",
    "inventory:read": "View stock levels and movements",
    "inventory:adjust": "Perform stock adjustments",
    "inventory:transfer": "Transfer stock between warehouses",
    "purchase:create": "Create purchase orders",
    "purchase:read": "View purchase orders",
    "purchase:approve": "Approve purchase orders",
    "sale:create": "Create sales orders",
    "sale:read": "View sales orders",
    "sale:approve": "Approve sales orders",
    "accounting:read": "View accounting records",
    "accounting:write": "Create journal entries, invoices",
    "accounting:approve": "Post journal entries, approve invoices",
    "report:view": "View reports and dashboards",
    "report:export": "Export reports to Excel/PDF",
    "settings:read": "View system settings",
    "settings:write": "Modify system settings",
}

# Need to import UserStatus for the query
from app.models.user import UserStatus
from sqlalchemy import and_