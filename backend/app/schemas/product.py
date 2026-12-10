from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict, field_validator
from app.models.product import ProductType, ProductStatus


class UnitBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_]+$")
    name_fr: str = Field(..., min_length=1, max_length=100)
    name_ar: str = Field(..., min_length=1, max_length=100)
    name_en: str = Field(..., min_length=1, max_length=100)
    symbol_fr: str = Field(..., min_length=1, max_length=20)
    symbol_ar: str = Field(..., min_length=1, max_length=20)
    symbol_en: str = Field(..., min_length=1, max_length=20)
    is_base_unit: bool = False
    precision: int = Field(default=3, ge=0, le=6)


class UnitCreate(UnitBase):
    pass


class UnitUpdate(BaseModel):
    name_fr: Optional[str] = Field(None, min_length=1, max_length=100)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=100)
    name_en: Optional[str] = Field(None, min_length=1, max_length=100)
    symbol_fr: Optional[str] = Field(None, min_length=1, max_length=20)
    symbol_ar: Optional[str] = Field(None, min_length=1, max_length=20)
    symbol_en: Optional[str] = Field(None, min_length=1, max_length=20)
    is_base_unit: Optional[bool] = None
    precision: Optional[int] = Field(None, ge=0, le=6)
    is_deleted: Optional[bool] = None


class UnitResponse(UnitBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


class CategoryBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Z0-9_]+$")
    name_fr: str = Field(..., min_length=1, max_length=150)
    name_ar: str = Field(..., min_length=1, max_length=150)
    name_en: str = Field(..., min_length=1, max_length=150)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    parent_id: Optional[str] = None
    sort_order: int = 0
    icon: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name_fr: Optional[str] = Field(None, min_length=1, max_length=150)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=150)
    name_en: Optional[str] = Field(None, min_length=1, max_length=150)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    parent_id: Optional[str] = None
    sort_order: Optional[int] = None
    icon: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    is_deleted: Optional[bool] = None


class CategoryResponse(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool
    children: List["CategoryResponse"] = []


CategoryResponse.model_rebuild()


class ProductBase(BaseModel):
    sku: str = Field(..., min_length=1, max_length=100)
    barcode: Optional[str] = Field(None, max_length=100)
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None

    product_type: ProductType = ProductType.FINISHED_GOOD

    category_id: Optional[str] = None
    base_unit_id: str
    purchase_unit_id: Optional[str] = None
    sales_unit_id: Optional[str] = None

    purchase_to_base_rate: Decimal = Field(default=Decimal("1"), gt=0, max_digits=15, decimal_places=6)
    sales_to_base_rate: Decimal = Field(default=Decimal("1"), gt=0, max_digits=15, decimal_places=6)

    standard_cost: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=4)
    standard_price: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=4)
    min_sale_price: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=4)

    tax_rate: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    tax_exempt: bool = False

    track_lots: bool = True
    track_expiry: bool = True
    min_stock_level: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=3)
    max_stock_level: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)
    reorder_point: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=3)
    reorder_qty: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=3)

    weight: Optional[Decimal] = Field(None, ge=0, max_digits=10, decimal_places=3)
    volume: Optional[Decimal] = Field(None, ge=0, max_digits=10, decimal_places=3)
    dimensions: Optional[str] = Field(None, max_length=100)

    image_url: Optional[str] = Field(None, max_length=500)
    image_thumbnail_url: Optional[str] = Field(None, max_length=500)

    expense_account_id: Optional[str] = None
    revenue_account_id: Optional[str] = None
    inventory_account_id: Optional[str] = None
    cogs_account_id: Optional[str] = None


class ProductCreate(ProductBase):
    @field_validator("barcode")
    @classmethod
    def validate_barcode(cls, v: Optional[str]) -> Optional[str]:
        if v and not v.strip():
            return None
        return v


class ProductUpdate(BaseModel):
    sku: Optional[str] = Field(None, min_length=1, max_length=100)
    barcode: Optional[str] = Field(None, max_length=100)
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None

    product_type: Optional[ProductType] = None
    status: Optional[ProductStatus] = None

    category_id: Optional[str] = None
    base_unit_id: Optional[str] = None
    purchase_unit_id: Optional[str] = None
    sales_unit_id: Optional[str] = None

    purchase_to_base_rate: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=6)
    sales_to_base_rate: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=6)

    standard_cost: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)
    standard_price: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)
    min_sale_price: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)

    tax_rate: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    tax_exempt: Optional[bool] = None

    track_lots: Optional[bool] = None
    track_expiry: Optional[bool] = None
    min_stock_level: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)
    max_stock_level: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)
    reorder_point: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)
    reorder_qty: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)

    weight: Optional[Decimal] = Field(None, ge=0, max_digits=10, decimal_places=3)
    volume: Optional[Decimal] = Field(None, ge=0, max_digits=10, decimal_places=3)
    dimensions: Optional[str] = Field(None, max_length=100)

    image_url: Optional[str] = Field(None, max_length=500)
    image_thumbnail_url: Optional[str] = Field(None, max_length=500)

    expense_account_id: Optional[str] = None
    revenue_account_id: Optional[str] = None
    inventory_account_id: Optional[str] = None
    cogs_account_id: Optional[str] = None

    is_deleted: Optional[bool] = None


class ProductVariantBase(BaseModel):
    sku: str = Field(..., min_length=1, max_length=100)
    barcode: Optional[str] = Field(None, max_length=100)
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    attributes: Dict[str, str] = Field(default_factory=dict)
    price_adjustment: Decimal = Field(default=Decimal("0"), max_digits=15, decimal_places=4)
    cost_adjustment: Decimal = Field(default=Decimal("0"), max_digits=15, decimal_places=4)
    is_active: bool = True


class ProductVariantCreate(ProductVariantBase):
    product_id: str


class ProductVariantUpdate(BaseModel):
    sku: Optional[str] = Field(None, min_length=1, max_length=100)
    barcode: Optional[str] = Field(None, max_length=100)
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    attributes: Optional[Dict[str, str]] = None
    price_adjustment: Optional[Decimal] = Field(None, max_digits=15, decimal_places=4)
    cost_adjustment: Optional[Decimal] = Field(None, max_digits=15, decimal_places=4)
    is_active: Optional[bool] = None
    is_deleted: Optional[bool] = None


class ProductVariantResponse(ProductVariantBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: ProductStatus
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool

    # Computed fields
    category: Optional[CategoryResponse] = None
    base_unit: Optional[UnitResponse] = None
    purchase_unit: Optional[UnitResponse] = None
    sales_unit: Optional[UnitResponse] = None
    variants: List[ProductVariantResponse] = []


ProductResponse.model_rebuild()


class ProductListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    sku: str
    barcode: Optional[str]
    name_fr: str
    name_ar: str
    name_en: str
    product_type: ProductType
    status: ProductStatus
    category_id: Optional[str]
    category_name_fr: Optional[str] = None
    standard_cost: Decimal
    standard_price: Decimal
    tax_rate: Decimal
    min_stock_level: Decimal
    current_stock: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime