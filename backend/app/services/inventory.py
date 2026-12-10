from __future__ import annotations
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.inventory import Lot, LotStatus, StockMovement, MovementType
from app.models.product import Product
from app.models.supplier import Warehouse


async def get_available_lots(
    db: AsyncSession,
    product_id: UUID,
    warehouse_id: UUID,
    only_positive: bool = True
) -> List[Lot]:
    """Return lots ordered by FEFO (oldest expiry first)."""
    query = (
        select(Lot)
        .where(
            Lot.product_id == product_id,
            Lot.warehouse_id == warehouse_id,
            Lot.is_deleted == False,
            Lot.status.in_([LotStatus.AVAILABLE, LotStatus.RESERVED]),
        )
        .order_by(Lot.expiry_date.asc().nullslast(), Lot.received_date.asc())
    )
    result = await db.execute(query)
    lots = result.scalars().all()

    if only_positive:
        lots = [lot for lot in lots if lot.quantity_available > 0]
    return lots


async def receive_stock(
    db: AsyncSession,
    *,
    product_id: UUID,
    warehouse_id: UUID,
    lot_number: str,
    quantity: Decimal,
    unit_cost: Decimal,
    expiry_date: Optional[datetime] = None,
    manufacture_date: Optional[datetime] = None,
    supplier_lot_number: Optional[str] = None,
    reference_type: str = "purchase_receipt",
    reference_id: Optional[UUID] = None,
    reference_number: Optional[str] = None,
    created_by_id: Optional[UUID] = None,
    notes: Optional[str] = None,
) -> Lot:
    """Create or update a Lot and record the receipt movement."""
    if quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be positive")

    # Try to find existing lot
    result = await db.execute(
        select(Lot).where(
            Lot.product_id == product_id,
            Lot.warehouse_id == warehouse_id,
            Lot.lot_number == lot_number,
            Lot.is_deleted == False,
        )
    )
    lot = result.scalar_one_or_none()

    now = datetime.now(timezone.utc)

    if lot:
        lot.quantity_on_hand += quantity
        if lot.status == LotStatus.DEPLETED:
            lot.status = LotStatus.AVAILABLE
    else:
        lot = Lot(
            product_id=product_id,
            warehouse_id=warehouse_id,
            lot_number=lot_number,
            supplier_lot_number=supplier_lot_number,
            expiry_date=expiry_date,
            manufacture_date=manufacture_date,
            received_date=now,
            quantity_on_hand=quantity,
            quantity_reserved=Decimal("0"),
            unit_cost=unit_cost,
            status=LotStatus.AVAILABLE,
            notes=notes,
        )
        db.add(lot)
        await db.flush()  # get the id

    movement = StockMovement(
        lot_id=lot.id,
        product_id=product_id,
        warehouse_id=warehouse_id,
        movement_type=MovementType.RECEIPT,
        quantity=quantity,
        unit_cost=unit_cost,
        reference_type=reference_type,
        reference_id=reference_id,
        reference_number=reference_number,
        created_by_id=created_by_id,
        notes=notes,
    )
    db.add(movement)
    await db.commit()
    await db.refresh(lot)
    return lot


async def consume_stock(
    db: AsyncSession,
    *,
    product_id: UUID,
    warehouse_id: UUID,
    quantity: Decimal,
    movement_type: MovementType = MovementType.SALE,
    reference_type: str = "sales_order",
    reference_id: Optional[UUID] = None,
    reference_number: Optional[str] = None,
    created_by_id: Optional[UUID] = None,
    notes: Optional[str] = None,
    allow_partial: bool = False,
) -> List[dict]:
    """
    Consume stock using FEFO.
    Returns list of {lot_id, lot_number, quantity_taken}.
    """
    if quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be positive")

    lots = await get_available_lots(db, product_id, warehouse_id)
    remaining = quantity
    taken = []

    for lot in lots:
        if remaining <= 0:
            break

        available = lot.quantity_available
        if available <= 0:
            continue

        take_qty = min(available, remaining)

        lot.quantity_on_hand -= take_qty
        if lot.quantity_on_hand <= 0:
            lot.status = LotStatus.DEPLETED

        movement = StockMovement(
            lot_id=lot.id,
            product_id=product_id,
            warehouse_id=warehouse_id,
            movement_type=movement_type,
            quantity=take_qty,
            unit_cost=lot.unit_cost,
            reference_type=reference_type,
            reference_id=reference_id,
            reference_number=reference_number,
            created_by_id=created_by_id,
            notes=notes,
        )
        db.add(movement)

        taken.append({
            "lot_id": str(lot.id),
            "lot_number": lot.lot_number,
            "quantity_taken": float(take_qty),
            "expiry_date": lot.expiry_date.isoformat() if lot.expiry_date else None,
        })
        remaining -= take_qty

    if remaining > 0 and not allow_partial:
        await db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Missing {remaining} units (FEFO)."
        )

    await db.commit()
    return taken


async def get_product_stock(
    db: AsyncSession,
    product_id: UUID,
    warehouse_id: Optional[UUID] = None
) -> dict:
    """Fast total stock summary for a product."""
    query = (
        select(
            func.sum(Lot.quantity_on_hand).label("on_hand"),
            func.sum(Lot.quantity_reserved).label("reserved"),
            func.count(Lot.id).label("lots_count")
        )
        .where(
            Lot.product_id == product_id,
            Lot.is_deleted == False,
            Lot.status.in_([LotStatus.AVAILABLE, LotStatus.RESERVED])
        )
    )
    if warehouse_id:
        query = query.where(Lot.warehouse_id == warehouse_id)

    result = await db.execute(query)
    row = result.one()

    on_hand = row.on_hand or Decimal("0")
    reserved = row.reserved or Decimal("0")

    return {
        "product_id": str(product_id),
        "quantity_on_hand": float(on_hand),
        "quantity_reserved": float(reserved),
        "quantity_available": float(on_hand - reserved),
        "lots_count": row.lots_count or 0
    }


async def get_expiring_lots(
    db: AsyncSession,
    days: int = 30,
    warehouse_id: Optional[UUID] = None
) -> List[Lot]:
    """Lots expiring within X days (for alerts)."""
    limit_date = datetime.now(timezone.utc) + timedelta(days=days)

    query = (
        select(Lot)
        .where(
            Lot.is_deleted == False,
            Lot.expiry_date != None,
            Lot.expiry_date <= limit_date,
            Lot.quantity_on_hand > 0,
            Lot.status.in_([LotStatus.AVAILABLE, LotStatus.RESERVED])
        )
        .order_by(Lot.expiry_date.asc())
    )
    if warehouse_id:
        query = query.where(Lot.warehouse_id == warehouse_id)

    result = await db.execute(query)
    return result.scalars().all()


async def get_low_stock_products(
    db: AsyncSession,
    warehouse_id: Optional[UUID] = None
) -> List[dict]:
    """Products where total available < min_stock_level."""
    # Get all products with min_stock_level > 0
    products_query = select(Product).where(
        Product.is_deleted == False,
        Product.min_stock_level > 0,
        Product.track_lots == True
    )
    products_result = await db.execute(products_query)
    products = products_result.scalars().all()

    low_stock = []
    for product in products:
        stock = await get_product_stock(db, product.id, warehouse_id)
        if stock["quantity_available"] < float(product.min_stock_level):
            low_stock.append({
                "product_id": str(product.id),
                "sku": product.sku,
                "name_fr": product.name_fr,
                "name_ar": product.name_ar,
                "name_en": product.name_en,
                "min_stock_level": float(product.min_stock_level),
                "quantity_available": stock["quantity_available"],
                "shortage": float(product.min_stock_level) - stock["quantity_available"],
            })

    # Sort by shortage descending (most critical first)
    low_stock.sort(key=lambda x: x["shortage"], reverse=True)
    return low_stock