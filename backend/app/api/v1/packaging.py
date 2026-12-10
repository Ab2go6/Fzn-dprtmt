from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User
from app.models.packaging import ProductionBOM, ProductionBOMItem, ProductionOrder, WorkCenter
from app.schemas.packaging import (
    BOMCreate, BOMUpdate, BOMResponse, BOMListResponse,
    BOMItemCreate, BOMItemResponse,
    ProductionOrderCreate, ProductionOrderUpdate, ProductionOrderResponse, ProductionOrderListResponse,
    WorkCenterCreate, WorkCenterUpdate, WorkCenterResponse, WorkCenterListResponse,
)

router = APIRouter(tags=["Packaging & Production"])


# ===== Bill of Materials =====

@router.get("/boms", response_model=BOMListResponse)
async def list_boms(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    product_id: Optional[str] = None,
    is_active: Optional[bool] = None,
    sort_by: str = Query("code"),
    sort_order: str = Query("asc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:read")),
):
    query = select(ProductionBOM).where(ProductionBOM.is_deleted == False)

    if search:
        query = query.where(
            or_(
                ProductionBOM.code.ilike(f"%{search}%"),
                ProductionBOM.name_fr.ilike(f"%{search}%"),
                ProductionBOM.name_ar.ilike(f"%{search}%"),
                ProductionBOM.name_en.ilike(f"%{search}%"),
            )
        )
    if product_id:
        query = query.where(ProductionBOM.product_id == product_id)
    if is_active is not None:
        query = query.where(ProductionBOM.is_active == is_active)

    sort_column = getattr(ProductionBOM, sort_by, ProductionBOM.code)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    boms = result.scalars().all()

    return BOMListResponse(
        items=boms,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/boms", response_model=BOMResponse, status_code=201)
async def create_bom(
    data: BOMCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    # Check if code exists
    existing = await db.execute(select(ProductionBOM).where(ProductionBOM.code == data.code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="BOM code already exists")

    bom = ProductionBOM(**data.model_dump(exclude={"items"}), created_by=current_user.id)
    db.add(bom)
    await db.flush()

    total_cost = 0
    for item_data in data.items:
        item = ProductionBOMItem(**item_data.model_dump(), bom_id=bom.id)
        db.add(item)
        total_cost += item.quantity * item.unit_cost

    bom.total_cost = total_cost
    bom.items_count = len(data.items)

    await db.commit()
    await db.refresh(bom)
    return bom


@router.get("/boms/{bom_id}", response_model=BOMResponse)
async def get_bom(
    bom_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:read")),
):
    result = await db.execute(
        select(ProductionBOM)
        .options(selectinload(ProductionBOM.items).selectinload(ProductionBOMItem.component))
        .where(ProductionBOM.id == bom_id, ProductionBOM.is_deleted == False)
    )
    bom = result.scalar_one_or_none()
    if not bom:
        raise HTTPException(status_code=404, detail="BOM not found")
    return bom


@router.patch("/boms/{bom_id}", response_model=BOMResponse)
async def update_bom(
    bom_id: str,
    data: BOMUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    result = await db.execute(
        select(ProductionBOM)
        .options(selectinload(ProductionBOM.items))
        .where(ProductionBOM.id == bom_id, ProductionBOM.is_deleted == False)
    )
    bom = result.scalar_one_or_none()
    if not bom:
        raise HTTPException(status_code=404, detail="BOM not found")

    update_data = data.model_dump(exclude_unset=True, exclude={"items"})
    if "code" in update_data:
        existing = await db.execute(
            select(ProductionBOM).where(ProductionBOM.code == update_data["code"], ProductionBOM.id != bom_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="BOM code already exists")

    for key, value in update_data.items():
        setattr(bom, key, value)

    if data.items is not None:
        total_cost = 0
        for item in bom.items:
            await db.delete(item)

        for item_data in data.items:
            item = ProductionBOMItem(**item_data.model_dump(), bom_id=bom.id)
            db.add(item)
            total_cost += item.quantity * item.unit_cost

        bom.total_cost = total_cost
        bom.items_count = len(data.items)

    await db.commit()
    await db.refresh(bom)
    return bom


@router.delete("/boms/{bom_id}", status_code=204)
async def delete_bom(
    bom_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:delete")),
):
    result = await db.execute(select(ProductionBOM).where(ProductionBOM.id == bom_id, ProductionBOM.is_deleted == False))
    bom = result.scalar_one_or_none()
    if not bom:
        raise HTTPException(status_code=404, detail="BOM not found")

    # Check for production orders
    orders = await db.execute(select(ProductionOrder).where(ProductionOrder.bom_id == bom_id))
    if orders.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Cannot delete BOM with production orders")

    bom.is_deleted = True
    await db.commit()


# ===== Production Orders =====

@router.get("/orders", response_model=ProductionOrderListResponse)
async def list_production_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    bom_id: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:read")),
):
    query = select(ProductionOrder).where(ProductionOrder.is_deleted == False)

    if search:
        query = query.where(
            or_(
                ProductionOrder.code.ilike(f"%{search}%"),
                ProductionOrder.bom.has(ProductionBOM.name_fr.ilike(f"%{search}%")),
            )
        )
    if status:
        query = query.where(ProductionOrder.status == status)
    if priority:
        query = query.where(ProductionOrder.priority == priority)
    if bom_id:
        query = query.where(ProductionOrder.bom_id == bom_id)
    if date_from:
        query = query.where(ProductionOrder.created_at >= date_from)
    if date_to:
        query = query.where(ProductionOrder.created_at <= date_to)

    sort_column = getattr(ProductionOrder, sort_by, ProductionOrder.created_at)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    orders = result.scalars().all()

    return ProductionOrderListResponse(
        items=orders,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/orders", response_model=ProductionOrderResponse, status_code=201)
async def create_production_order(
    data: ProductionOrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    # Verify BOM exists
    bom_result = await db.execute(select(ProductionBOM).where(ProductionBOM.id == data.bom_id, ProductionBOM.is_deleted == False))
    bom = bom_result.scalar_one_or_none()
    if not bom:
        raise HTTPException(status_code=404, detail="BOM not found")
    if not bom.is_active:
        raise HTTPException(status_code=400, detail="BOM is not active")

    order = ProductionOrder(**data.model_dump(), created_by=current_user.id)
    db.add(order)
    await db.commit()
    await db.refresh(order)
    return order


@router.get("/orders/{order_id}", response_model=ProductionOrderResponse)
async def get_production_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:read")),
):
    result = await db.execute(
        select(ProductionOrder)
        .options(selectinload(ProductionOrder.bom))
        .where(ProductionOrder.id == order_id, ProductionOrder.is_deleted == False)
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Production order not found")
    return order


@router.patch("/orders/{order_id}", response_model=ProductionOrderResponse)
async def update_production_order(
    order_id: str,
    data: ProductionOrderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    result = await db.execute(
        select(ProductionOrder).where(ProductionOrder.id == order_id, ProductionOrder.is_deleted == False)
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Production order not found")

    if order.status in ["completed", "cancelled"]:
        raise HTTPException(status_code=400, detail="Cannot modify completed or cancelled order")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(order, key, value)

    await db.commit()
    await db.refresh(order)
    return order


@router.post("/orders/{order_id}/start", response_model=ProductionOrderResponse)
async def start_production_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    result = await db.execute(
        select(ProductionOrder).where(ProductionOrder.id == order_id, ProductionOrder.is_deleted == False)
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Production order not found")

    if order.status != "planned":
        raise HTTPException(status_code=400, detail="Only planned orders can be started")

    order.status = "in_progress"
    order.start_date = func.now()

    await db.commit()
    await db.refresh(order)
    return order


@router.post("/orders/{order_id}/complete", response_model=ProductionOrderResponse)
async def complete_production_order(
    order_id: str,
    produced_quantity: float,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    result = await db.execute(
        select(ProductionOrder).where(ProductionOrder.id == order_id, ProductionOrder.is_deleted == False)
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Production order not found")

    if order.status != "in_progress":
        raise HTTPException(status_code=400, detail="Only in-progress orders can be completed")

    if produced_quantity > order.quantity:
        raise HTTPException(status_code=400, detail="Produced quantity cannot exceed planned quantity")

    order.produced_quantity = produced_quantity
    order.status = "completed" if produced_quantity >= order.quantity else "in_progress"
    order.end_date = func.now()

    await db.commit()
    await db.refresh(order)
    return order


# ===== Work Centers =====

@router.get("/work-centers", response_model=WorkCenterListResponse)
async def list_work_centers(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    sort_by: str = Query("code"),
    sort_order: str = Query("asc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:read")),
):
    query = select(WorkCenter).where(WorkCenter.is_deleted == False)

    if search:
        query = query.where(
            or_(
                WorkCenter.code.ilike(f"%{search}%"),
                WorkCenter.name_fr.ilike(f"%{search}%"),
                WorkCenter.name_ar.ilike(f"%{search}%"),
                WorkCenter.name_en.ilike(f"%{search}%"),
            )
        )
    if is_active is not None:
        query = query.where(WorkCenter.is_active == is_active)

    sort_column = getattr(WorkCenter, sort_by, WorkCenter.code)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    work_centers = result.scalars().all()

    return WorkCenterListResponse(
        items=work_centers,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/work-centers", response_model=WorkCenterResponse, status_code=201)
async def create_work_center(
    data: WorkCenterCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    existing = await db.execute(select(WorkCenter).where(WorkCenter.code == data.code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Work center code already exists")

    wc = WorkCenter(**data.model_dump(), created_by=current_user.id)
    db.add(wc)
    await db.commit()
    await db.refresh(wc)
    return wc


@router.get("/work-centers/{wc_id}", response_model=WorkCenterResponse)
async def get_work_center(
    wc_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:read")),
):
    result = await db.execute(select(WorkCenter).where(WorkCenter.id == wc_id, WorkCenter.is_deleted == False))
    wc = result.scalar_one_or_none()
    if not wc:
        raise HTTPException(status_code=404, detail="Work center not found")
    return wc


@router.patch("/work-centers/{wc_id}", response_model=WorkCenterResponse)
async def update_work_center(
    wc_id: str,
    data: WorkCenterUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:write")),
):
    result = await db.execute(select(WorkCenter).where(WorkCenter.id == wc_id, WorkCenter.is_deleted == False))
    wc = result.scalar_one_or_none()
    if not wc:
        raise HTTPException(status_code=404, detail="Work center not found")

    update_data = data.model_dump(exclude_unset=True)
    if "code" in update_data:
        existing = await db.execute(
            select(WorkCenter).where(WorkCenter.code == update_data["code"], WorkCenter.id != wc_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Work center code already exists")

    for key, value in update_data.items():
        setattr(wc, key, value)

    await db.commit()
    await db.refresh(wc)
    return wc


@router.delete("/work-centers/{wc_id}", status_code=204)
async def delete_work_center(
    wc_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("packaging:delete")),
):
    result = await db.execute(select(WorkCenter).where(WorkCenter.id == wc_id, WorkCenter.is_deleted == False))
    wc = result.scalar_one_or_none()
    if not wc:
        raise HTTPException(status_code=404, detail="Work center not found")

    wc.is_deleted = True
    await db.commit()