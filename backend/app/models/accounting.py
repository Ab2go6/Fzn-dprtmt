from __future__ import annotations
import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import (
    String, Text, ForeignKey, Enum as SQLEnum, DateTime, Numeric, Boolean,
    Integer, Index, func, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin


class AccountType(str, enum.Enum):
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    REVENUE = "revenue"
    EXPENSE = "expense"


class JournalStatus(str, enum.Enum):
    DRAFT = "draft"
    POSTED = "posted"
    REVERSED = "reversed"


class InvoiceStatus(str, enum.Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    PARTIAL = "partial"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod(str, enum.Enum):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    CHECK = "check"
    CARD = "card"
    MOBILE = "mobile"
    OTHER = "other"


class Account(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "accounts"

    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    account_type: Mapped[str] = mapped_column(SQLEnum(AccountType), nullable=False, index=True)
    parent_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("accounts.id"), nullable=True, index=True)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    current_balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)

    # Relationships
    parent: Mapped[Optional["Account"]] = relationship("Account", remote_side="Account.id", backref="children")
    journal_lines: Mapped[List["JournalLine"]] = relationship("JournalLine", back_populates="account")

    __table_args__ = (
        Index("ix_accounts_type_active", "account_type", "is_active"),
    )


class JournalEntry(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "journal_entries"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(SQLEnum(JournalStatus), default=JournalStatus.DRAFT, nullable=False, index=True)
    total_debit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    total_credit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    lines_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    posted_by: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    lines: Mapped[List["JournalLine"]] = relationship("JournalLine", back_populates="journal", cascade="all, delete-orphan")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])
    poster: Mapped[Optional["User"]] = relationship("User", foreign_keys=[posted_by])

    __table_args__ = (
        Index("ix_journal_entries_date_status", "date", "status"),
    )


class JournalLine(BaseModel, UUIDMixin, TimestampMixin):
    __tablename__ = "journal_lines"

    journal_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("journal_entries.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("accounts.id"), nullable=False, index=True)
    description_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    debit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    credit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    journal: Mapped["JournalEntry"] = relationship("JournalEntry", back_populates="lines")
    account: Mapped["Account"] = relationship("Account", back_populates="journal_lines")

    __table_args__ = (
        Index("ix_journal_lines_journal_order", "journal_id", "sort_order"),
    )


class AccountingInvoice(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "accounting_invoices"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=False, index=True)
    reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    invoice_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    status: Mapped[str] = mapped_column(SQLEnum(InvoiceStatus), default=InvoiceStatus.DRAFT, nullable=False, index=True)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    notes_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    internal_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    customer: Mapped["Customer"] = relationship("Customer")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])
    payments: Mapped[List["AccountingPayment"]] = relationship("AccountingPayment", back_populates="invoice")

    __table_args__ = (
        Index("ix_accounting_invoices_customer_date", "customer_id", "invoice_date"),
        Index("ix_accounting_invoices_status_due", "status", "due_date"),
    )


class AccountingPayment(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "accounting_payments"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    customer_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=True, index=True)
    supplier_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("suppliers.id"), nullable=True, index=True)
    invoice_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("accounting_invoices.id"), nullable=True, index=True)
    payment_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    payment_method: Mapped[str] = mapped_column(SQLEnum(PaymentMethod), nullable=False)
    reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False, index=True)
    notes_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    customer: Mapped[Optional["Customer"]] = relationship("Customer")
    supplier: Mapped[Optional["Supplier"]] = relationship("Supplier")
    invoice: Mapped[Optional["AccountingInvoice"]] = relationship("AccountingInvoice", back_populates="payments")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_accounting_payments_party_date", "customer_id", "supplier_id", "payment_date"),
        Index("ix_accounting_payments_status_method", "status", "payment_method"),
    )


# Import at the end to avoid circular imports
from app.models.customer import Customer
from app.models.supplier import Supplier
from app.models.user import User