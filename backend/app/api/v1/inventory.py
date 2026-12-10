from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.services.inventory import (
    get_available_lots,
    receive_stock,
    consume_stock,
    get_product_stock,
    get_expiring_lots,
    get_low_stock_products,
)
from app.models.inventory import MovementType
from app.models.user import User

router = APIRouter(tags=["Inventory & Stock"])


# ===== Schemas =====

class ReceiveStockRequest(BaseModel):
    product_id: UUID
    warehouse_id: UUID
    lot_number: str = Field(..., min_length=1, max_length=100)
    quantity: Decimal = Field(..., gt=0)
    unit_cost: Decimal = Field(..., ge=0)
    expiry_date: Optional[str] = None  # ISO format
    manufacture_date: Optional[str] = None
    supplier_lot_number: Optional[str] = None
    reference_type: str = "purchase_receipt"
    reference_id: Optional[UUID] = None
    reference_number: Optional[str] = None
    notes: Optional[str] = None


class ConsumeStockRequest(BaseModel):
    product_id: UUID
    warehouse_id: UUID
    quantity: Decimal = Field(..., gt=0)
    movement_type: MovementType = MovementType.SALE
    reference_type: str = "sales_order"
    reference_id: Optional[UUID] = None
    reference_number: Optional[str] = None
    notes: Optional[str] = None
    allow_partial: bool = False


class LotResponse(BaseModel):
    id: str
    lot_number: str
    supplier_lot_number: Optional[str]
    expiry_date: Optional[str]
    manufacture_date: Optional[str]
    received_date: str
    quantity_on_hand: float
    quantity_reserved: float
    quantity_available: float
    unit_cost: float
    status: str
    notes: Optional[str]

    class Config:
        from_attributes = True


class StockSummaryResponse(BaseModel):
    product_id: str
    quantity_on_hand: float
    quantity_reserved: float
    quantity_available: float
    lots_count: int


# ===== Endpoints =====

@router.get("/lots/{product_id}/{warehouse_id}", response_model=List[LotResponse])
async def list_available_lots(
    product_id: UUID,
    warehouse_id: UUID,
    only_positive: bool = Query(True),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("product:read")),
):
    """Get available lots for a product in a warehouse (FEFO order)."""
    lots = await get_available_lots(db, product_id, warehouse_id, only_positive)
    return [
        LotResponse(
            id=str(lot.id),
            lot_number=lot.lot_number,
            supplier_lot_number=lot.supplier_lot_number,
            expiry_date=lot.expiry_date.isoformat() if lot.expiry_date else None,
            manufacture_date=lot.manufacture_date.isoformat() if lot.manufacture_date else None,
            received_date=lot.received_date.isoformat(),
            quantity_on_hand=float(lot.quantity_on_hand),
            quantity_reserved=float(lot.quantity_reserved),
            quantity_available=float(lot.quantity_available),
            unit_cost=float(lot.unit_cost),
            status=lot.status.value,
            notes=lot.notes,
        )
        for lot in lots
    ]


@router.post("/receive", response_model=LotResponse)
async def api_receive_stock(
    data: ReceiveStockRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("product:write")),
):
    """Receive stock into a lot (creates or updates)."""
    expiry = None
    if data.expiry_date:
        try:
            expiry = datetime.fromisoformat(data.expiry_date.replace('Z', '+00:00'))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid expiry_date format (use ISO)")

    manufacture = None
    if data.manufacture_date:
        try:
            manufacture = datetime.fromisoformat(data.manufacture_date.replace('Z', '+00:00'))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid manufacture_date format (use ISO)")

    lot = await receive_stock(
        db,
        product_id=data.product_id,
        warehouse_id=data.warehouse_id,
        lot_number=data.lot_number,
        quantity=data.quantity,
        unit_cost=data.unit_cost,
        expiry_date=expiry,
        manufacture_date=manufacture,
        supplier_lot_number=data.supplier_lot_number,
        reference_type=data.reference_type,
        reference_id=data.reference_id,
        reference_number=data.reference_number,
        created_by_id=current_user.id,
        notes=data.notes,
    )
    return LotResponse(
        id=str(lot.id),
        lot_number=lot.lot_number,
        supplier_lot_number=lot.supplier_lot_number,
        expiry_date=lot.expiry_date.isoformat() if lot.expiry_date else None,
        manufacture_date=lot.manufacture_date.isoformat() if lot.manufacture_date else None,
        received_date=lot.received_date.isoformat(),
        quantity_on_hand=float(lot.quantity_on_hand),
        quantity_reserved=float(lot.quantity_reserved),
        quantity_available=float(lot.quantity_available),
        unit_cost=float(lot.unit_cost),
        status=lot.status.value,
        notes=lot.notes,
    )


@router.post("/consume")
async def api_consume_stock(
    data: ConsumeStockRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("product:write")),
):
    """Consume stock using FEFO (for sales, production, adjustments)."""
    result = await consume_stock(
        db,
        product_id=data.product_id,
        warehouse_id=data.warehouse_id,
        quantity=data.quantity,
        movement_type=data.movement_type,
        reference_type=data.reference_type,
        reference_id=data.reference_id,
        reference_number=data.reference_number,
        created_by_id=current_user.id,
        notes=data.notes,
        allow_partial=data.allow_partial,
    )
    return {"taken": result, "total_quantity": float(data.quantity)}


@router.get("/stock/{product_id}", response_model=StockSummaryResponse)
async def api_get_product_stock(
    product_id: UUID,
    warehouse_id: Optional[UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("product:read")),
):
    """Fast total stock summary for a product."""
    return await get_product_stock(db, product_id, warehouse_id)


@router.get("/alerts/expiring")
async def api_get_expiring_lots(
    days: int = Query(30, ge=1, le=365),
    warehouse_id: Optional[UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("product:read")),
):
    """Lots expiring within X days."""
    lots = await get_expiring_lots(db, days, warehouse_id)
    return [
        {
            "id": str(lot.id),
            "product_id": str(lot.product_id),
            "product_sku": lot.product.sku if lot.product else None,
            "product_name_fr": lot.product.name_fr if lot.product else None,
            "product_name_ar": lot.product.name_ar if lot.product else None,
            "lot_number": lot.lot_number,
            "warehouse_id": str(lot.warehouse_id),
            "warehouse_name_fr": lot.warehouse.name_fr if lot.warehouse else None,
            "expiry_date": lot.expiry_date.isoformat() if lot.expiry_date else None,
            "days_until_expiry": (lot.expiry_date - datetime.now(timezone.utc)).days if lot.expiry_date else None,
            "quantity_on_hand": float(lot.quantity_on_hand),
            "unit_cost": float(lot.unit_cost),
            "status": lot.status.value,
        }
        for lot in lots
    ]


@router.get("/alerts/low-stock")
async def api_get_low_stock(
    warehouse_id: Optional[UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("product:read")),
):
    """Products below their minimum stock level."""
    return await get_low_stock_products(db, warehouse_id)


# Import datetime for the expiring lots response
from datetime import datetime, timezone