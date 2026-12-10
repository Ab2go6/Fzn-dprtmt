from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, case
from sqlalchemy.orm import selectinload
from datetime import datetime, timedelta, timezone

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User
from app.models.product import Product, Category
from app.models.supplier import Supplier, PurchaseOrder, PurchaseReceipt
from app.models.customer import Customer, SalesOrder, Invoice as CustomerInvoice, Payment as CustomerPayment, CustomerDelivery, InvoiceItem
from app.models.accounting import Account, JournalEntry, AccountingInvoice, AccountingPayment
from app.models.packaging import ProductionOrder
from app.models.inventory import StockMovement, Lot
from app.models.deliveries import Delivery as DeliveryModel, Route, Vehicle, Driver

router = APIRouter(tags=["Dashboard"])


@router.get("/stats")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("dashboard:read")),
):
    """Get KPI statistics for dashboard"""

    # Total products
    total_products_result = await db.execute(
        select(func.count()).select_from(Product).where(Product.is_deleted == False)
    )
    total_products = total_products_result.scalar() or 0

    # Low stock products - count products with stock tracking (using track_lots as proxy)
    # since all products have min_stock_level and reorder_point
    low_stock_result = await db.execute(
        select(func.count()).select_from(Product).where(
            and_(Product.is_deleted == False, Product.track_lots == True)
        )
    )
    tracked_products = low_stock_result.scalar() or 0

    # For simplicity, count products with min_stock_level <= reorder_point
    # (since qty_on_hand is computed from inventory, we'll use min_stock_level as proxy)
    low_stock_result = await db.execute(
        select(func.count()).select_from(Product).where(
            and_(
                Product.is_deleted == False,
                Product.track_lots == True,
                Product.min_stock_level <= Product.reorder_point
            )
        )
    )
    low_stock_products = low_stock_result.scalar() or 0

    # Total suppliers
    total_suppliers_result = await db.execute(
        select(func.count()).select_from(Supplier).where(Supplier.is_deleted == False)
    )
    total_suppliers = total_suppliers_result.scalar() or 0

    # Total customers
    total_customers_result = await db.execute(
        select(func.count()).select_from(Customer).where(Customer.is_deleted == False)
    )
    total_customers = total_customers_result.scalar() or 0

    # Pending orders (POs + SOs in pending/draft status)
    pending_pos = await db.execute(
        select(func.count()).select_from(PurchaseOrder).where(
            and_(PurchaseOrder.is_deleted == False, PurchaseOrder.status.in_(["draft", "pending", "approved"]))
        )
    )
    pending_sos = await db.execute(
        select(func.count()).select_from(SalesOrder).where(
            and_(SalesOrder.is_deleted == False, SalesOrder.status.in_(["draft", "pending", "confirmed"]))
        )
    )
    pending_orders = (pending_pos.scalar() or 0) + (pending_sos.scalar() or 0)

    # Pending deliveries
    pending_deliveries_result = await db.execute(
        select(func.count()).select_from(DeliveryModel).where(
            and_(DeliveryModel.is_deleted == False, DeliveryModel.status.in_(["pending", "assigned"]))
        )
    )
    pending_deliveries = pending_deliveries_result.scalar() or 0

    # Overdue invoices (customer invoices past due date)
    today = datetime.now(timezone.utc).date()
    overdue_invoices_result = await db.execute(
        select(func.count()).select_from(CustomerInvoice).where(
            and_(
                CustomerInvoice.is_deleted == False,
                CustomerInvoice.status.in_(["sent", "partial"]),
                CustomerInvoice.due_date < today
            )
        )
    )
    overdue_invoices = overdue_invoices_result.scalar() or 0

    # Total revenue MTD (current month)
    start_of_month = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    revenue_result = await db.execute(
        select(func.coalesce(func.sum(CustomerInvoice.total_amount), 0)).where(
            and_(
                CustomerInvoice.is_deleted == False,
                CustomerInvoice.status == "paid",
                CustomerInvoice.invoice_date >= start_of_month
            )
        )
    )
    total_revenue_mtd = float(revenue_result.scalar() or 0)

    # Total purchases MTD
    purchases_result = await db.execute(
        select(func.coalesce(func.sum(PurchaseOrder.total_amount), 0)).where(
            and_(
                PurchaseOrder.is_deleted == False,
                PurchaseOrder.status.in_(["received", "partial", "billed"]),
                PurchaseOrder.order_date >= start_of_month
            )
        )
    )
    total_purchases_mtd = float(purchases_result.scalar() or 0)

    # Cash flow MTD (revenue - purchases)
    cash_flow = total_revenue_mtd - total_purchases_mtd

    return {
        "total_products": total_products,
        "low_stock_products": low_stock_products,
        "total_suppliers": total_suppliers,
        "total_customers": total_customers,
        "pending_orders": pending_orders,
        "pending_deliveries": pending_deliveries,
        "overdue_invoices": overdue_invoices,
        "total_revenue_mtd": total_revenue_mtd,
        "total_purchases_mtd": total_purchases_mtd,
        "cash_flow": cash_flow,
    }


@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("dashboard:read")),
):
    """Get recent activity across all modules"""

    activities = []

    # Recent sales orders
    so_result = await db.execute(
        select(SalesOrder)
        .options(selectinload(SalesOrder.customer), selectinload(SalesOrder.created_by_user))
        .where(SalesOrder.is_deleted == False)
        .order_by(SalesOrder.created_at.desc())
        .limit(limit)
    )
    for so in so_result.scalars().all():
        activities.append({
            "id": f"so-{so.id}",
            "type": "sale",
            "title": f"Sales Order {so.code}",
            "description": f"Customer: {so.customer.name_fr if so.customer else 'N/A'}",
            "amount": float(so.total_ttc or 0),
            "currency": "MAD",
            "created_at": so.created_at.isoformat() if so.created_at else datetime.now(timezone.utc).isoformat(),
            "user": {"full_name": so.created_by_user.full_name if so.created_by_user else "System", "avatar": None},
            "metadata": {"order_id": str(so.id), "status": so.status}
        })

    # Recent purchase orders
    po_result = await db.execute(
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.supplier), selectinload(PurchaseOrder.created_by_user))
        .where(PurchaseOrder.is_deleted == False)
        .order_by(PurchaseOrder.created_at.desc())
        .limit(limit)
    )
    for po in po_result.scalars().all():
        activities.append({
            "id": f"po-{po.id}",
            "type": "purchase",
            "title": f"Purchase Order {po.code}",
            "description": f"Supplier: {po.supplier.name_fr if po.supplier else 'N/A'}",
            "amount": float(po.total_amount or 0),
            "currency": "MAD",
            "created_at": po.created_at.isoformat() if po.created_at else datetime.now(timezone.utc).isoformat(),
            "user": {"full_name": po.created_by_user.full_name if po.created_by_user else "System", "avatar": None},
            "metadata": {"order_id": str(po.id), "status": po.status}
        })

    # Recent deliveries
    del_result = await db.execute(
        select(DeliveryModel)
        .options(selectinload(DeliveryModel.driver), selectinload(DeliveryModel.vehicle), selectinload(DeliveryModel.created_by_user))
        .where(DeliveryModel.is_deleted == False)
        .order_by(DeliveryModel.created_at.desc())
        .limit(limit)
    )
    for d in del_result.scalars().all():
        activities.append({
            "id": f"del-{d.id}",
            "type": "delivery",
            "title": f"Delivery {d.code}",
            "description": f"To: {d.delivery_city} - Driver: {d.driver.full_name if d.driver else 'Unassigned'}",
            "amount": None,
            "currency": None,
            "created_at": d.created_at.isoformat() if d.created_at else datetime.now(timezone.utc).isoformat(),
            "user": {"full_name": d.created_by_user.full_name if d.created_by_user else "System", "avatar": None},
            "metadata": {"delivery_id": str(d.id), "status": d.status}
        })

    # Recent payments (Payment doesn't have soft delete)
    pay_result = await db.execute(
        select(CustomerPayment)
        .options(selectinload(CustomerPayment.invoice), selectinload(CustomerPayment.created_by_user))
        .order_by(CustomerPayment.created_at.desc())
        .limit(limit)
    )
    for p in pay_result.scalars().all():
        activities.append({
            "id": f"pay-{p.id}",
            "type": "payment",
            "title": f"Payment {p.code}",
            "description": f"Invoice: {p.invoice.code if p.invoice else 'N/A'}",
            "amount": float(p.amount or 0),
            "currency": p.currency or "MAD",
            "created_at": p.created_at.isoformat() if p.created_at else datetime.now(timezone.utc).isoformat(),
            "user": {"full_name": p.created_by_user.full_name if p.created_by_user else "System", "avatar": None},
            "metadata": {"payment_id": str(p.id), "method": p.payment_method}
        })

    # Recent stock movements (no soft delete)
    stock_result = await db.execute(
        select(StockMovement)
        .options(
            selectinload(StockMovement.product).selectinload(Product.base_unit),
            selectinload(StockMovement.lot),
            selectinload(StockMovement.created_by_user)
        )
        .order_by(StockMovement.created_at.desc())
        .limit(limit)
    )
    for s in stock_result.scalars().all():
        activities.append({
            "id": f"stock-{s.id}",
            "type": "stock",
            "title": f"Stock {s.movement_type.value}",
            "description": f"Product: {s.product.name_fr if s.product else 'N/A'} - Qty: {s.quantity} {s.product.base_unit.code if s.product and s.product.base_unit else ''}",
            "amount": None,
            "currency": None,
            "created_at": s.created_at.isoformat() if s.created_at else datetime.now(timezone.utc).isoformat(),
            "user": {"full_name": s.created_by_user.full_name if s.created_by_user else "System", "avatar": None},
            "metadata": {"movement_id": str(s.id), "type": s.movement_type.value}
        })

    # Sort all activities by created_at descending and limit
    activities.sort(key=lambda x: x["created_at"], reverse=True)
    return activities[:limit]


@router.get("/top-products")
async def get_top_products(
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("dashboard:read")),
):
    """Get top selling products by quantity sold"""

    # Get sales order lines aggregated by product from invoices
    # This calculates actual sales from paid invoices
    from app.models.customer import Invoice, InvoiceItem

    result = await db.execute(
        select(
            Product.id,
            Product.sku,
            Product.name_fr,
            Product.name_ar,
            Product.name_en,
            func.coalesce(func.sum(InvoiceItem.qty), 0).label("total_sold"),
            func.coalesce(func.sum(InvoiceItem.line_total), 0).label("revenue"),
        )
        .join(InvoiceItem, InvoiceItem.product_id == Product.id)
        .join(Invoice, Invoice.id == InvoiceItem.invoice_id)
        .where(
            and_(
                Product.is_deleted == False,
                Invoice.is_deleted == False,
                Invoice.status == "paid"
            )
        )
        .group_by(Product.id, Product.sku, Product.name_fr, Product.name_ar, Product.name_en)
        .order_by(func.coalesce(func.sum(InvoiceItem.qty), 0).desc())
        .limit(limit)
    )

    products = result.all()

    result_list = []
    for p in products:
        result_list.append({
            "id": str(p.id),
            "name_fr": p.name_fr,
            "name_ar": p.name_ar,
            "name_en": p.name_en,
            "sku": p.sku,
            "total_sold": float(p.total_sold),
            "revenue": float(p.revenue),
        })

    # If no sales data, return top products by standard_price as fallback
    if not result_list:
        products_result = await db.execute(
            select(Product)
            .where(Product.is_deleted == False)
            .order_by(Product.standard_price.desc().nullslast())
            .limit(limit)
        )
        products = products_result.scalars().all()

        for p in products:
            result_list.append({
                "id": str(p.id),
                "name_fr": p.name_fr,
                "name_ar": p.name_ar,
                "name_en": p.name_en,
                "sku": p.sku,
                "total_sold": 0,
                "revenue": 0.0,
            })

    return result_list


@router.get("/chart-data")
async def get_chart_data(
    days: int = Query(30, ge=7, le=365),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("dashboard:read")),
):
    """Get chart data for revenue/purchases/orders over time"""

    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=days)

    # Generate date range
    date_list = []
    current = start_date
    while current <= end_date:
        date_list.append(current)
        current += timedelta(days=1)

    chart_data = []

    for d in date_list:
        day_start = datetime.combine(d, datetime.min.time()).replace(tzinfo=timezone.utc)
        day_end = datetime.combine(d, datetime.max.time()).replace(tzinfo=timezone.utc)

        # Revenue for the day
        rev_result = await db.execute(
            select(func.coalesce(func.sum(CustomerInvoice.total_amount), 0)).where(
                and_(
                    CustomerInvoice.is_deleted == False,
                    CustomerInvoice.status == "paid",
                    CustomerInvoice.invoice_date >= day_start,
                    CustomerInvoice.invoice_date <= day_end
                )
            )
        )
        revenue = float(rev_result.scalar() or 0)

        # Purchases for the day
        pur_result = await db.execute(
            select(func.coalesce(func.sum(PurchaseOrder.total_amount), 0)).where(
                and_(
                    PurchaseOrder.is_deleted == False,
                    PurchaseOrder.status.in_(["received", "partial", "billed"]),
                    PurchaseOrder.order_date >= day_start,
                    PurchaseOrder.order_date <= day_end
                )
            )
        )
        purchases = float(pur_result.scalar() or 0)

        # Orders count for the day
        so_count = await db.execute(
            select(func.count()).select_from(SalesOrder).where(
                and_(
                    SalesOrder.is_deleted == False,
                    SalesOrder.created_at >= day_start,
                    SalesOrder.created_at <= day_end
                )
            )
        )
        orders = so_count.scalar() or 0

        chart_data.append({
            "date": d.isoformat(),
            "revenue": revenue,
            "purchases": purchases,
            "orders": orders,
        })

    return chart_data