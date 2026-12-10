from __future__ import annotations
import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any
from sqlalchemy import String, Text, Boolean, Enum, ForeignKey, Numeric, UniqueConstraint, Index, CheckConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel, BaseModelWithSoftDelete


class ProductType(str, enum.Enum):
    RAW_MATERIAL = "raw_material"      # Matière première (café vert, épices en vrac)
    FINISHED_GOOD = "finished_good"    # Produit fini (café torréfié, sachets épices)
    PACKAGING = "packaging"            # Emballage (sacs, boîtes, étiquettes)
    CONSUMABLE = "consumable"          # Consommable (nettoyage, bureau)
    SERVICE = "service"                # Service (transport, formation)


class ProductStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"
    PENDING_APPROVAL = "pending_approval"


class Unit(BaseModelWithSoftDelete):
    __tablename__ = "units"

    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)  # KG, PCS, L, M, BOX
    name_fr: Mapped[str] = mapped_column(String(100), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    symbol_fr: Mapped[str] = mapped_column(String(20), nullable=False)
    symbol_ar: Mapped[str] = mapped_column(String(20), nullable=False)
    symbol_en: Mapped[str] = mapped_column(String(20), nullable=False)
    is_base_unit: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    precision: Mapped[int] = mapped_column(default=3, nullable=False)  # decimal places

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)

    def get_symbol(self, lang: str) -> str:
        return getattr(self, f"symbol_{lang}", self.symbol_fr)

    def __repr__(self):
        return f"<Unit(code={self.code})>"


class Category(BaseModelWithSoftDelete):
    __tablename__ = "categories"

    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_fr: Mapped[str] = mapped_column(String(150), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(150), nullable=False)
    name_en: Mapped[str] = mapped_column(String(150), nullable=False)
    description_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("categories.id"), nullable=True)
    sort_order: Mapped[int] = mapped_column(default=0, nullable=False)
    icon: Mapped[str | None] = mapped_column(String(50), nullable=True)
    color: Mapped[str | None] = mapped_column(String(7), nullable=True)  # hex color

    parent: Mapped["Category | None"] = relationship("Category", remote_side="Category.id", back_populates="children")
    children: Mapped[list["Category"]] = relationship("Category", back_populates="parent")
    products: Mapped[list["Product"]] = relationship("Product", back_populates="category")

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)

    def __repr__(self):
        return f"<Category(code={self.code})>"


class Product(BaseModelWithSoftDelete):
    __tablename__ = "products"

    sku: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    barcode: Mapped[str | None] = mapped_column(String(100), unique=True, index=True, nullable=True)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    description_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Brand (e.g., ARRAOUA for packaged products)
    brand_fr: Mapped[str | None] = mapped_column(String(100), nullable=True)
    brand_ar: Mapped[str | None] = mapped_column(String(100), nullable=True)
    brand_en: Mapped[str | None] = mapped_column(String(100), nullable=True)

    product_type: Mapped[ProductType] = mapped_column(Enum(ProductType), default=ProductType.FINISHED_GOOD, nullable=False)
    status: Mapped[ProductStatus] = mapped_column(Enum(ProductStatus), default=ProductStatus.ACTIVE, nullable=False)

    category_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("categories.id"), nullable=True, index=True)
    base_unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    purchase_unit_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("units.id"), nullable=True)
    sales_unit_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("units.id"), nullable=True)

    # Conversion rates to base unit
    purchase_to_base_rate: Mapped[Decimal] = mapped_column(Numeric(15, 6), default=1, nullable=False)
    sales_to_base_rate: Mapped[Decimal] = mapped_column(Numeric(15, 6), default=1, nullable=False)

    # Pricing (in base unit)
    standard_cost: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)  # Average cost
    standard_price: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)  # Default sale price
    min_sale_price: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)

    # Tax
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)  # TVA %
    tax_exempt: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Inventory control
    track_lots: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)  # Lot/serial tracking
    track_expiry: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)  # Expiration dates
    min_stock_level: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    max_stock_level: Mapped[Decimal | None] = mapped_column(Numeric(15, 3), nullable=True)
    reorder_point: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    reorder_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)

    # Physical
    weight: Mapped[Decimal | None] = mapped_column(Numeric(10, 3), nullable=True)  # kg per base unit
    volume: Mapped[Decimal | None] = mapped_column(Numeric(10, 3), nullable=True)  # m3 per base unit
    dimensions: Mapped[str | None] = mapped_column(String(100), nullable=True)  # LxWxH cm

    # Images
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    image_thumbnail_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Accounting
    expense_account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    revenue_account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    inventory_account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    cogs_account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)

    # Relationships
    category: Mapped["Category | None"] = relationship("Category", back_populates="products")
    base_unit: Mapped["Unit"] = relationship("Unit", foreign_keys=[base_unit_id])
    purchase_unit: Mapped["Unit | None"] = relationship("Unit", foreign_keys=[purchase_unit_id])
    sales_unit: Mapped["Unit | None"] = relationship("Unit", foreign_keys=[sales_unit_id])

    # Variants (for product with attributes like size, color)
    variants: Mapped[list["ProductVariant"]] = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
    supplier_prices: Mapped[list["SupplierProductPrice"]] = relationship("SupplierProductPrice", back_populates="product", cascade="all, delete-orphan")
    customer_prices: Mapped[list["CustomerProductPrice"]] = relationship("CustomerProductPrice", back_populates="product", cascade="all, delete-orphan")
    bom_items: Mapped[list["BOMItem"]] = relationship("BOMItem", foreign_keys="BOMItem.product_id", back_populates="product")
    bom_components: Mapped[list["BOMItem"]] = relationship("BOMItem", foreign_keys="BOMItem.component_id", back_populates="component")

    __table_args__ = (
        Index("ix_products_sku_status", "sku", "status"),
        Index("ix_products_category_status", "category_id", "status"),
        CheckConstraint("standard_cost >= 0", name="ck_products_standard_cost_positive"),
        CheckConstraint("standard_price >= 0", name="ck_products_standard_price_positive"),
    )

    def get_name(self, lang: str) -> str:
        return getattr(self, f"name_{lang}", self.name_fr)

    def __repr__(self):
        return f"<Product(sku={self.sku}, name={self.name_fr})>"


class ProductVariant(BaseModelWithSoftDelete):
    __tablename__ = "product_variants"

    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    sku: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    barcode: Mapped[str | None] = mapped_column(String(100), unique=True, index=True, nullable=True)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)

    attributes: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # {"size": "250g", "roast": "medium"}

    price_adjustment: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)
    cost_adjustment: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    product: Mapped["Product"] = relationship("Product", back_populates="variants")

    __table_args__ = (
        Index("ix_variants_product_active", "product_id", "is_active"),
    )


class SupplierProductPrice(BaseModel):
    __tablename__ = "supplier_product_prices"

    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=True)

    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    min_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=1, nullable=False)
    lead_time_days: Mapped[int] = mapped_column(default=0, nullable=False)

    valid_from: Mapped[datetime] = mapped_column(nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(nullable=True)

    is_preferred: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    supplier: Mapped["Supplier"] = relationship("Supplier", back_populates="product_prices")
    product: Mapped["Product"] = relationship("Product", back_populates="supplier_prices")
    unit: Mapped["Unit"] = relationship("Unit")

    __table_args__ = (
        UniqueConstraint("supplier_id", "product_id", "variant_id", "unit_id", "valid_from", name="uq_supplier_product_price"),
        Index("ix_supplier_price_valid", "supplier_id", "product_id", "valid_from", "valid_until"),
    )


class CustomerProductPrice(BaseModel):
    __tablename__ = "customer_product_prices"

    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    variant_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=True)

    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    min_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=1, nullable=False)

    valid_from: Mapped[datetime] = mapped_column(nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(nullable=True)

    price_type: Mapped[str] = mapped_column(String(20), default="fixed", nullable=False)  # fixed, percentage_discount, margin_based
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="product_prices")
    product: Mapped["Product"] = relationship("Product", back_populates="customer_prices")
    unit: Mapped["Unit"] = relationship("Unit")

    __table_args__ = (
        UniqueConstraint("customer_id", "product_id", "variant_id", "unit_id", "valid_from", name="uq_customer_product_price"),
        Index("ix_customer_price_valid", "customer_id", "product_id", "valid_from", "valid_until"),
    )


# BOM (Bill of Materials) for packaging/production
class BOM(BaseModelWithSoftDelete):
    __tablename__ = "boms"

    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    version: Mapped[int] = mapped_column(default=1, nullable=False)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    description_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    yield_qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=1, nullable=False)  # Output quantity
    yield_unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    estimated_cost: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    product: Mapped["Product"] = relationship("Product", foreign_keys=[product_id])
    yield_unit: Mapped["Unit"] = relationship("Unit")
    items: Mapped[list["BOMItem"]] = relationship("BOMItem", back_populates="bom", cascade="all, delete-orphan")


class BOMItem(BaseModel):
    __tablename__ = "bom_items"

    bom_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("boms.id", ondelete="CASCADE"), nullable=False, index=True)
    component_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False)  # The finished product

    qty: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)  # Qty per 1 unit of output
    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("units.id"), nullable=False)
    waste_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    step_order: Mapped[int] = mapped_column(default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    bom: Mapped["BOM"] = relationship("BOM", back_populates="items")
    component: Mapped["Product"] = relationship("Product", foreign_keys=[component_id], back_populates="bom_components")
    product: Mapped["Product"] = relationship("Product", foreign_keys=[product_id], back_populates="bom_items")
    unit: Mapped["Unit"] = relationship("Unit")

    __table_args__ = (
        UniqueConstraint("bom_id", "component_id", name="uq_bom_component"),
    )


# Import datetime at top
from datetime import datetime
import uuid