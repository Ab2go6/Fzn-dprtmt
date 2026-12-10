from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from app.models.customer import CustomerStatus, CustomerType, PaymentTerms as CustomerPaymentTerms


class CustomerBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Z0-9_-]+$")
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    trade_name_fr: Optional[str] = Field(None, max_length=255)
    trade_name_ar: Optional[str] = Field(None, max_length=255)
    trade_name_en: Optional[str] = Field(None, max_length=255)

    customer_type: CustomerType = CustomerType.RETAIL

    tax_id: Optional[str] = Field(None, max_length=50)
    vat_number: Optional[str] = Field(None, max_length=50)
    rc_number: Optional[str] = Field(None, max_length=50)

    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    fax: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)

    billing_address: Optional[str] = None
    billing_city: Optional[str] = Field(None, max_length=100)
    billing_state: Optional[str] = Field(None, max_length=100)
    billing_postal_code: Optional[str] = Field(None, max_length=20)
    billing_country: str = Field(default="Maroc", max_length=100)

    shipping_address: Optional[str] = None
    shipping_city: Optional[str] = Field(None, max_length=100)
    shipping_state: Optional[str] = Field(None, max_length=100)
    shipping_postal_code: Optional[str] = Field(None, max_length=20)
    shipping_country: str = Field(default="Maroc", max_length=100)

    payment_terms: CustomerPaymentTerms = CustomerPaymentTerms.CASH
    credit_limit: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=2)
    currency: str = Field(default="MAD", max_length=3)
    discount_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    price_list_id: Optional[str] = None

    sales_rep_id: Optional[str] = None
    referral_source: Optional[str] = Field(None, max_length=100)

    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    trade_name_fr: Optional[str] = Field(None, max_length=255)
    trade_name_ar: Optional[str] = Field(None, max_length=255)
    trade_name_en: Optional[str] = Field(None, max_length=255)

    customer_type: Optional[CustomerType] = None
    status: Optional[CustomerStatus] = None

    tax_id: Optional[str] = Field(None, max_length=50)
    vat_number: Optional[str] = Field(None, max_length=50)
    rc_number: Optional[str] = Field(None, max_length=50)

    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    fax: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)

    billing_address: Optional[str] = None
    billing_city: Optional[str] = Field(None, max_length=100)
    billing_state: Optional[str] = Field(None, max_length=100)
    billing_postal_code: Optional[str] = Field(None, max_length=20)
    billing_country: Optional[str] = Field(None, max_length=100)

    shipping_address: Optional[str] = None
    shipping_city: Optional[str] = Field(None, max_length=100)
    shipping_state: Optional[str] = Field(None, max_length=100)
    shipping_postal_code: Optional[str] = Field(None, max_length=20)
    shipping_country: Optional[str] = Field(None, max_length=100)

    payment_terms: Optional[CustomerPaymentTerms] = None
    credit_limit: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=2)
    currency: Optional[str] = Field(None, max_length=3)
    discount_percent: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    price_list_id: Optional[str] = None

    sales_rep_id: Optional[str] = None
    referral_source: Optional[str] = Field(None, max_length=100)

    risk_level: Optional[str] = Field(None, pattern=r"^(low|medium|high)$")
    payment_behavior: Optional[str] = Field(None, pattern=r"^(good|slow|bad)$")
    blocked_reason: Optional[str] = None

    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None
    is_deleted: Optional[bool] = None


class CustomerResponse(CustomerBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: CustomerStatus
    total_orders: int
    total_revenue: Decimal
    last_order_date: Optional[datetime]
    avg_payment_days: Decimal
    risk_level: str
    payment_behavior: str
    blocked_reason: Optional[str]
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


class CustomerListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name_fr: str
    name_ar: str
    name_en: str
    customer_type: CustomerType
    status: CustomerStatus
    email: Optional[str]
    phone: Optional[str]
    city: Optional[str]
    country: str
    payment_terms: CustomerPaymentTerms
    credit_limit: Decimal
    total_revenue: Decimal
    risk_level: str
    created_at: datetime


class CustomerAddressBase(BaseModel):
    label: str = Field(..., min_length=1, max_length=100)
    address_line1: str = Field(..., min_length=1, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: str = Field(..., min_length=1, max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: str = Field(default="Maroc", max_length=100)
    is_default_billing: bool = False
    is_default_shipping: bool = False
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_phone: Optional[str] = Field(None, max_length=50)
    instructions: Optional[str] = None


class CustomerAddressCreate(CustomerAddressBase):
    customer_id: str


class CustomerAddressUpdate(BaseModel):
    label: Optional[str] = Field(None, min_length=1, max_length=100)
    address_line1: Optional[str] = Field(None, min_length=1, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=100)
    is_default_billing: Optional[bool] = None
    is_default_shipping: Optional[bool] = None
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_phone: Optional[str] = Field(None, max_length=50)
    instructions: Optional[str] = None
    is_deleted: Optional[bool] = None


class CustomerAddressResponse(CustomerAddressBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    customer_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


class CustomerContactBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    role: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    is_primary: bool = False
    department: Optional[str] = Field(None, max_length=100)
    receives_invoices: bool = False
    receives_orders: bool = False
    receives_marketing: bool = False
    notes: Optional[str] = None


class CustomerContactCreate(CustomerContactBase):
    customer_id: str


class CustomerContactUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    is_primary: Optional[bool] = None
    department: Optional[str] = Field(None, max_length=100)
    receives_invoices: Optional[bool] = None
    receives_orders: Optional[bool] = None
    receives_marketing: Optional[bool] = None
    notes: Optional[str] = None
    is_deleted: Optional[bool] = None


class CustomerContactResponse(CustomerContactBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    customer_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool


# Price List Schemas
class PriceListBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Z0-9_-]+$")
    name_fr: str = Field(..., min_length=1, max_length=150)
    name_ar: str = Field(..., min_length=1, max_length=150)
    name_en: str = Field(..., min_length=1, max_length=150)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    currency: str = Field(default="MAD", max_length=3)
    is_default: bool = False
    valid_from: datetime
    valid_until: Optional[datetime] = None


class PriceListCreate(PriceListBase):
    pass


class PriceListUpdate(BaseModel):
    name_fr: Optional[str] = Field(None, min_length=1, max_length=150)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=150)
    name_en: Optional[str] = Field(None, min_length=1, max_length=150)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    currency: Optional[str] = Field(None, max_length=3)
    is_default: Optional[bool] = None
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    is_deleted: Optional[bool] = None


class PriceListResponse(PriceListBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool
    items_count: int = 0


class PriceListItemBase(BaseModel):
    product_id: str
    variant_id: Optional[str] = None
    unit_id: str
    price: Decimal = Field(..., ge=0, max_digits=15, decimal_places=4)
    min_qty: Decimal = Field(default=Decimal("1"), gt=0, max_digits=15, decimal_places=3)


class PriceListItemCreate(PriceListItemBase):
    price_list_id: str


class PriceListItemUpdate(BaseModel):
    price: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)
    min_qty: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=3)


class PriceListItemResponse(PriceListItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    price_list_id: str
    created_at: datetime
    updated_at: datetime


# Sales Order Schemas
class SalesOrderItemBase(BaseModel):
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


class SalesOrderItemCreate(SalesOrderItemBase):
    pass


class SalesOrderItemUpdate(BaseModel):
    ordered_qty: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=3)
    unit_price: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)
    discount_percent: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    tax_rate: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    notes: Optional[str] = None


class SalesOrderItemResponse(SalesOrderItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    order_id: str
    delivered_qty: Decimal
    invoiced_qty: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    line_total: Decimal
    product_sku: Optional[str] = None
    product_name_fr: Optional[str] = None


class SalesOrderBase(BaseModel):
    customer_id: str
    address_id: Optional[str] = None
    order_date: datetime
    requested_date: Optional[datetime] = None
    currency: str = Field(default="MAD", max_length=3)
    exchange_rate: Decimal = Field(default=Decimal("1"), gt=0, max_digits=10, decimal_places=6)
    payment_terms: CustomerPaymentTerms
    sales_rep_id: Optional[str] = None
    warehouse_id: Optional[str] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None
    delivery_instructions: Optional[str] = None


class SalesOrderCreate(SalesOrderBase):
    items: List[SalesOrderItemCreate] = Field(..., min_length=1)


class SalesOrderUpdate(BaseModel):
    address_id: Optional[str] = None
    requested_date: Optional[datetime] = None
    currency: Optional[str] = Field(None, max_length=3)
    exchange_rate: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=6)
    payment_terms: Optional[CustomerPaymentTerms] = None
    sales_rep_id: Optional[str] = None
    warehouse_id: Optional[str] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None
    delivery_instructions: Optional[str] = None
    status: Optional[str] = Field(None, pattern=r"^(draft|confirmed|processing|shipped|delivered|cancelled)$")


class SalesOrderResponse(SalesOrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    order_number: str
    status: str
    confirmed_date: Optional[datetime]
    promised_date: Optional[datetime]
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

    customer: Optional[CustomerListResponse] = None
    address: Optional[CustomerAddressResponse] = None
    items: List[SalesOrderItemResponse] = []


# Invoice Schemas
class InvoiceItemBase(BaseModel):
    product_id: str
    variant_id: Optional[str] = None
    line_number: int = 0
    description_fr: str = Field(..., min_length=1, max_length=500)
    description_ar: Optional[str] = Field(None, max_length=500)
    description_en: Optional[str] = Field(None, max_length=500)
    qty: Decimal = Field(..., gt=0, max_digits=15, decimal_places=3)
    unit_id: str
    unit_price: Decimal = Field(..., ge=0, max_digits=15, decimal_places=4)
    discount_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    tax_rate: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    lot_numbers: Optional[str] = None


class InvoiceItemCreate(InvoiceItemBase):
    sales_order_item_id: Optional[str] = None


class InvoiceItemUpdate(BaseModel):
    qty: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=3)
    unit_price: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=4)
    discount_percent: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    tax_rate: Optional[Decimal] = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    description_fr: Optional[str] = Field(None, min_length=1, max_length=500)
    description_ar: Optional[str] = Field(None, max_length=500)
    description_en: Optional[str] = Field(None, max_length=500)
    lot_numbers: Optional[str] = None


class InvoiceItemResponse(InvoiceItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    invoice_id: str
    discount_amount: Decimal
    tax_amount: Decimal
    line_total: Decimal
    product_sku: Optional[str] = None


class InvoiceBase(BaseModel):
    customer_id: str
    sales_order_id: Optional[str] = None
    invoice_date: datetime
    due_date: datetime
    currency: str = Field(default="MAD", max_length=3)
    exchange_rate: Decimal = Field(default=Decimal("1"), gt=0, max_digits=10, decimal_places=6)
    payment_terms: CustomerPaymentTerms
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    items: List[InvoiceItemCreate] = Field(..., min_length=1)


class InvoiceUpdate(BaseModel):
    due_date: Optional[datetime] = None
    currency: Optional[str] = Field(None, max_length=3)
    exchange_rate: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=6)
    payment_terms: Optional[CustomerPaymentTerms] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None
    status: Optional[str] = Field(None, pattern=r"^(draft|sent|paid|partial|overdue|cancelled|refunded)$")


class InvoiceResponse(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    invoice_number: str
    status: str
    subtotal: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    paid_amount: Decimal
    balance_amount: Decimal
    sent_at: Optional[datetime]
    paid_at: Optional[datetime]
    created_by_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool

    customer: Optional[CustomerListResponse] = None
    sales_order: Optional[SalesOrderResponse] = None
    items: List[InvoiceItemResponse] = []


# Payment Schemas
class PaymentBase(BaseModel):
    invoice_id: Optional[str] = None
    customer_id: str
    payment_date: datetime
    amount: Decimal = Field(..., gt=0, max_digits=15, decimal_places=2)
    currency: str = Field(default="MAD", max_length=3)
    exchange_rate: Decimal = Field(default=Decimal("1"), gt=0, max_digits=10, decimal_places=6)
    payment_method: str = Field(..., pattern=r"^(cash|check|transfer|card|mobile|other)$")
    reference: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class PaymentCreate(PaymentBase):
    pass


class PaymentResponse(PaymentBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    payment_number: str
    status: str
    recorded_by_id: str
    created_at: datetime
    updated_at: datetime


# Delivery Schemas
class DeliveryItemBase(BaseModel):
    product_id: str
    variant_id: Optional[str] = None
    ordered_qty: Decimal = Field(..., gt=0, max_digits=15, decimal_places=3)
    delivered_qty: Decimal = Field(default=Decimal("0"), ge=0, max_digits=15, decimal_places=3)
    unit_id: str
    lot_numbers: Optional[str] = None
    notes: Optional[str] = None


class DeliveryItemCreate(DeliveryItemBase):
    sales_order_item_id: Optional[str] = None


class DeliveryItemUpdate(BaseModel):
    delivered_qty: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)
    returned_qty: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=3)
    lot_numbers: Optional[str] = None
    notes: Optional[str] = None


class DeliveryItemResponse(DeliveryItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    delivery_id: str
    returned_qty: Decimal
    product_sku: Optional[str] = None
    product_name_fr: Optional[str] = None


class DeliveryBase(BaseModel):
    sales_order_id: Optional[str] = None
    invoice_id: Optional[str] = None
    customer_id: str
    address_id: Optional[str] = None
    delivery_date: datetime
    planned_date: Optional[datetime] = None
    driver_id: Optional[str] = None
    warehouse_id: Optional[str] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    delivery_instructions: Optional[str] = None


class DeliveryCreate(DeliveryBase):
    items: List[DeliveryItemCreate] = Field(..., min_length=1)


class DeliveryUpdate(BaseModel):
    planned_date: Optional[datetime] = None
    driver_id: Optional[str] = None
    warehouse_id: Optional[str] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    delivery_instructions: Optional[str] = None
    status: Optional[str] = Field(None, pattern=r"^(planned|assigned|in_transit|delivered|partial|returned|cancelled)$")


class DeliveryResponse(DeliveryBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    delivery_number: str
    status: str
    completed_date: Optional[datetime]
    pod_signature_url: Optional[str]
    pod_photo_url: Optional[str]
    pod_latitude: Optional[Decimal]
    pod_longitude: Optional[Decimal]
    pod_timestamp: Optional[datetime]
    pod_name: Optional[str]
    pod_id_number: Optional[str]
    created_by_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    is_deleted: bool

    customer: Optional[CustomerListResponse] = None
    address: Optional[CustomerAddressResponse] = None
    items: List[DeliveryItemResponse] = []