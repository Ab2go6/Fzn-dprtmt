from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, field_validator, ConfigDict


# ===== Account Schemas =====

class AccountBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=20)
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    account_type: str = Field(..., pattern="^(asset|liability|equity|revenue|expense)$")
    parent_id: Optional[UUID] = None
    currency: str = Field(default="MAD", min_length=3, max_length=3)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None


class AccountCreate(AccountBase):
    pass


class AccountUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=20)
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    account_type: Optional[str] = Field(None, pattern="^(asset|liability|equity|revenue|expense)$")
    parent_id: Optional[UUID] = None
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    current_balance: Optional[Decimal] = None
    is_active: Optional[bool] = None
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None


class AccountResponse(AccountBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    current_balance: Decimal
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    created_by: Optional[UUID]


class AccountListResponse(BaseModel):
    items: List[AccountResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Journal Entry Schemas =====

class JournalLineBase(BaseModel):
    account_id: UUID
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    debit: Decimal = Field(default=0, ge=0)
    credit: Decimal = Field(default=0, ge=0)
    sort_order: int = 0


class JournalLineCreate(JournalLineBase):
    pass


class JournalLineResponse(JournalLineBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    journal_id: UUID
    created_at: datetime
    account: Optional["AccountResponse"] = None


class JournalEntryBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    date: datetime
    reference: Optional[str] = Field(None, max_length=100)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    lines: List[JournalLineCreate] = Field(..., min_length=2)


class JournalEntryCreate(JournalEntryBase):
    pass


class JournalEntryUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    date: Optional[datetime] = None
    reference: Optional[str] = Field(None, max_length=100)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    lines: Optional[List[JournalLineCreate]] = None


class JournalEntryResponse(JournalEntryBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    total_debit: Decimal
    total_credit: Decimal
    lines_count: int
    created_by: UUID
    posted_by: Optional[UUID] = None
    posted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime]
    lines: List[JournalLineResponse] = []


class JournalEntryListResponse(BaseModel):
    items: List[JournalEntryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Invoice Schemas =====

class InvoiceBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    customer_id: UUID
    reference: Optional[str] = Field(None, max_length=100)
    invoice_date: datetime
    due_date: datetime
    subtotal: Decimal = Field(default=0, ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)
    discount_amount: Decimal = Field(default=0, ge=0)
    total_amount: Decimal = Field(default=0, ge=0)
    currency: str = Field(default="MAD", min_length=3, max_length=3)
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    customer_id: Optional[UUID] = None
    reference: Optional[str] = Field(None, max_length=100)
    invoice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    subtotal: Optional[Decimal] = Field(None, ge=0)
    tax_amount: Optional[Decimal] = Field(None, ge=0)
    discount_amount: Optional[Decimal] = Field(None, ge=0)
    total_amount: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    status: Optional[str] = Field(None, pattern="^(draft|sent|paid|partial|overdue|cancelled)$")
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None
    internal_notes: Optional[str] = None


class InvoiceResponse(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    paid_amount: Decimal
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    customer: Optional["CustomerResponse"] = None


class InvoiceListResponse(BaseModel):
    items: List[InvoiceResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Payment Schemas =====

class PaymentBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    customer_id: Optional[UUID] = None
    supplier_id: Optional[UUID] = None
    invoice_id: Optional[UUID] = None
    payment_date: datetime
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(default="MAD", min_length=3, max_length=3)
    payment_method: str = Field(..., pattern="^(cash|bank_transfer|check|card|mobile|other)$")
    reference: Optional[str] = Field(None, max_length=100)
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None

    @field_validator("customer_id", "supplier_id")
    @classmethod
    def validate_party(cls, v, info):
        # At least one of customer_id or supplier_id must be provided
        if not v and not info.data.get("supplier_id" if info.field_name == "customer_id" else "customer_id"):
            raise ValueError("Either customer_id or supplier_id must be provided")
        return v


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    customer_id: Optional[UUID] = None
    supplier_id: Optional[UUID] = None
    invoice_id: Optional[UUID] = None
    payment_date: Optional[datetime] = None
    amount: Optional[Decimal] = Field(None, gt=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    payment_method: Optional[str] = Field(None, pattern="^(cash|bank_transfer|check|card|mobile|other)$")
    reference: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = Field(None, pattern="^(pending|completed|failed|refunded)$")
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class PaymentResponse(PaymentBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    customer: Optional["CustomerResponse"] = None
    supplier: Optional["SupplierResponse"] = None
    invoice: Optional["InvoiceResponse"] = None


class PaymentListResponse(BaseModel):
    items: List[PaymentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# Forward references
from app.schemas.customer import CustomerResponse
from app.schemas.supplier import SupplierResponse

AccountResponse.model_rebuild()
JournalLineResponse.model_rebuild()
JournalEntryResponse.model_rebuild()
InvoiceResponse.model_rebuild()
PaymentResponse.model_rebuild()