from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import uuid
from decimal import Decimal
from datetime import datetime, timedelta

from app.core.database import get_db
from app.api.deps import get_current_user, get_pagination_params, require_permission
from app.models.customer import (
    Customer, CustomerStatus, CustomerType, PaymentTerms as CustomerPaymentTerms,
    CustomerAddress, CustomerContact, PriceList, PriceListItem,
    SalesOrder, SalesOrderItem, Invoice, InvoiceItem, Payment, CustomerDelivery, DeliveryItem
)
from app.models.product import Product, Unit
from app.models.user import User
from app.schemas.customer import (
    CustomerCreate, CustomerUpdate, CustomerResponse, CustomerListResponse,
    CustomerAddressCreate, CustomerAddressUpdate, CustomerAddressResponse,
    CustomerContactCreate, CustomerContactUpdate, CustomerContactResponse,
    PriceListCreate, PriceListUpdate, PriceListResponse,
    SalesOrderCreate, SalesOrderUpdate, SalesOrderResponse,
    InvoiceCreate, InvoiceUpdate, InvoiceResponse,
    PaymentCreate, PaymentResponse,
    DeliveryCreate, DeliveryUpdate, DeliveryResponse,
)
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.audit_service import AuditService, AuditAction
from app.core.exceptions import NotFoundException, ConflictException, ValidationException

router = APIRouter()


def apply_customer_filters(query, params: dict):
    if params.get("search"):
        search = f"%{params['search']}%"
        query = query.where(
            or_(
                Customer.code.ilike(search),
                Customer.name_fr.ilike(search),
                Customer.name_ar.ilike(search),
                Customer.name_en.ilike(search),
                Customer.email.ilike(search),
                Customer.phone.ilike(search),
            )
        )
    if params.get("status"):
        query = query.where(Customer.status == params["status"])
    if params.get("customer_type"):
        query = query.where(Customer.customer_type == params["customer_type"])
    if params.get("is_deleted") is not None:
        query = query.where(Customer.is_deleted == params["is_deleted"])
    return query


def apply_sorting(query, params: dict, model):
    sort_by = params.get("sort_by") or "created_at"
    sort_order = params.get("sort_order", "desc")
    if hasattr(model, sort_by):
        column = getattr(model, sort_by)
        query = query.order_by(column.desc() if sort_order == "desc" else column.asc())
    else:
        query = query.order_by(model.created_at.desc())
    return query


@router.get("", response_model=PaginatedResponse[CustomerListResponse])
async def list_customers(
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("customer:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Customer)
    query = apply_customer_filters(query, params)
    query = apply_sorting(query, params, Customer)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    customers = result.scalars().all()

    items = [
        CustomerListResponse(
            id=str(c.id),
            code=c.code,
            name_fr=c.name_fr,
            name_ar=c.name_ar,
            name_en=c.name_en,
            customer_type=c.customer_type,
            status=c.status,
            email=c.email,
            phone=c.phone,
            city=c.city,
            country=c.country,
            payment_terms=c.payment_terms,
            credit_limit=c.credit_limit,
            total_revenue=c.total_revenue,
            risk_level=c.risk_level,
            created_at=c.created_at,
        )
        for c in customers
    ]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(
    customer_data: CustomerCreate,
    current_user = Depends(require_permission("customer:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Customer).where(Customer.code == customer_data.code))
    if result.scalar_one_or_none():
        raise ConflictException("Customer code already exists")

    if customer_data.tax_id:
        result = await db.execute(select(Customer).where(Customer.tax_id == customer_data.tax_id))
        if result.scalar_one_or_none():
            raise ConflictException("Tax ID already exists")

    if customer_data.price_list_id:
        result = await db.execute(select(PriceList).where(PriceList.id == uuid.UUID(customer_data.price_list_id)))
        if not result.scalar_one_or_none():
            raise ValidationException("Price list not found")

    customer = Customer(**customer_data.model_dump())
    db.add(customer)
    await db.commit()
    await db.refresh(customer)

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="Customer",
        entity_id=customer.id,
        entity_display=customer.code,
        description_fr=f"Client créé: {customer.code} - {customer.name_fr}",
        description_ar=f"تم إنشاء عميل: {customer.code} - {customer.name_fr}",
        description_en=f"Customer created: {customer.code} - {customer.name_fr}",
        new_values=customer_data.model_dump()
    )

    return CustomerResponse.model_validate(customer, from_attributes=True)


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: uuid.UUID,
    current_user = Depends(require_permission("customer:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Customer)
        .options(
            selectinload(Customer.addresses),
            selectinload(Customer.contacts),
        )
        .where(Customer.id == customer_id)
    )
    customer = result.scalar_one_or_none()

    if not customer:
        raise NotFoundException("Customer")

    return CustomerResponse.model_validate(customer, from_attributes=True)


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: uuid.UUID,
    customer_data: CustomerUpdate,
    current_user = Depends(require_permission("customer:update")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Customer).where(Customer.id == customer_id))
    customer = result.scalar_one_or_none()

    if not customer:
        raise NotFoundException("Customer")

    old_values = {k: getattr(customer, k) for k in customer_data.model_dump(exclude_unset=True).keys()}

    update_data = customer_data.model_dump(exclude_unset=True)

    if "code" in update_data and update_data["code"] != customer.code:
        result = await db.execute(select(Customer).where(Customer.code == update_data["code"]))
        if result.scalar_one_or_none():
            raise ConflictException("Customer code already exists")

    if "tax_id" in update_data and update_data["tax_id"] and update_data["tax_id"] != customer.tax_id:
        result = await db.execute(select(Customer).where(Customer.tax_id == update_data["tax_id"]))
        if result.scalar_one_or_none():
            raise ConflictException("Tax ID already exists")

    for field, value in update_data.items():
        if field.endswith("_id") and value:
            setattr(customer, field, uuid.UUID(value))
        else:
            setattr(customer, field, value)

    await db.commit()
    await db.refresh(customer)

    new_values = {k: getattr(customer, k) for k in old_values.keys()}
    changed = [k for k in old_values if old_values[k] != new_values[k]]

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.UPDATE,
        entity_type="Customer",
        entity_id=customer.id,
        entity_display=customer.code,
        old_values=old_values,
        new_values=new_values,
        changed_fields=changed,
        description_fr=f"Client modifié: {customer.code}",
        description_ar=f"تم تعديل عميل: {customer.code}",
        description_en=f"Customer updated: {customer.code}",
    )

    return CustomerResponse.model_validate(customer, from_attributes=True)


# Addresses
@router.get("/{customer_id}/addresses", response_model=list[CustomerAddressResponse])
async def list_customer_addresses(
    customer_id: uuid.UUID,
    current_user = Depends(require_permission("customer:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(CustomerAddress)
        .where(CustomerAddress.customer_id == customer_id, CustomerAddress.is_deleted == False)
        .order_by(CustomerAddress.is_default_shipping.desc(), CustomerAddress.label)
    )
    addresses = result.scalars().all()
    return [CustomerAddressResponse.model_validate(a, from_attributes=True) for a in addresses]


@router.post("/{customer_id}/addresses", response_model=CustomerAddressResponse, status_code=status.HTTP_201_CREATED)
async def create_customer_address(
    customer_id: uuid.UUID,
    address_data: CustomerAddressCreate,
    current_user = Depends(require_permission("customer:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Customer).where(Customer.id == customer_id))
    if not result.scalar_one_or_none():
        raise NotFoundException("Customer")

    if address_data.is_default_billing:
        await db.execute(
            CustomerAddress.__table__.update()
            .where(CustomerAddress.customer_id == customer_id)
            .values(is_default_billing=False)
        )
    if address_data.is_default_shipping:
        await db.execute(
            CustomerAddress.__table__.update()
            .where(CustomerAddress.customer_id == customer_id)
            .values(is_default_shipping=False)
        )

    address = CustomerAddress(customer_id=customer_id, **address_data.model_dump(exclude={"customer_id"}))
    db.add(address)
    await db.commit()
    await db.refresh(address)

    return CustomerAddressResponse.model_validate(address, from_attributes=True)


# Price Lists
@router.get("/price-lists", response_model=list[PriceListResponse])
async def list_price_lists(
    current_user = Depends(require_permission("customer:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PriceList).where(PriceList.is_deleted == False).order_by(PriceList.code)
    )
    price_lists = result.scalars().all()
    return [PriceListResponse.model_validate(pl, from_attributes=True) for pl in price_lists]


# Sales Orders
@router.get("/sales-orders", response_model=PaginatedResponse[SalesOrderResponse])
async def list_sales_orders(
    customer_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    sales_rep_id: Optional[str] = Query(None),
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("sale:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(SalesOrder).options(
        selectinload(SalesOrder.customer),
        selectinload(SalesOrder.items).selectinload(SalesOrderItem.product)
    )

    if customer_id:
        query = query.where(SalesOrder.customer_id == uuid.UUID(customer_id))
    if status_filter:
        query = query.where(SalesOrder.status == status_filter)
    if sales_rep_id:
        query = query.where(SalesOrder.sales_rep_id == uuid.UUID(sales_rep_id))
    if params.get("is_deleted") is not None:
        query = query.where(SalesOrder.is_deleted == params["is_deleted"])

    query = apply_sorting(query, params, SalesOrder)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    orders = result.scalars().all()

    items = [SalesOrderResponse.model_validate(o, from_attributes=True) for o in orders]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


@router.post("/sales-orders", response_model=SalesOrderResponse, status_code=status.HTTP_201_CREATED)
async def create_sales_order(
    order_data: SalesOrderCreate,
    current_user = Depends(require_permission("sale:create")),
    db: AsyncSession = Depends(get_db),
):
    # Validate customer
    result = await db.execute(select(Customer).where(Customer.id == uuid.UUID(order_data.customer_id)))
    customer = result.scalar_one_or_none()
    if not customer:
        raise NotFoundException("Customer")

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
        select(func.count(SalesOrder.id)).where(SalesOrder.order_number.like(f"SO-{today}%"))
    )
    count = result.scalar() or 0
    order_number = f"SO-{today}-{count + 1:04d}"

    # Calculate totals
    subtotal = Decimal("0")
    tax_amount = Decimal("0")
    discount_amount = Decimal("0")

    order = SalesOrder(
        order_number=order_number,
        customer_id=uuid.UUID(order_data.customer_id),
        address_id=uuid.UUID(order_data.address_id) if order_data.address_id else None,
        order_date=order_data.order_date,
        requested_date=order_data.requested_date,
        currency=order_data.currency,
        exchange_rate=order_data.exchange_rate,
        payment_terms=order_data.payment_terms,
        sales_rep_id=uuid.UUID(order_data.sales_rep_id) if order_data.sales_rep_id else None,
        warehouse_id=uuid.UUID(order_data.warehouse_id) if order_data.warehouse_id else None,
        notes_fr=order_data.notes_fr,
        notes_ar=order_data.notes_ar,
        notes_en=order_data.notes_en,
        internal_notes=order_data.internal_notes,
        delivery_instructions=order_data.delivery_instructions,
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

        item = SalesOrderItem(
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

    # Set due date
    if order_data.payment_terms == CustomerPaymentTerms.NET_30:
        order.due_date = order_data.order_date + timedelta(days=30)
    elif order_data.payment_terms == CustomerPaymentTerms.NET_45:
        order.due_date = order_data.order_date + timedelta(days=45)
    elif order_data.payment_terms == CustomerPaymentTerms.NET_60:
        order.due_date = order_data.order_date + timedelta(days=60)
    elif order_data.payment_terms == CustomerPaymentTerms.NET_90:
        order.due_date = order_data.order_date + timedelta(days=90)
    elif order_data.payment_terms == CustomerPaymentTerms.NET_15:
        order.due_date = order_data.order_date + timedelta(days=15)
    elif order_data.payment_terms == CustomerPaymentTerms.CASH:
        order.due_date = order_data.order_date

    await db.commit()
    await db.refresh(order, ["customer", "items"])

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="SalesOrder",
        entity_id=order.id,
        entity_display=order.order_number,
        description_fr=f"Commande client créée: {order.order_number}",
        description_ar=f"تم إنشاء طلب عميل: {order.order_number}",
        description_en=f"Sales order created: {order.order_number}",
    )

    return SalesOrderResponse.model_validate(order, from_attributes=True)


# Invoices
@router.get("/invoices", response_model=PaginatedResponse[InvoiceResponse])
async def list_invoices(
    customer_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("sale:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Invoice).options(
        selectinload(Invoice.customer),
        selectinload(Invoice.items).selectinload(InvoiceItem.product)
    )

    if customer_id:
        query = query.where(Invoice.customer_id == uuid.UUID(customer_id))
    if status_filter:
        query = query.where(Invoice.status == status_filter)
    if params.get("is_deleted") is not None:
        query = query.where(Invoice.is_deleted == params["is_deleted"])

    query = apply_sorting(query, params, Invoice)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    invoices = result.scalars().all()

    items = [InvoiceResponse.model_validate(inv, from_attributes=True) for inv in invoices]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


@router.post("/invoices", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    invoice_data: InvoiceCreate,
    current_user = Depends(require_permission("sale:create")),
    db: AsyncSession = Depends(get_db),
):
    # Validate customer
    result = await db.execute(select(Customer).where(Customer.id == uuid.UUID(invoice_data.customer_id)))
    customer = result.scalar_one_or_none()
    if not customer:
        raise NotFoundException("Customer")

    # Generate invoice number
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count(Invoice.id)).where(Invoice.invoice_number.like(f"INV-{today}%"))
    )
    count = result.scalar() or 0
    invoice_number = f"INV-{today}-{count + 1:04d}"

    # Calculate totals
    subtotal = Decimal("0")
    tax_amount = Decimal("0")
    discount_amount = Decimal("0")

    invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=uuid.UUID(invoice_data.customer_id),
        sales_order_id=uuid.UUID(invoice_data.sales_order_id) if invoice_data.sales_order_id else None,
        invoice_date=invoice_data.invoice_date,
        due_date=invoice_data.due_date,
        currency=invoice_data.currency,
        exchange_rate=invoice_data.exchange_rate,
        payment_terms=invoice_data.payment_terms,
        notes_fr=invoice_data.notes_fr,
        notes_ar=invoice_data.notes_ar,
        notes_en=invoice_data.notes_en,
        internal_notes=invoice_data.internal_notes,
        created_by_id=current_user.id,
        status="draft",
    )
    db.add(invoice)
    await db.flush()

    for idx, item_data in enumerate(invoice_data.items):
        line_total = item_data.qty * item_data.unit_price
        item_discount = line_total * (item_data.discount_percent / Decimal("100"))
        item_taxable = line_total - item_discount
        item_tax = item_taxable * (item_data.tax_rate / Decimal("100"))

        item = InvoiceItem(
            invoice_id=invoice.id,
            sales_order_item_id=uuid.UUID(item_data.sales_order_item_id) if item_data.sales_order_item_id else None,
            product_id=uuid.UUID(item_data.product_id),
            variant_id=uuid.UUID(item_data.variant_id) if item_data.variant_id else None,
            line_number=idx + 1,
            description_fr=item_data.description_fr,
            description_ar=item_data.description_ar,
            description_en=item_data.description_en,
            qty=item_data.qty,
            unit_id=uuid.UUID(item_data.unit_id),
            unit_price=item_data.unit_price,
            discount_percent=item_data.discount_percent,
            discount_amount=item_discount,
            tax_rate=item_data.tax_rate,
            tax_amount=item_tax,
            line_total=line_total - item_discount + item_tax,
            lot_numbers=item_data.lot_numbers,
        )
        db.add(item)

        subtotal += line_total
        discount_amount += item_discount
        tax_amount += item_tax

    invoice.subtotal = subtotal
    invoice.discount_amount = discount_amount
    invoice.tax_amount = tax_amount
    invoice.total_amount = subtotal - discount_amount + tax_amount
    invoice.balance_amount = invoice.total_amount

    await db.commit()
    await db.refresh(invoice, ["customer", "items"])

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="Invoice",
        entity_id=invoice.id,
        entity_display=invoice.invoice_number,
        description_fr=f"Facture créée: {invoice.invoice_number}",
        description_ar=f"تم إنشاء فاتورة: {invoice.invoice_number}",
        description_en=f"Invoice created: {invoice.invoice_number}",
    )

    return InvoiceResponse.model_validate(invoice, from_attributes=True)


# Payments
@router.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payment_data: PaymentCreate,
    current_user = Depends(require_permission("accounting:write")),
    db: AsyncSession = Depends(get_db),
):
    # Validate customer
    result = await db.execute(select(Customer).where(Customer.id == uuid.UUID(payment_data.customer_id)))
    customer = result.scalar_one_or_none()
    if not customer:
        raise NotFoundException("Customer")

    invoice = None
    if payment_data.invoice_id:
        result = await db.execute(select(Invoice).where(Invoice.id == uuid.UUID(payment_data.invoice_id)))
        invoice = result.scalar_one_or_none()
        if not invoice:
            raise NotFoundException("Invoice")
        if invoice.customer_id != customer.id:
            raise ValidationException("Invoice does not belong to this customer")

    # Generate payment number
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count(Payment.id)).where(Payment.payment_number.like(f"PAY-{today}%"))
    )
    count = result.scalar() or 0
    payment_number = f"PAY-{today}-{count + 1:04d}"

    payment = Payment(
        payment_number=payment_number,
        invoice_id=uuid.UUID(payment_data.invoice_id) if payment_data.invoice_id else None,
        customer_id=uuid.UUID(payment_data.customer_id),
        payment_date=payment_data.payment_date,
        amount=payment_data.amount,
        currency=payment_data.currency,
        exchange_rate=payment_data.exchange_rate,
        payment_method=payment_data.payment_method,
        reference=payment_data.reference,
        notes=payment_data.notes,
        recorded_by_id=current_user.id,
        status="completed",
    )
    db.add(payment)

    # Update invoice if linked
    if invoice:
        invoice.paid_amount += payment_data.amount
        invoice.balance_amount = invoice.total_amount - invoice.paid_amount

        if invoice.balance_amount <= Decimal("0.01"):
            invoice.status = "paid"
            invoice.paid_at = datetime.now()
        elif invoice.paid_amount > 0:
            invoice.status = "partial"

    # Update customer totals
    customer.total_revenue += payment_data.amount

    await db.commit()
    await db.refresh(payment)

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="Payment",
        entity_id=payment.id,
        entity_display=payment.payment_number,
        description_fr=f"Paiement reçu: {payment.payment_number} - {payment.amount} {payment.currency}",
        description_ar=f"تم استلام دفعة: {payment.payment_number} - {payment.amount} {payment.currency}",
        description_en=f"Payment received: {payment.payment_number} - {payment.amount} {payment.currency}",
    )

    return PaymentResponse.model_validate(payment, from_attributes=True)


# Deliveries
@router.get("/deliveries", response_model=PaginatedResponse[DeliveryResponse])
async def list_deliveries(
    customer_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    driver_id: Optional[str] = Query(None),
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("sale:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(CustomerDelivery).options(
        selectinload(CustomerDelivery.customer),
        selectinload(CustomerDelivery.items).selectinload(DeliveryItem.product)
    )

    if customer_id:
        query = query.where(CustomerDelivery.customer_id == uuid.UUID(customer_id))
    if status_filter:
        query = query.where(CustomerDelivery.status == status_filter)
    if driver_id:
        query = query.where(CustomerDelivery.driver_id == uuid.UUID(driver_id))
    if params.get("is_deleted") is not None:
        query = query.where(CustomerDelivery.is_deleted == params["is_deleted"])

    query = apply_sorting(query, params, CustomerDelivery)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    deliveries = result.scalars().all()

    items = [DeliveryResponse.model_validate(d, from_attributes=True) for d in deliveries]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


@router.post("/deliveries", response_model=DeliveryResponse, status_code=status.HTTP_201_CREATED)
async def create_delivery(
    delivery_data: DeliveryCreate,
    current_user = Depends(require_permission("sale:create")),
    db: AsyncSession = Depends(get_db),
):
    # Validate customer
    result = await db.execute(select(Customer).where(Customer.id == uuid.UUID(delivery_data.customer_id)))
    customer = result.scalar_one_or_none()
    if not customer:
        raise NotFoundException("Customer")

    # Generate delivery number
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count(CustomerDelivery.id)).where(CustomerDelivery.delivery_number.like(f"DEL-{today}%"))
    )
    count = result.scalar() or 0
    delivery_number = f"DEL-{today}-{count + 1:04d}"

    delivery = CustomerDelivery(
        delivery_number=delivery_number,
        sales_order_id=uuid.UUID(delivery_data.sales_order_id) if delivery_data.sales_order_id else None,
        invoice_id=uuid.UUID(delivery_data.invoice_id) if delivery_data.invoice_id else None,
        customer_id=uuid.UUID(delivery_data.customer_id),
        address_id=uuid.UUID(delivery_data.address_id) if delivery_data.address_id else None,
        delivery_date=delivery_data.delivery_date,
        planned_date=delivery_data.planned_date,
        driver_id=uuid.UUID(delivery_data.driver_id) if delivery_data.driver_id else None,
        warehouse_id=uuid.UUID(delivery_data.warehouse_id) if delivery_data.warehouse_id else None,
        notes_fr=delivery_data.notes_fr,
        notes_ar=delivery_data.notes_ar,
        notes_en=delivery_data.notes_en,
        delivery_instructions=delivery_data.delivery_instructions,
        created_by_id=current_user.id,
        status="planned",
    )
    db.add(delivery)
    await db.flush()

    for item_data in delivery_data.items:
        result = await db.execute(select(Product).where(Product.id == uuid.UUID(item_data.product_id)))
        if not result.scalar_one_or_none():
            raise ValidationException(f"Product {item_data.product_id} not found")

        item = DeliveryItem(
            delivery_id=delivery.id,
            sales_order_item_id=uuid.UUID(item_data.sales_order_item_id) if item_data.sales_order_item_id else None,
            product_id=uuid.UUID(item_data.product_id),
            variant_id=uuid.UUID(item_data.variant_id) if item_data.variant_id else None,
            ordered_qty=item_data.ordered_qty,
            delivered_qty=item_data.delivered_qty,
            unit_id=uuid.UUID(item_data.unit_id),
            lot_numbers=item_data.lot_numbers,
            notes=item_data.notes,
        )
        db.add(item)

    await db.commit()
    await db.refresh(delivery, ["customer", "items"])

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="CustomerDelivery",
        entity_id=delivery.id,
        entity_display=delivery.delivery_number,
        description_fr=f"Livraison créée: {delivery.delivery_number}",
        description_ar=f"تم إنشاء تسليم: {delivery.delivery_number}",
        description_en=f"Delivery created: {delivery.delivery_number}",
    )

    return DeliveryResponse.model_validate(delivery, from_attributes=True)