from __future__ import annotations
import enum
from decimal import Decimal
from sqlalchemy import String, Text, Boolean, Enum, ForeignKey, Numeric, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel, BaseModelWithSoftDelete
from app.models.product import SupplierProductPrice
from datetime import datetime
import uuid


class SupplierStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLACKLISTED = "blacklisted"
    PENDING_APPROVAL = "pending_approval"


class SupplierType(str, enum.Enum):
    MANUFACTURER = "manufacturer"
    DISTRIBUTOR = "distributor"
    IMPORTER = "importer"
    LOCAL_PRODUCER = "local_producer"
    SERVICE_PROVIDER = "service_provider"


class PaymentTerms(str, enum.Enum):
    CASH = "cash"                    # Comptant
    NET_15 = "net_15"               # 15 jours
    NET_30 = "net_30"               # 30 jours
    NET_45 = "net_45"               # 45 jours
    NET_60 = "net_60"               # 60 jours
    NET_90 = "net_90"               # 90 jours
    ADVANCE_30 = "advance_30"       # 30% avance
    ADVANCE_50 = "advance_50"       # 50% avance
    LETTER_OF_CREDIT = "lc"         # Lettre de crédit


class Supplier(BaseModelWithSoftDelete):
    __tablename__ = "suppliers"

    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    trade_name_fr: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trade_name_ar: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trade_name_en: Mapped[str | None] = mapped_column(String(255), nullable=True)

    supplier_type: Mapped[SupplierType] = mapped_column(Enum(SupplierType), default=SupplierType.DISTRIBUTOR, nullable=False)
    status: Mapped[SupplierStatus] = mapped_column(Enum(SupplierStatus), default=SupplierStatus.PENDING_APPROVAL, nullable=False)

    # Tax & Legal
    tax_id: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)  # ICE / RC
    vat_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    rc_number: Mapped[str | None] = mapped_column(String(50), nullable=True)  # Registre de commerce

    # Contact
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fax: Mapped[str | None] = mapped_column(String(50), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Address
    address_line1: Mapped[str | None] = mapped_column(String(255), nullable=True)
    address_line2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state_province: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    country: Mapped[str] = mapped_column(String(100), default="Maroc", nullable=False)

    # Banking
    bank_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    bank_account: Mapped[str | None] = mapped_column(String(100), nullable=True)
    iban: Mapped[str | None] = mapped_column(String(50), nullable=True)
    swift_bic: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Commercial
    payment_terms: Mapped[PaymentTerms] = mapped_column(Enum(PaymentTerms), default=PaymentTerms.NET_30, nullable=False)
    credit_limit: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)

    # Contacts
    contact_person: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Performance
    rating: Mapped[int] = mapped_column(default=0, nullable=False)  # 0-5
    on_time_delivery_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    quality_rating: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    product_prices: Mapped[list["SupplierProductPrice"]] = relationship("SupplierProductPrice", back_populates="supplier", cascade="all, delete-orphan")
    purchase_orders: Mapped[list["PurchaseOrder"]] = relationship("PurchaseOrder", back_populates="supplier")

    __table_args__ = (
        Index("ix_suppliers_code_status", "code", "status"),
    )

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)

    def __repr__(self):
        return f"<Supplier(code={self.code}, name={self.name_fr})>"


class SupplierContact(BaseModel):
    __tablename__ = "supplier_contacts"

    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Commercial, Comptabilité, Logistique
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    supplier: Mapped["Supplier"] = relationship("Supplier")

    __table_args__ = (
        Index("ix_supplier_contacts_supplier_primary", "supplier_id", "is_primary"),
    )


class SupplierDocument(BaseModel):
    __tablename__ = "supplier_documents"

    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    document_type: Mapped[str] = mapped_column(String(50), nullable=False)  # contract, certification, insurance, other
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int | None] = mapped_column(nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    expiry_date: Mapped[datetime | None] = mapped_column(nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    supplier: Mapped["Supplier"] = relationship("Supplier")

    __table_args__ = (
        Index("ix_supplier_docs_supplier_type", "supplier_id", "document_type"),
    )


# Purchase Order (forward reference for relationship)
class PurchaseOrder(BaseModelWithSoftDelete):
    __tablename__ = "purchase_orders"

    order_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id", ondelete="RESTRICT"), nullable=False, index=True)

    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False)  # draft, sent, confirmed, partial, received, cancelled
    order_date: Mapped[datetime] = mapped_column(nullable=False)
    expected_date: Mapped[datetime | None] = mapped_column(nullable=True)
    confirmed_date: Mapped[datetime | None] = mapped_column(nullable=True)

    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    exchange_rate: Mapped[Decimal] = mapped_column(Numeric(10, 6), default=1, nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    payment_terms: Mapped[PaymentTerms] = mapped_column(Enum(PaymentTerms), nullable=False)
    due_date: Mapped[datetime | None] = mapped_column(nullable=True)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    internal_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    approved_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(nullable=True)

    supplier: Mapped["Supplier"] = relationship("Supplier", back_populates="purchase_orders")
    items: Mapped[list["PurchaseOrderItem"]] = relationship("PurchaseOrderItem", back_populates="order", cascade="all, delete-orphan")
    receipts: Mapped[list["PurchaseReceipt"]] = relationship("PurchaseReceipt", back_populates="order")
    created_by_user: Mapped["User"] = relationship("User", foreign_keys=[created_by_id])

    __table_args__ = (
        Index("ix_purchase_orders_supplier_date", "supplier_id", "order_date"),
        Index("ix_purchase_orders_status_date", "status", "order_date"),
    )


class PurchaseOrderItem(BaseModel):
    __tablename__ = "purchase_order_items"

    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("purchase_orders.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="RESTRICT"), nullable=True)

    line_number: Mapped[int] = mapped_column(default=0, nullable=False)
    description_fr: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description_ar: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description_en: Mapped[str | None] = mapped_column(String(500), nullable=True)

    ordered_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)
    received_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    order: Mapped["PurchaseOrder"] = relationship("PurchaseOrder", back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant")
    unit: Mapped["Unit"] = relationship("Unit")

    __table_args__ = (
        Index("ix_po_items_order_product", "order_id", "product_id"),
    )


class PurchaseReceipt(BaseModelWithSoftDelete):
    __tablename__ = "purchase_receipts"

    receipt_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("purchase_orders.id", ondelete="RESTRICT"), nullable=False, index=True)

    receipt_date: Mapped[datetime] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)  # pending, partial, completed, quality_hold, rejected

    received_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    warehouse_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("warehouses.id"), nullable=True)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)

    order: Mapped["PurchaseOrder"] = relationship("PurchaseOrder", back_populates="receipts")
    items: Mapped[list["PurchaseReceiptItem"]] = relationship("PurchaseReceiptItem", back_populates="receipt", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_purchase_receipts_order_date", "order_id", "receipt_date"),
    )


class PurchaseReceiptItem(BaseModel):
    __tablename__ = "purchase_receipt_items"

    receipt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("purchase_receipts.id", ondelete="CASCADE"), nullable=False, index=True)
    order_item_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("purchase_order_items.id", ondelete="RESTRICT"), nullable=False)

    received_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)
    accepted_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    rejected_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)

    # Lot tracking
    lot_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    expiry_date: Mapped[datetime | None] = mapped_column(nullable=True)
    manufacture_date: Mapped[datetime | None] = mapped_column(nullable=True)

    quality_status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)  # pending, passed, failed, hold
    quality_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    unit_cost: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)  # Actual landed cost

    receipt: Mapped["PurchaseReceipt"] = relationship("PurchaseReceipt", back_populates="items")
    order_item: Mapped["PurchaseOrderItem"] = relationship("PurchaseOrderItem")

    __table_args__ = (
        Index("ix_pr_items_receipt_orderitem", "receipt_id", "order_item_id"),
    )


# Warehouse for receipts
class Warehouse(BaseModelWithSoftDelete):
    __tablename__ = "warehouses"

    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_fr: Mapped[str] = mapped_column(String(150), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(150), nullable=False)
    name_en: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    allow_negative_stock: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    manager_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)

    def __repr__(self):
        return f"<Warehouse(code={self.code})>"


from decimal import Decimal