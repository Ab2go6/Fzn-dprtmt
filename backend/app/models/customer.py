from __future__ import annotations
import enum
from decimal import Decimal
from sqlalchemy import String, Text, Boolean, Enum, ForeignKey, Numeric, Index, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel, BaseModelWithSoftDelete
from app.models.product import CustomerProductPrice
from datetime import datetime
import uuid


class CustomerStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    PENDING_APPROVAL = "pending_approval"


class CustomerType(str, enum.Enum):
    RETAIL = "retail"              # Particulier / Détail
    WHOLESALE = "wholesale"        # Grossiste
    HORECA = "horeca"              # Hôtels, Restaurants, Cafés
    CORPORATE = "corporate"        # Entreprise / Collectivité
    ONLINE = "online"              # E-commerce
    EXPORT = "export"              # Export


class PaymentTerms(str, enum.Enum):
    CASH = "cash"                    # Comptant
    NET_15 = "net_15"               # 15 jours
    NET_30 = "net_30"               # 30 jours
    NET_45 = "net_45"               # 45 jours
    NET_60 = "net_60"               # 60 jours
    NET_90 = "net_90"               # 90 jours
    PREPAID = "prepaid"              # Prépayé
    COD = "cod"                      # Contre remboursement


class Customer(BaseModelWithSoftDelete):
    __tablename__ = "customers"

    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    trade_name_fr: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trade_name_ar: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trade_name_en: Mapped[str | None] = mapped_column(String(255), nullable=True)

    customer_type: Mapped[CustomerType] = mapped_column(Enum(CustomerType), default=CustomerType.RETAIL, nullable=False)
    status: Mapped[CustomerStatus] = mapped_column(Enum(CustomerStatus), default=CustomerStatus.PENDING_APPROVAL, nullable=False)

    # Tax & Legal
    tax_id: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)  # ICE
    vat_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    rc_number: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Contact
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fax: Mapped[str | None] = mapped_column(String(50), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Billing Address
    billing_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    billing_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    billing_state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    billing_postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    billing_country: Mapped[str] = mapped_column(String(100), default="Maroc", nullable=False)

    # Shipping Address (can be multiple via CustomerAddress)
    shipping_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    shipping_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    shipping_state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    shipping_postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    shipping_country: Mapped[str] = mapped_column(String(100), default="Maroc", nullable=False)

    # Commercial
    payment_terms: Mapped[PaymentTerms] = mapped_column(Enum(PaymentTerms), default=PaymentTerms.CASH, nullable=False)
    credit_limit: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    price_list_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("price_lists.id"), nullable=True)

    # Sales
    sales_rep_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    referral_source: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Performance
    total_orders: Mapped[int] = mapped_column(default=0, nullable=False)
    total_revenue: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    last_order_date: Mapped[datetime | None] = mapped_column(nullable=True)
    avg_payment_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)

    # Risk
    risk_level: Mapped[str] = mapped_column(String(20), default="low", nullable=False)  # low, medium, high
    payment_behavior: Mapped[str] = mapped_column(String(20), default="good", nullable=False)  # good, slow, bad
    blocked_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    internal_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    product_prices: Mapped[list["CustomerProductPrice"]] = relationship("CustomerProductPrice", back_populates="customer", cascade="all, delete-orphan")
    addresses: Mapped[list["CustomerAddress"]] = relationship("CustomerAddress", back_populates="customer", cascade="all, delete-orphan")
    contacts: Mapped[list["CustomerContact"]] = relationship("CustomerContact", back_populates="customer", cascade="all, delete-orphan")
    sales_orders: Mapped[list["SalesOrder"]] = relationship("SalesOrder", back_populates="customer")
    invoices: Mapped[list["Invoice"]] = relationship("Invoice", back_populates="customer")
    deliveries: Mapped[list["CustomerDelivery"]] = relationship("CustomerDelivery", back_populates="customer")

    __table_args__ = (
        Index("ix_customers_code_status", "code", "status"),
        Index("ix_customers_tax_id", "tax_id"),
        Index("ix_customers_sales_rep", "sales_rep_id"),
        CheckConstraint("credit_limit >= 0", name="ck_customers_credit_limit_positive"),
    )

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)

    def __repr__(self):
        return f"<Customer(code={self.code}, name={self.name_fr})>"


class CustomerAddress(BaseModel):
    __tablename__ = "customer_addresses"

    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(100), nullable=False)  # Principal, Entrepôt, Bureau, etc.
    address_line1: Mapped[str] = mapped_column(String(255), nullable=False)
    address_line2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state_province: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    country: Mapped[str] = mapped_column(String(100), default="Maroc", nullable=False)
    is_default_billing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_default_shipping: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    contact_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)  # Livraison instructions

    customer: Mapped["Customer"] = relationship("Customer", back_populates="addresses")

    __table_args__ = (
        Index("ix_customer_addresses_customer_default", "customer_id", "is_default_shipping"),
    )


class CustomerContact(BaseModel):
    __tablename__ = "customer_contacts"

    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Acheteur, Comptable, Gérant
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    receives_invoices: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    receives_orders: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    receives_marketing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="contacts")

    __table_args__ = (
        Index("ix_customer_contacts_customer_primary", "customer_id", "is_primary"),
    )


class CustomerDocument(BaseModel):
    __tablename__ = "customer_documents"

    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    document_type: Mapped[str] = mapped_column(String(50), nullable=False)  # contract, id_card, tax_cert, other
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int | None] = mapped_column(nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    expiry_date: Mapped[datetime | None] = mapped_column(nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship("Customer")

    __table_args__ = (
        Index("ix_customer_docs_customer_type", "customer_id", "document_type"),
    )


# Price Lists
class PriceList(BaseModelWithSoftDelete):
    __tablename__ = "price_lists"

    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_fr: Mapped[str] = mapped_column(String(150), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(150), nullable=False)
    name_en: Mapped[str] = mapped_column(String(150), nullable=False)
    description_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    valid_from: Mapped[datetime] = mapped_column(nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(nullable=True)

    items: Mapped[list["PriceListItem"]] = relationship("PriceListItem", back_populates="price_list", cascade="all, delete-orphan")

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)


class PriceListItem(BaseModel):
    __tablename__ = "price_list_items"

    price_list_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("price_lists.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=True)
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)

    price: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    min_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=1, nullable=False)

    price_list: Mapped["PriceList"] = relationship("PriceList", back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant")
    unit: Mapped["Unit"] = relationship("Unit")

    __table_args__ = (
        UniqueConstraint("price_list_id", "product_id", "variant_id", "unit_id", "min_qty", name="uq_price_list_item"),
    )


# Sales Order
class SalesOrder(BaseModelWithSoftDelete):
    __tablename__ = "sales_orders"

    order_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    address_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("customer_addresses.id"), nullable=True)

    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False)  # draft, confirmed, processing, shipped, delivered, cancelled
    order_date: Mapped[datetime] = mapped_column(nullable=False)
    requested_date: Mapped[datetime | None] = mapped_column(nullable=True)
    confirmed_date: Mapped[datetime | None] = mapped_column(nullable=True)
    promised_date: Mapped[datetime | None] = mapped_column(nullable=True)

    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    exchange_rate: Mapped[Decimal] = mapped_column(Numeric(10, 6), default=1, nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    payment_terms: Mapped[PaymentTerms] = mapped_column(Enum(PaymentTerms), nullable=False)
    due_date: Mapped[datetime | None] = mapped_column(nullable=True)

    sales_rep_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    warehouse_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("warehouses.id"), nullable=True)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    internal_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    delivery_instructions: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    approved_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="sales_orders")
    address: Mapped["CustomerAddress | None"] = relationship("CustomerAddress")
    items: Mapped[list["SalesOrderItem"]] = relationship("SalesOrderItem", back_populates="order", cascade="all, delete-orphan")
    invoices: Mapped[list["Invoice"]] = relationship("Invoice", back_populates="sales_order")
    deliveries: Mapped[list["CustomerDelivery"]] = relationship("CustomerDelivery", back_populates="sales_order")
    logistics_deliveries: Mapped[list["Delivery"]] = relationship("Delivery", back_populates="order")
    created_by_user: Mapped["User"] = relationship("User", foreign_keys=[created_by_id])

    __table_args__ = (
        Index("ix_sales_orders_customer_date", "customer_id", "order_date"),
        Index("ix_sales_orders_status_date", "status", "order_date"),
        Index("ix_sales_orders_rep_date", "sales_rep_id", "order_date"),
    )


class SalesOrderItem(BaseModel):
    __tablename__ = "sales_order_items"

    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sales_orders.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="RESTRICT"), nullable=True)

    line_number: Mapped[int] = mapped_column(default=0, nullable=False)
    description_fr: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description_ar: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description_en: Mapped[str | None] = mapped_column(String(500), nullable=True)

    ordered_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)
    delivered_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    invoiced_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    # Lot reservation
    reserved_lots: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON of lot numbers

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    order: Mapped["SalesOrder"] = relationship("SalesOrder", back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant")
    unit: Mapped["Unit"] = relationship("Unit")

    __table_args__ = (
        Index("ix_so_items_order_product", "order_id", "product_id"),
    )


# Invoice
class Invoice(BaseModelWithSoftDelete):
    __tablename__ = "invoices"

    invoice_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    sales_order_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("sales_orders.id", ondelete="SET NULL"), nullable=True, index=True)

    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False)  # draft, sent, paid, partial, overdue, cancelled, refunded
    invoice_date: Mapped[datetime] = mapped_column(nullable=False)
    due_date: Mapped[datetime] = mapped_column(nullable=False)

    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    exchange_rate: Mapped[Decimal] = mapped_column(Numeric(10, 6), default=1, nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    balance_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    payment_terms: Mapped[PaymentTerms] = mapped_column(Enum(PaymentTerms), nullable=False)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    internal_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="invoices")
    sales_order: Mapped["SalesOrder | None"] = relationship("SalesOrder", back_populates="invoices")
    items: Mapped[list["InvoiceItem"]] = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")
    payments: Mapped[list["Payment"]] = relationship("Payment", back_populates="invoice")

    __table_args__ = (
        Index("ix_invoices_customer_date", "customer_id", "invoice_date"),
        Index("ix_invoices_status_date", "status", "invoice_date"),
        Index("ix_invoices_due_date", "due_date", "status"),
    )


class InvoiceItem(BaseModel):
    __tablename__ = "invoice_items"

    invoice_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False, index=True)
    sales_order_item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("sales_order_items.id"), nullable=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="RESTRICT"), nullable=True)

    line_number: Mapped[int] = mapped_column(default=0, nullable=False)
    description_fr: Mapped[str] = mapped_column(String(500), nullable=False)
    description_ar: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description_en: Mapped[str | None] = mapped_column(String(500), nullable=True)

    qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    # Lot tracking
    lot_numbers: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON array

    invoice: Mapped["Invoice"] = relationship("Invoice", back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant")
    unit: Mapped["Unit"] = relationship("Unit")
    so_item: Mapped["SalesOrderItem | None"] = relationship("SalesOrderItem")

    __table_args__ = (
        Index("ix_invoice_items_invoice_product", "invoice_id", "product_id"),
    )


# Payment
class Payment(BaseModel):
    __tablename__ = "payments"

    payment_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    invoice_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("invoices.id", ondelete="SET NULL"), nullable=True, index=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)

    payment_date: Mapped[datetime] = mapped_column(nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    exchange_rate: Mapped[Decimal] = mapped_column(Numeric(10, 6), default=1, nullable=False)

    payment_method: Mapped[str] = mapped_column(String(50), nullable=False)  # cash, check, transfer, card, mobile
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Check #, transfer ref

    status: Mapped[str] = mapped_column(String(50), default="completed", nullable=False)  # pending, completed, bounced, refunded

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    recorded_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)

    invoice: Mapped["Invoice | None"] = relationship("Invoice", back_populates="payments")
    customer: Mapped["Customer"] = relationship("Customer")
    created_by_user: Mapped["User"] = relationship("User", foreign_keys=[recorded_by_id])

    __table_args__ = (
        Index("ix_payments_customer_date", "customer_id", "payment_date"),
        Index("ix_payments_invoice_date", "invoice_id", "payment_date"),
    )


# Delivery
class CustomerDelivery(BaseModelWithSoftDelete):
    __tablename__ = "customer_deliveries"

    delivery_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    sales_order_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("sales_orders.id", ondelete="SET NULL"), nullable=True, index=True)
    invoice_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("invoices.id", ondelete="SET NULL"), nullable=True, index=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    address_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("customer_addresses.id"), nullable=True)

    status: Mapped[str] = mapped_column(String(50), default="planned", nullable=False)  # planned, assigned, in_transit, delivered, partial, returned, cancelled
    delivery_date: Mapped[datetime] = mapped_column(nullable=False)
    planned_date: Mapped[datetime | None] = mapped_column(nullable=True)
    completed_date: Mapped[datetime | None] = mapped_column(nullable=True)

    driver_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    vehicle_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)  # Future: Vehicle model
    warehouse_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("warehouses.id"), nullable=True)

    notes_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    delivery_instructions: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Proof of delivery
    pod_signature_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    pod_photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    pod_latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), nullable=True)
    pod_longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), nullable=True)
    pod_timestamp: Mapped[datetime | None] = mapped_column(nullable=True)
    pod_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    pod_id_number: Mapped[str | None] = mapped_column(String(50), nullable=True)

    created_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="deliveries")
    sales_order: Mapped["SalesOrder | None"] = relationship("SalesOrder", back_populates="deliveries")
    invoice: Mapped["Invoice | None"] = relationship("Invoice")
    address: Mapped["CustomerAddress | None"] = relationship("CustomerAddress")
    items: Mapped[list["DeliveryItem"]] = relationship("DeliveryItem", back_populates="delivery", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_customer_deliveries_customer_date", "customer_id", "delivery_date"),
        Index("ix_customer_deliveries_driver_date", "driver_id", "delivery_date"),
        Index("ix_customer_deliveries_status_date", "status", "delivery_date"),
    )


class DeliveryItem(BaseModel):
    __tablename__ = "delivery_items"

    delivery_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customer_deliveries.id", ondelete="CASCADE"), nullable=False, index=True)
    sales_order_item_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("sales_order_items.id"), nullable=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="RESTRICT"), nullable=True)

    ordered_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)
    delivered_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    returned_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)

    lot_numbers: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    delivery: Mapped["CustomerDelivery"] = relationship("CustomerDelivery", back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant")
    unit: Mapped["Unit"] = relationship("Unit")
    so_item: Mapped["SalesOrderItem | None"] = relationship("SalesOrderItem")

    __table_args__ = (
        Index("ix_delivery_items_delivery_product", "delivery_id", "product_id"),
    )