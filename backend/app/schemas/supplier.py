from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from app.models.supplier import SupplierStatus, SupplierType, PaymentTerms as SupplierPaymentTerms


class SupplierBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Z0-9_-]+$")
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    trade_name_fr: Optional[str] = Field(None, max_length=255)
    trade_name_ar: Optional[str] = Field(None, max_length=255)
    trade_name_en: Optional[str] = Field(None, max_length=255)

    supplier_type: SupplierType = SupplierType.DISTRIBUTOR

    tax_id: Optional[str] = Field(None, max_length=50)
    vat_number: Optional[str] = Field(None, max_length=50)
    rc_number: Optional[str] = Field(None, max_length=50)

    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    fax: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)

    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: str = Field(default="Maroc", max_length=100)

    bank_name: Optional[str] = Field(None, max_length=255)
    bank_account: Optional[str] = Field(None, max_length=100)
    iban: Optional[str] = Field(None, max_length=50)
    swift_bic: Optional[str] = Field(None, max_length=20)

    payment_terms: SupplierPaymentTerms = SupplierPaymentTerms.NET_30
    credit_limit: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=2)
    currency: str = Field(default="MAD", max_length=3)
    discount_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)

    contact_person: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=50)

    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    trade_name_fr: Optional[str] = Field(None, max_length=255)
    trade_name_ar: Optional[str] = Field(None, max_length=255)
    trade_name_en: Optional[str] = Field(None, max_length=255)

    supplier_type: Optional[SupplierType] = None
    status: Optional[SupplierStatus] = None

    tax_id: Optional[str] = Field(None, max_length=50)
    vat_number: Optional[str] = Field(None, max_length=50)
    rc_number: Optional[str] = Field(None, max_length=50)

    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    fax: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)

    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=100)

    bank_name: Optional[str] = Field(None, max_length=255)
    bank_account: Optional[str] = Field(None, max_length=100)
    iban: Optional[str] = Field(None, max_length=50)
    swift_bic: Optional[str] = Field(None, max_length=20)

    payment_terms: Optional[SupplierPaymentTerms] = None
    credit_limit: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=2)
    currency: Optional[str] = Field(None, max_length=3)
    discount_percent: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)

    contact_person: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=50)

    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    is_deleted: Optional[bool] = None


class SupplierResponse(SupplierBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: SupplierStatus
    rating: int
    on_time_delivery_rate: Decimal
    quality_rating: Decimal
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


class SupplierListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name_fr: str
    name_ar: str
    name_en: str
    supplier_type: SupplierType
    status: SupplierStatus
    email: Optional[str]
    phone: Optional[str]
    city: Optional[str]
    country: str
    payment_terms: SupplierPaymentTerms
    credit_limit: Decimal
    rating: int
    on_time_delivery_rate: Decimal
    created_at: datetime


class SupplierContactBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    role: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    is_primary: bool = False
    department: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class SupplierContactCreate(SupplierContactBase):
    supplier_id: str


class SupplierContactUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    is_primary: Optional[bool] = None
    department: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
    is_deleted: Optional[bool] = None


class SupplierContactResponse(SupplierContactBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    supplier_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


# Purchase Order Schemas
class PurchaseOrderItemBase(BaseModel):
    product_id: str
    variant_id: Optional[str] = None
    line_number: int = 0
    description_fr: Optional[str] = Field(None, max_length=500)
    description_ar: Optional[str] = Field(None, max_length=500)
    description_en: Optional[str] = Field(None, max_length=500)
    ordered_qty: Decimal = Field(..., gt=0, max_digits=15, decimal_places=3)
    unit_id: str
    unit_price: Decimal = Field(..., ge=0, max_digits=15, decimal_places=4)
    discount_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    tax_rate: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    notes: Optional[str] = None


class PurchaseOrderItemCreate(PurchaseOrderItemBase):
    pass


class PurchaseOrderItemUpdate(BaseModel):
    ordered_qty: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=3)
    unit_price: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)
    discount_percent: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    tax_rate: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    notes: Optional[str] = None


class PurchaseOrderItemResponse(PurchaseOrderItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    order_id: str
    received_qty: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    line_total: Decimal
    product_sku: Optional[str] = None
    product_name_fr: Optional[str] = None


class PurchaseOrderBase(BaseModel):
    supplier_id: str
    order_date: datetime
    expected_date: Optional[datetime] = None
    currency: str = Field(default="MAD", max_length=3)
    exchange_rate: Decimal = Field(default=Decimal("1"), gt=0, max_digits=10, decimal_places=6)
    payment_terms: SupplierPaymentTerms
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None


class PurchaseOrderCreate(PurchaseOrderBase):
    items: List[PurchaseOrderItemCreate] = Field(..., min_length=1)


class PurchaseOrderUpdate(BaseModel):
    expected_date: Optional[datetime] = None
    currency: Optional[str] = Field(None, max_length=3)
    exchange_rate: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=6)
    payment_terms: Optional[SupplierPaymentTerms] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None
    status: Optional[str] = Field(None, pattern=r"^(draft|sent|confirmed|partial|received|cancelled)$")


class PurchaseOrderResponse(PurchaseOrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    order_number: str
    status: str
    confirmed_date: Optional[datetime]
    subtotal: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    due_date: Optional[datetime]
    created_by_id: str
    approved_by_id: Optional[str]
    approved_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool

    supplier: Optional[SupplierListResponse] = None
    items: List[PurchaseOrderItemResponse] = []


# Purchase Receipt Schemas
class PurchaseReceiptItemBase(BaseModel):
    order_item_id: str
    received_qty: Decimal = Field(..., gt=0, max_digits=15, decimal_places=3)
    lot_number: Optional[str] = Field(None, max_length=100)
    expiry_date: Optional[datetime] = None
    manufacture_date: Optional[datetime] = None
    quality_status: str = Field(default="pending", pattern=r"^(pending|passed|failed|hold)$")
    quality_notes: Optional[str] = None
    unit_cost: Decimal = Field(..., ge=0, max_digits=15, decimal_places=4)


class PurchaseReceiptItemCreate(PurchaseReceiptItemBase):
    pass


class PurchaseReceiptItemResponse(PurchaseReceiptItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    receipt_id: str
    accepted_qty: Decimal
    rejected_qty: Decimal


class PurchaseReceiptBase(BaseModel):
    order_id: str
    receipt_date: datetime
    warehouse_id: Optional[str] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class PurchaseReceiptCreate(PurchaseReceiptBase):
    items: List[PurchaseReceiptItemCreate] = Field(..., min_length=1)


class PurchaseReceiptResponse(PurchaseReceiptBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    receipt_number: str
    status: str
    received_by_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool

    items: List[PurchaseReceiptItemResponse] = []


# Warehouse Schemas
class WarehouseBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Z0-9_-]+$")
    name_fr: str = Field(..., min_length=1, max_length=150)
    name_ar: str = Field(..., min_length=1, max_length=150)
    name_en: str = Field(..., min_length=1, max_length=150)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    is_default: bool = False
    allow_negative_stock: bool = False
    manager_id: Optional[str] = None


class WarehouseCreate(WarehouseBase):
    pass


class WarehouseUpdate(BaseModel):
    name_fr: Optional[str] = Field(None, min_length=1, max_length=150)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=150)
    name_en: Optional[str] = Field(None, min_length=1, max_length=150)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    is_default: Optional[bool] = None
    allow_negative_stock: Optional[bool] = None
    manager_id: Optional[str] = None
    is_deleted: Optional[bool] = None


class WarehouseResponse(WarehouseBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool