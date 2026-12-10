from __future__ import annotations
import enum
from decimal import Decimal
from datetime import datetime
from sqlalchemy import (
    String, Text, Boolean, Enum, ForeignKey, Numeric,
    Index, UniqueConstraint, CheckConstraint, DateTime, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import BaseModel, BaseModelWithSoftDelete
import uuid


class LotStatus(str, enum.Enum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    QUARANTINE = "quarantine"
    EXPIRED = "expired"
    DEPLETED = "depleted"
    BLOCKED = "blocked"


class MovementType(str, enum.Enum):
    RECEIPT = "receipt"              # From supplier
    SALE = "sale"                    # Out for customer order
    ADJUSTMENT_IN = "adjustment_in"
    ADJUSTMENT_OUT = "adjustment_out"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    PRODUCTION_IN = "production_in"
    PRODUCTION_OUT = "production_out"
    RETURN_IN = "return_in"
    RETURN_OUT = "return_out"
    EXPIRED = "expired"
    DAMAGED = "damaged"


class Lot(BaseModelWithSoftDelete):
    """
    One physical batch of a product in a warehouse.
    This is the core of your LOT tracking (replaces the paper book).
    """
    __tablename__ = "lots"

    product_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    warehouse_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    lot_number: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    # Optional: supplier's original lot number
    supplier_lot_number: Mapped[str | None] = mapped_column(String(100), nullable=True)

    expiry_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    manufacture_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    received_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    quantity_on_hand: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    quantity_reserved: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0, nullable=False)
    # quantity_available = quantity_on_hand - quantity_reserved (computed in service)

    unit_cost: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)  # Cost per base unit

    status: Mapped[LotStatus] = mapped_column(
        Enum(LotStatus), default=LotStatus.AVAILABLE, nullable=False, index=True
    )

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    product: Mapped["Product"] = relationship("Product")
    warehouse: Mapped["Warehouse"] = relationship("Warehouse")
    movements: Mapped[list["StockMovement"]] = relationship(
        "StockMovement", back_populates="lot", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("product_id", "warehouse_id", "lot_number", name="uq_lot_product_warehouse_number"),
        Index("ix_lots_expiry_status", "expiry_date", "status"),
        Index("ix_lots_product_warehouse_status", "product_id", "warehouse_id", "status"),
        CheckConstraint("quantity_on_hand >= 0", name="ck_lots_qty_on_hand_positive"),
        CheckConstraint("quantity_reserved >= 0", name="ck_lots_qty_reserved_positive"),
    )

    @property
    def quantity_available(self) -> Decimal:
        return self.quantity_on_hand - self.quantity_reserved

    def __repr__(self):
        return f"<Lot(lot={self.lot_number}, product={self.product_id}, qty={self.quantity_on_hand})>"


class StockMovement(BaseModel):
    """
    Every change in stock is recorded here.
    This gives you full traceability (who took what LOT for which order).
    """
    __tablename__ = "stock_movements"

    lot_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("lots.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    warehouse_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    movement_type: Mapped[MovementType] = mapped_column(Enum(MovementType), nullable=False, index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(15, 3), nullable=False)  # Always positive
    # direction is implied by movement_type (or you can add a signed_quantity field)

    unit_cost: Mapped[Decimal] = mapped_column(Numeric(15, 4), default=0, nullable=False)

    # Link to the document that caused this movement
    reference_type: Mapped[str | None] = mapped_column(String(50), nullable=True)  # "purchase_receipt", "sales_order", "delivery", "adjustment"
    reference_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    reference_number: Mapped[str | None] = mapped_column(String(100), nullable=True)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    # Relationships
    lot: Mapped["Lot"] = relationship("Lot", back_populates="movements")
    product: Mapped["Product"] = relationship("Product")
    warehouse: Mapped["Warehouse"] = relationship("Warehouse")
    created_by_user: Mapped["User"] = relationship("User", foreign_keys=[created_by_id])

    __table_args__ = (
        Index("ix_stock_movements_lot_date", "lot_id", "created_at"),
        Index("ix_stock_movements_reference", "reference_type", "reference_id"),
        Index("ix_stock_movements_product_date", "product_id", "created_at"),
    )

    def __repr__(self):
        return f"<StockMovement({self.movement_type}, qty={self.quantity}, lot={self.lot_id})>"