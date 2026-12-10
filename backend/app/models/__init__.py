from app.models.base import Base, BaseModel, BaseModelWithSoftDelete, TimestampMixin, UUIDMixin, SoftDeleteMixin
from app.models.user import (
    User,
    UserRole,
    UserStatus,
    RefreshToken,
    Permission,
    ROLE_PERMISSIONS,
    get_permissions_for_role,
    user_has_permission,
)
from app.models.product import (
    Product,
    ProductType,
    ProductStatus,
    ProductVariant,
    Category,
    Unit,
    SupplierProductPrice,
    CustomerProductPrice,
    BOM,
    BOMItem,
)
from app.models.supplier import (
    Supplier,
    SupplierStatus,
    SupplierType,
    PaymentTerms as SupplierPaymentTerms,
    SupplierContact,
    SupplierDocument,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseReceipt,
    PurchaseReceiptItem,
    Warehouse,
)
from app.models.customer import (
    Customer,
    CustomerStatus,
    CustomerType,
    PaymentTerms as CustomerPaymentTerms,
    CustomerAddress,
    CustomerContact,
    CustomerDocument,
    PriceList,
    PriceListItem,
    SalesOrder,
    SalesOrderItem,
    Invoice,
    InvoiceItem,
    Payment,
    CustomerDelivery,
    DeliveryItem,
)
from app.models.accounting import (
    Account,
    AccountType,
    JournalEntry,
    JournalStatus,
    JournalLine,
    AccountingInvoice,
    InvoiceStatus,
    AccountingPayment,
    PaymentStatus,
    PaymentMethod,
)
from app.models.packaging import (
    ProductionBOM as PackagingBOM,
    ProductionBOMItem as PackagingBOMItem,
    BOMStatus,
    ProductionOrder,
    ProductionOrderStatus,
    ProductionPriority,
    WorkCenter,
)
from app.models.deliveries import (
    Delivery as LogisticsDelivery,
    DeliveryStatus,
    Route,
    Vehicle,
    VehicleStatus,
    Driver,
    DriverStatus,
    FuelType,
)
from app.models.audit import (
    AuditLog,
    AuditAction,
    SystemLog,
    Notification,
)
from app.models.inventory import (
    Lot,
    LotStatus,
    StockMovement,
    MovementType,
)

__all__ = [
    # Base
    "Base",
    "BaseModel",
    "BaseModelWithSoftDelete",
    "TimestampMixin",
    "UUIDMixin",
    "SoftDeleteMixin",

    # User
    "User",
    "UserRole",
    "UserStatus",
    "RefreshToken",
    "Permission",
    "ROLE_PERMISSIONS",
    "get_permissions_for_role",
    "user_has_permission",

    # Product
    "Product",
    "ProductType",
    "ProductStatus",
    "ProductVariant",
    "Category",
    "Unit",
    "SupplierProductPrice",
    "CustomerProductPrice",
    "BOM",
    "BOMItem",

    # Supplier
    "Supplier",
    "SupplierStatus",
    "SupplierType",
    "SupplierPaymentTerms",
    "SupplierContact",
    "SupplierDocument",
    "PurchaseOrder",
    "PurchaseOrderItem",
    "PurchaseReceipt",
    "PurchaseReceiptItem",
    "Warehouse",

    # Customer
    "Customer",
    "CustomerStatus",
    "CustomerType",
    "CustomerPaymentTerms",
    "CustomerAddress",
    "CustomerContact",
    "CustomerDocument",
    "PriceList",
    "PriceListItem",
    "SalesOrder",
    "SalesOrderItem",
    "Invoice",
    "InvoiceItem",
    "Payment",
    "CustomerDelivery",
    "DeliveryItem",

    # Accounting
    "Account",
    "AccountType",
    "JournalEntry",
    "JournalStatus",
    "JournalLine",
    "AccountingInvoice",
    "InvoiceStatus",
    "AccountingPayment",
    "PaymentStatus",
    "PaymentMethod",

    # Packaging
    "PackagingBOM",
    "PackagingBOMItem",
    "BOMStatus",
    "ProductionOrder",
    "ProductionOrderStatus",
    "ProductionPriority",
    "WorkCenter",

    # Deliveries
    "LogisticsDelivery",
    "DeliveryStatus",
    "Route",
    "Vehicle",
    "VehicleStatus",
    "Driver",
    "DriverStatus",
    "FuelType",

    # Audit
    "AuditLog",
    "AuditAction",
    "SystemLog",
    "Notification",

    # Inventory
    "Lot",
    "LotStatus",
    "StockMovement",
    "MovementType",
]