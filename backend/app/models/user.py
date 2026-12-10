import enum
import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, Enum, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel, BaseModelWithSoftDelete


class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MANAGER = "manager"
    SALES = "sales"
    WAREHOUSE = "warehouse"
    ACCOUNTING = "accounting"
    DRIVER = "driver"
    VIEWER = "viewer"


class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    LOCKED = "locked"


class User(BaseModelWithSoftDelete):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.VIEWER, nullable=False)
    status: Mapped[UserStatus] = mapped_column(Enum(UserStatus), default=UserStatus.PENDING, nullable=False)

    language: Mapped[str] = mapped_column(String(10), default="fr", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="Africa/Casablanca", nullable=False)

    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    last_login_at: Mapped[datetime | None] = mapped_column(nullable=True)
    failed_login_attempts: Mapped[int] = mapped_column(default=0, nullable=False)
    locked_until: Mapped[datetime | None] = mapped_column(nullable=True)

    # Relationships
    created_entities: Mapped[list["AuditLog"]] = relationship(
        "AuditLog", foreign_keys="AuditLog.user_id", back_populates="user"
    )

    __table_args__ = (
        Index("ix_users_email_status", "email", "status"),
        Index("ix_users_username_status", "username", "status"),
    )

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"


class RefreshToken(BaseModel):
    __tablename__ = "refresh_tokens"

    token_hash: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(nullable=False)
    revoked: Mapped[bool] = mapped_column(default=False, nullable=False)
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)

    user: Mapped["User"] = relationship("User")

    __table_args__ = (
        Index("ix_refresh_tokens_user_expires", "user_id", "expires_at"),
    )


class Permission(str, enum.Enum):
    # Users
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    # Products
    PRODUCT_CREATE = "product:create"
    PRODUCT_READ = "product:read"
    PRODUCT_UPDATE = "product:update"
    PRODUCT_DELETE = "product:delete"

    # Suppliers
    SUPPLIER_CREATE = "supplier:create"
    SUPPLIER_READ = "supplier:read"
    SUPPLIER_UPDATE = "supplier:update"
    SUPPLIER_DELETE = "supplier:delete"

    # Customers
    CUSTOMER_CREATE = "customer:create"
    CUSTOMER_READ = "customer:read"
    CUSTOMER_UPDATE = "customer:update"
    CUSTOMER_DELETE = "customer:delete"

    # Inventory
    INVENTORY_READ = "inventory:read"
    INVENTORY_ADJUST = "inventory:adjust"
    INVENTORY_TRANSFER = "inventory:transfer"

    # Purchasing
    PURCHASE_CREATE = "purchase:create"
    PURCHASE_READ = "purchase:read"
    PURCHASE_APPROVE = "purchase:approve"

    # Sales
    SALE_CREATE = "sale:create"
    SALE_READ = "sale:read"
    SALE_APPROVE = "sale:approve"

    # Accounting
    ACCOUNTING_READ = "accounting:read"
    ACCOUNTING_WRITE = "accounting:write"
    ACCOUNTING_APPROVE = "accounting:approve"

    # Reports
    REPORT_VIEW = "report:view"
    REPORT_EXPORT = "report:export"

    # Settings
    SETTINGS_READ = "settings:read"
    SETTINGS_WRITE = "settings:write"


ROLE_PERMISSIONS: dict[UserRole, set[Permission]] = {
    UserRole.SUPER_ADMIN: {p for p in Permission},
    UserRole.ADMIN: {
        Permission.USER_CREATE, Permission.USER_READ, Permission.USER_UPDATE,
        Permission.PRODUCT_CREATE, Permission.PRODUCT_READ, Permission.PRODUCT_UPDATE, Permission.PRODUCT_DELETE,
        Permission.SUPPLIER_CREATE, Permission.SUPPLIER_READ, Permission.SUPPLIER_UPDATE, Permission.SUPPLIER_DELETE,
        Permission.CUSTOMER_CREATE, Permission.CUSTOMER_READ, Permission.CUSTOMER_UPDATE, Permission.CUSTOMER_DELETE,
        Permission.INVENTORY_READ, Permission.INVENTORY_ADJUST, Permission.INVENTORY_TRANSFER,
        Permission.PURCHASE_CREATE, Permission.PURCHASE_READ, Permission.PURCHASE_APPROVE,
        Permission.SALE_CREATE, Permission.SALE_READ, Permission.SALE_APPROVE,
        Permission.ACCOUNTING_READ, Permission.ACCOUNTING_WRITE, Permission.ACCOUNTING_APPROVE,
        Permission.REPORT_VIEW, Permission.REPORT_EXPORT,
        Permission.SETTINGS_READ, Permission.SETTINGS_WRITE,
    },
    UserRole.MANAGER: {
        Permission.USER_READ,
        Permission.PRODUCT_CREATE, Permission.PRODUCT_READ, Permission.PRODUCT_UPDATE,
        Permission.SUPPLIER_CREATE, Permission.SUPPLIER_READ, Permission.SUPPLIER_UPDATE,
        Permission.CUSTOMER_CREATE, Permission.CUSTOMER_READ, Permission.CUSTOMER_UPDATE,
        Permission.INVENTORY_READ, Permission.INVENTORY_ADJUST, Permission.INVENTORY_TRANSFER,
        Permission.PURCHASE_CREATE, Permission.PURCHASE_READ, Permission.PURCHASE_APPROVE,
        Permission.SALE_CREATE, Permission.SALE_READ, Permission.SALE_APPROVE,
        Permission.ACCOUNTING_READ, Permission.REPORT_VIEW, Permission.REPORT_EXPORT,
    },
    UserRole.SALES: {
        Permission.PRODUCT_READ,
        Permission.CUSTOMER_CREATE, Permission.CUSTOMER_READ, Permission.CUSTOMER_UPDATE,
        Permission.INVENTORY_READ,
        Permission.SALE_CREATE, Permission.SALE_READ,
        Permission.REPORT_VIEW,
    },
    UserRole.WAREHOUSE: {
        Permission.PRODUCT_READ,
        Permission.SUPPLIER_READ,
        Permission.INVENTORY_READ, Permission.INVENTORY_ADJUST, Permission.INVENTORY_TRANSFER,
        Permission.PURCHASE_READ,
        Permission.SALE_READ,
    },
    UserRole.ACCOUNTING: {
        Permission.PRODUCT_READ,
        Permission.SUPPLIER_READ,
        Permission.CUSTOMER_READ,
        Permission.PURCHASE_READ,
        Permission.SALE_READ,
        Permission.ACCOUNTING_READ, Permission.ACCOUNTING_WRITE, Permission.ACCOUNTING_APPROVE,
        Permission.REPORT_VIEW, Permission.REPORT_EXPORT,
    },
    UserRole.DRIVER: {
        Permission.SALE_READ,
    },
    UserRole.VIEWER: {
        Permission.PRODUCT_READ,
        Permission.SUPPLIER_READ,
        Permission.CUSTOMER_READ,
        Permission.INVENTORY_READ,
        Permission.PURCHASE_READ,
        Permission.SALE_READ,
        Permission.REPORT_VIEW,
    },
}


def get_permissions_for_role(role: UserRole) -> set[Permission]:
    return ROLE_PERMISSIONS.get(role, set())


def user_has_permission(user_role: UserRole, permission: Permission) -> bool:
    return permission in get_permissions_for_role(user_role)