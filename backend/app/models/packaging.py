from __future__ import annotations
import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import (
    String, Text, ForeignKey, Enum as SQLEnum, DateTime, Numeric, Boolean,
    Integer, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin


class BOMStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class ProductionOrderStatus(str, enum.Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"


class ProductionPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class ProductionBOM(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "production_boms"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    product_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("products.id"), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(20), default="1.0", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    total_cost: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    items_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    description_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    product: Mapped["Product"] = relationship("Product")
    items: Mapped[List["ProductionBOMItem"]] = relationship("ProductionBOMItem", back_populates="bom", cascade="all, delete-orphan")
    production_orders: Mapped[List["ProductionOrder"]] = relationship("ProductionOrder", back_populates="bom")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])


class ProductionBOMItem(BaseModel, UUIDMixin, TimestampMixin):
    __tablename__ = "production_bom_items"

    bom_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("production_boms.id", ondelete="CASCADE"), nullable=False, index=True)
    component_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("products.id"), nullable=False, index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=1, nullable=False)
    unit_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("units.id"), nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=0, nullable=False)
    total_cost: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    bom: Mapped["ProductionBOM"] = relationship("ProductionBOM", back_populates="items")
    component: Mapped["Product"] = relationship("Product", foreign_keys=[component_id])
    unit: Mapped["Unit"] = relationship("Unit")


class ProductionOrder(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "production_orders"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    bom_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("production_boms.id"), nullable=False, index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=1, nullable=False)
    produced_quantity: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=0, nullable=False)
    status: Mapped[str] = mapped_column(SQLEnum(ProductionOrderStatus), default=ProductionOrderStatus.PLANNED, nullable=False, index=True)
    priority: Mapped[str] = mapped_column(SQLEnum(ProductionPriority), default=ProductionPriority.MEDIUM, nullable=False)
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    work_center_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("work_centers.id"), nullable=True)
    assigned_to: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    notes_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    bom: Mapped["ProductionBOM"] = relationship("ProductionBOM", back_populates="production_orders")
    work_center: Mapped[Optional["WorkCenter"]] = relationship("WorkCenter", back_populates="production_orders")
    assignee: Mapped[Optional["User"]] = relationship("User", foreign_keys=[assigned_to])
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_production_orders_status_priority", "status", "priority"),
        Index("ix_production_orders_dates", "start_date", "end_date"),
    )


class WorkCenter(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "work_centers"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    description_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    capacity_per_hour: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    cost_per_hour: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    production_orders: Mapped[List["ProductionOrder"]] = relationship("ProductionOrder", back_populates="work_center")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])


# Import at the end to avoid circular imports
from app.models.product import Product, Unit
from app.models.user import User