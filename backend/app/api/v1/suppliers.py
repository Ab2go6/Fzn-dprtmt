from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import uuid
from decimal import Decimal
from datetime import datetime

from app.core.database import get_db
from app.api.deps import get_current_user, get_pagination_params, require_permission
from app.models.supplier import (
    Supplier, SupplierStatus, SupplierType, PaymentTerms as SupplierPaymentTerms,
    SupplierContact, PurchaseOrder, PurchaseOrderItem, PurchaseReceipt, PurchaseReceiptItem, Warehouse
)
from app.models.product import Product, Unit
from app.schemas.supplier import (
    SupplierCreate, SupplierUpdate, SupplierResponse, SupplierListResponse,
    SupplierContactCreate, SupplierContactUpdate, SupplierContactResponse,
    PurchaseOrderCreate, PurchaseOrderUpdate, PurchaseOrderResponse,
    PurchaseReceiptCreate, PurchaseReceiptResponse,
    WarehouseCreate, WarehouseUpdate, WarehouseResponse,
)
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.audit_service import AuditService, AuditAction
from app.core.exceptions import NotFoundException, ConflictException, ValidationException

router = APIRouter()


def apply_supplier_filters(query, params: dict):
    if params.get("search"):
        search = f"%{params['search']}%"
        query = query.where(
            or_(
                Supplier.code.ilike(search),
                Supplier.name_fr.ilike(search),
                Supplier.name_ar.ilike(search),
                Supplier.name_en.ilike(search),
                Supplier.email.ilike(search),
                Supplier.phone.ilike(search),
            )
        )
    if params.get("status"):
        query = query.where(Supplier.status == params["status"])
    if params.get("supplier_type"):
        query = query.where(Supplier.supplier_type == params["supplier_type"])
    if params.get("is_deleted") is not None:
        query = query.where(Supplier.is_deleted == params["is_deleted"])
    return query


@router.get("", response_model=PaginatedResponse[SupplierListResponse])
async def list_suppliers(
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("supplier:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Supplier)
    query = apply_supplier_filters(query, params)
    query = apply_sorting(query, params, Supplier)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    suppliers = result.scalars().all()

    items = [
        SupplierListResponse(
            id=str(s.id),
            code=s.code,
            name_fr=s.name_fr,
            name_ar=s.name_ar,
            name_en=s.name_en,
            supplier_type=s.supplier_type,
            status=s.status,
            email=s.email,
            phone=s.phone,
            city=s.city,
            country=s.country,
            payment_terms=s.payment_terms,
            credit_limit=s.credit_limit,
            rating=s.rating,
            on_time_delivery_rate=s.on_time_delivery_rate,
            created_at=s.created_at,
        )
        for s in suppliers
    ]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


def apply_sorting(query, params: dict, model):
    sort_by = params.get("sort_by") or "created_at"
    sort_order = params.get("sort_order", "desc")
    if hasattr(model, sort_by):
        column = getattr(model, sort_by)
        query = query.order_by(column.desc() if sort_order == "desc" else column.asc())
    else:
        query = query.order_by(model.created_at.desc())
    return query


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
async def create_supplier(
    supplier_data: SupplierCreate,
    current_user = Depends(require_permission("supplier:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Supplier).where(Supplier.code == supplier_data.code))
    if result.scalar_one_or_none():
        raise ConflictException("Supplier code already exists")

    if supplier_data.tax_id:
        result = await db.execute(select(Supplier).where(Supplier.tax_id == supplier_data.tax_id))
        if result.scalar_one_or_none():
            raise ConflictException("Tax ID already exists")

    supplier = Supplier(**supplier_data.model_dump())
    db.add(supplier)
    await db.commit()
    await db.refresh(supplier)

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="Supplier",
        entity_id=supplier.id,
        entity_display=supplier.code,
        description_fr=f"Fournisseur créé: {supplier.code} - {supplier.name_fr}",
        description_ar=f"تم إنشاء مورد: {supplier.code} - {supplier.name_fr}",
        description_en=f"Supplier created: {supplier.code} - {supplier.name_fr}",
        new_values=supplier_data.model_dump()
    )

    return SupplierResponse.model_validate(supplier, from_attributes=True)


@router.get("/{supplier_id}", response_model=SupplierResponse)
async def get_supplier(
    supplier_id: uuid.UUID,
    current_user = Depends(require_permission("supplier:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Supplier)
        .options(
            selectinload(Supplier.contacts),
            selectinload(Supplier.documents),
        )
        .where(Supplier.id == supplier_id)
    )
    supplier = result.scalar_one_or_none()

    if not supplier:
        raise NotFoundException("Supplier")

    return SupplierResponse.model_validate(supplier, from_attributes=True)


@router.put("/{supplier_id}", response_model=SupplierResponse)
async def update_supplier(
    supplier_id: uuid.UUID,
    supplier_data: SupplierUpdate,
    current_user = Depends(require_permission("supplier:update")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()

    if not supplier:
        raise NotFoundException("Supplier")

    old_values = {k: getattr(supplier, k) for k in supplier_data.model_dump(exclude_unset=True).keys()}

    update_data = supplier_data.model_dump(exclude_unset=True)

    if "code" in update_data and update_data["code"] != supplier.code:
        result = await db.execute(select(Supplier).where(Supplier.code == update_data["code"]))
        if result.scalar_one_or_none():
            raise ConflictException("Supplier code already exists")

    if "tax_id" in update_data and update_data["tax_id"] and update_data["tax_id"] != supplier.tax_id:
        result = await db.execute(select(Supplier).where(Supplier.tax_id == update_data["tax_id"]))
        if result.scalar_one_or_none():
            raise ConflictException("Tax ID already exists")

    for field, value in update_data.items():
        setattr(supplier, field, value)

    await db.commit()
    await db.refresh(supplier)

    new_values = {k: getattr(supplier, k) for k in old_values.keys()}
    changed = [k for k in old_values if old_values[k] != new_values[k]]

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.UPDATE,
        entity_type="Supplier",
        entity_id=supplier.id,
        entity_display=supplier.code,
        old_values=old_values,
        new_values=new_values,
        changed_fields=changed,
        description_fr=f"Fournisseur modifié: {supplier.code}",
        description_ar=f"تم تعديل مورد: {supplier.code}",
        description_en=f"Supplier updated: {supplier.code}",
    )

    return SupplierResponse.model_validate(supplier, from_attributes=True)


@router.delete("/{supplier_id}", response_model=MessageResponse)
async def delete_supplier(
    supplier_id: uuid.UUID,
    current_user = Depends(require_permission("supplier:delete")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()

    if not supplier:
        raise NotFoundException("Supplier")

    supplier.is_deleted = True
    supplier.status = SupplierStatus.INACTIVE
    await db.commit()

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.DELETE,
        entity_type="Supplier",
        entity_id=supplier.id,
        entity_display=supplier.code,
        description_fr=f"Fournisseur supprimé: {supplier.code}",
        description_ar=f"تم حذف مورد: {supplier.code}",
        description_en=f"Supplier deleted: {supplier.code}",
    )

    return MessageResponse(message="Supplier deleted successfully")


# Contacts
@router.get("/{supplier_id}/contacts", response_model=list[SupplierContactResponse])
async def list_supplier_contacts(
    supplier_id: uuid.UUID,
    current_user = Depends(require_permission("supplier:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SupplierContact)
        .where(SupplierContact.supplier_id == supplier_id, SupplierContact.is_deleted == False)
        .order_by(SupplierContact.is_primary.desc(), SupplierContact.name)
    )
    contacts = result.scalars().all()
    return [SupplierContactResponse.model_validate(c, from_attributes=True) for c in contacts]


@router.post("/{supplier_id}/contacts", response_model=SupplierContactResponse, status_code=status.HTTP_201_CREATED)
async def create_supplier_contact(
    supplier_id: uuid.UUID,
    contact_data: SupplierContactCreate,
    current_user = Depends(require_permission("supplier:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    if not result.scalar_one_or_none():
        raise NotFoundException("Supplier")

    contact = SupplierContact(supplier_id=supplier_id, **contact_data.model_dump(exclude={"supplier_id"}))
    db.add(contact)
    await db.commit()
    await db.refresh(contact)

    return SupplierContactResponse.model_validate(contact, from_attributes=True)


# Warehouses
@router.get("/warehouses", response_model=list[WarehouseResponse])
async def list_warehouses(
    current_user = Depends(require_permission("supplier:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Warehouse).where(Warehouse.is_deleted == False).order_by(Warehouse.code)
    )
    warehouses = result.scalars().all()
    return [WarehouseResponse.model_validate(w, from_attributes=True) for w in warehouses]


@router.post("/warehouses", response_model=WarehouseResponse, status_code=status.HTTP_201_CREATED)
async def create_warehouse(
    warehouse_data: WarehouseCreate,
    current_user = Depends(require_permission("supplier:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Warehouse).where(Warehouse.code == warehouse_data.code))
    if result.scalar_one_or_none():
        raise ConflictException("Warehouse code already exists")

    if warehouse_data.is_default:
        # Unset other defaults
        await db.execute(
            Warehouse.__table__.update().where(Warehouse.is_default == True).values(is_default=False)
        )

    warehouse = Warehouse(**warehouse_data.model_dump())
    db.add(warehouse)
    await db.commit()
    await db.refresh(warehouse)

    return WarehouseResponse.model_validate(warehouse, from_attributes=True)


# Purchase Orders
@router.get("/purchase-orders", response_model=PaginatedResponse[PurchaseOrderResponse])
async def list_purchase_orders(
    supplier_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("purchase:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(PurchaseOrder).options(
        selectinload(PurchaseOrder.supplier),
        selectinload(PurchaseOrder.items).selectinload(PurchaseOrderItem.product)
    )

    if supplier_id:
        query = query.where(PurchaseOrder.supplier_id == uuid.UUID(supplier_id))
    if status_filter:
        query = query.where(PurchaseOrder.status == status_filter)
    if params.get("is_deleted") is not None:
        query = query.where(PurchaseOrder.is_deleted == params["is_deleted"])

    query = apply_sorting(query, params, PurchaseOrder)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    orders = result.scalars().all()

    items = [PurchaseOrderResponse.model_validate(o, from_attributes=True) for o in orders]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


@router.post("/purchase-orders", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED)
async def create_purchase_order(
    order_data: PurchaseOrderCreate,
    current_user = Depends(require_permission("purchase:create")),
    db: AsyncSession = Depends(get_db),
):
    # Validate supplier
    result = await db.execute(select(Supplier).where(Supplier.id == uuid.UUID(order_data.supplier_id)))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise NotFoundException("Supplier")

    # Validate items
    for item in order_data.items:
        result = await db.execute(select(Product).where(Product.id == uuid.UUID(item.product_id)))
        if not result.scalar_one_or_none():
            raise ValidationException(f"Product {item.product_id} not found")
        result = await db.execute(select(Unit).where(Unit.id == uuid.UUID(item.unit_id)))
        if not result.scalar_one_or_none():
            raise ValidationException(f"Unit {item.unit_id} not found")

    # Generate order number
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count(PurchaseOrder.id)).where(PurchaseOrder.order_number.like(f"PO-{today}%"))
    )
    count = result.scalar() or 0
    order_number = f"PO-{today}-{count + 1:04d}"

    # Calculate totals
    subtotal = Decimal("0")
    tax_amount = Decimal("0")
    discount_amount = Decimal("0")

    order = PurchaseOrder(
        order_number=order_number,
        supplier_id=uuid.UUID(order_data.supplier_id),
        order_date=order_data.order_date,
        expected_date=order_data.expected_date,
        currency=order_data.currency,
        exchange_rate=order_data.exchange_rate,
        payment_terms=order_data.payment_terms,
        notes_fr=order_data.notes_fr,
        notes_ar=order_data.notes_ar,
        notes_en=order_data.notes_en,
        internal_notes=order_data.internal_notes,
        created_by_id=current_user.id,
        status="draft",
    )
    db.add(order)
    await db.flush()

    for idx, item_data in enumerate(order_data.items):
        line_total = item_data.ordered_qty * item_data.unit_price
        item_discount = line_total * (item_data.discount_percent / Decimal("100"))
        item_taxable = line_total - item_discount
        item_tax = item_taxable * (item_data.tax_rate / Decimal("100"))

        item = PurchaseOrderItem(
            order_id=order.id,
            product_id=uuid.UUID(item_data.product_id),
            variant_id=uuid.UUID(item_data.variant_id) if item_data.variant_id else None,
            line_number=idx + 1,
            description_fr=item_data.description_fr,
            description_ar=item_data.description_ar,
            description_en=item_data.description_en,
            ordered_qty=item_data.ordered_qty,
            unit_id=uuid.UUID(item_data.unit_id),
            unit_price=item_data.unit_price,
            discount_percent=item_data.discount_percent,
            discount_amount=item_discount,
            tax_rate=item_data.tax_rate,
            tax_amount=item_tax,
            line_total=line_total - item_discount + item_tax,
            notes=item_data.notes,
        )
        db.add(item)

        subtotal += line_total
        discount_amount += item_discount
        tax_amount += item_tax

    order.subtotal = subtotal
    order.discount_amount = discount_amount
    order.tax_amount = tax_amount
    order.total_amount = subtotal - discount_amount + tax_amount

    # Set due date based on payment terms
    if order_data.payment_terms == SupplierPaymentTerms.NET_30:
        order.due_date = order_data.order_date + timedelta(days=30)
    elif order_data.payment_terms == SupplierPaymentTerms.NET_45:
        order.due_date = order_data.order_date + timedelta(days=45)
    elif order_data.payment_terms == SupplierPaymentTerms.NET_60:
        order.due_date = order_data.order_date + timedelta(days=60)
    elif order_data.payment_terms == SupplierPaymentTerms.NET_90:
        order.due_date = order_data.order_date + timedelta(days=90)
    elif order_data.payment_terms == SupplierPaymentTerms.NET_15:
        order.due_date = order_data.order_date + timedelta(days=15)

    await db.commit()
    await db.refresh(order, ["supplier", "items"])

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="PurchaseOrder",
        entity_id=order.id,
        entity_display=order.order_number,
        description_fr=f"Bon de commande créé: {order.order_number}",
        description_ar=f"تم إنشاء أمر شراء: {order.order_number}",
        description_en=f"Purchase order created: {order.order_number}",
    )

    return PurchaseOrderResponse.model_validate(order, from_attributes=True)


# Purchase Receipts
@router.post("/purchase-receipts", response_model=PurchaseReceiptResponse, status_code=status.HTTP_201_CREATED)
async def create_purchase_receipt(
    receipt_data: PurchaseReceiptCreate,
    current_user = Depends(require_permission("purchase:create")),
    db: AsyncSession = Depends(get_db),
):
    # Validate order
    result = await db.execute(select(PurchaseOrder).where(PurchaseOrder.id == uuid.UUID(receipt_data.order_id)))
    order = result.scalar_one_or_none()
    if not order:
        raise NotFoundException("Purchase Order")

    # Generate receipt number
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count(PurchaseReceipt.id)).where(PurchaseReceipt.receipt_number.like(f"PR-{today}%"))
    )
    count = result.scalar() or 0
    receipt_number = f"PR-{today}-{count + 1:04d}"

    receipt = PurchaseReceipt(
        receipt_number=receipt_number,
        order_id=uuid.UUID(receipt_data.order_id),
        receipt_date=receipt_data.receipt_date,
        warehouse_id=uuid.UUID(receipt_data.warehouse_id) if receipt_data.warehouse_id else None,
        notes_fr=receipt_data.notes_fr,
        notes_ar=receipt_data.notes_ar,
        notes_en=receipt_data.notes_en,
        received_by_id=current_user.id,
        status="pending",
    )
    db.add(receipt)
    await db.flush()

    for item_data in receipt_data.items:
        result = await db.execute(
            select(PurchaseOrderItem).where(PurchaseOrderItem.id == uuid.UUID(item_data.order_item_id))
        )
        po_item = result.scalar_one_or_none()
        if not po_item:
            raise ValidationException(f"Order item {item_data.order_item_id} not found")

        receipt_item = PurchaseReceiptItem(
            receipt_id=receipt.id,
            order_item_id=uuid.UUID(item_data.order_item_id),
            received_qty=item_data.received_qty,
            accepted_qty=item_data.received_qty,
            lot_number=item_data.lot_number,
            expiry_date=item_data.expiry_date,
            manufacture_date=item_data.manufacture_date,
            quality_status=item_data.quality_status,
            quality_notes=item_data.quality_notes,
            unit_cost=item_data.unit_cost,
        )
        db.add(receipt_item)

        # Update PO item received qty
        po_item.received_qty += item_data.received_qty

    # Update order status
    total_ordered = sum(item.ordered_qty for item in order.items)
    total_received = sum(item.received_qty for item in order.items)

    if total_received >= total_ordered:
        order.status = "received"
    elif total_received > 0:
        order.status = "partial"

    await db.commit()
    await db.refresh(receipt, ["items"])

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="PurchaseReceipt",
        entity_id=receipt.id,
        entity_display=receipt.receipt_number,
        description_fr=f"Réception créée: {receipt.receipt_number}",
        description_ar=f"تم إنشاء استلام: {receipt.receipt_number}",
        description_en=f"Receipt created: {receipt.receipt_number}",
    )

    return PurchaseReceiptResponse.model_validate(receipt, from_attributes=True)


from datetime import timedelta