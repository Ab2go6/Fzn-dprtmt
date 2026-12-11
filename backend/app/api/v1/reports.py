from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User
from app.models.product import Category, Product
from app.models.supplier import Supplier, PurchaseOrder
from app.models.customer import Customer, SalesOrder, Invoice as CustomerInvoice, InvoiceItem
from app.models.accounting import Account, JournalEntry, JournalLine, JournalStatus, AccountingInvoice
from app.models.inventory import StockMovement, Lot

router = APIRouter(tags=["Reports"])


# Available reports configuration
REPORTS = {
    "inventory": [
        {
            "id": "stock_levels",
            "name_fr": "Niveaux de stock",
            "name_ar": "مستويات المخزون",
            "name_en": "Stock Levels",
            "description_fr": "Rapport des niveaux de stock actuels par produit",
            "category": "inventory",
            "params": [
                {"name": "warehouse_id", "type": "uuid", "required": False, "label": "Entrepôt"},
                {"name": "category_id", "type": "uuid", "required": False, "label": "Catégorie"},
                {"name": "low_stock_only", "type": "boolean", "required": False, "label": "Ruptures seulement"},
            ]
        },
        {
            "id": "stock_valuation",
            "name_fr": "Valorisation du stock",
            "name_ar": "تقييم المخزون",
            "name_en": "Stock Valuation",
            "description_fr": "Valeur totale du stock par méthode de coût",
            "category": "inventory",
            "params": [
                {"name": "warehouse_id", "type": "uuid", "required": False, "label": "Entrepôt"},
                {"name": "as_of_date", "type": "date", "required": False, "label": "Date de valorisation"},
            ]
        },
        {
            "id": "expiring_lots",
            "name_fr": "Lots à expiration",
            "name_ar": "دفعات منتهية الصلاحية",
            "name_en": "Expiring Lots",
            "description_fr": "Produits avec dates d'expiration proches",
            "category": "inventory",
            "params": [
                {"name": "days", "type": "integer", "required": False, "default": 30, "label": "Jours avant expiration"},
                {"name": "warehouse_id", "type": "uuid", "required": False, "label": "Entrepôt"},
            ]
        },
        {
            "id": "stock_movements",
            "name_fr": "Mouvements de stock",
            "name_ar": "حركات المخزون",
            "name_en": "Stock Movements",
            "description_fr": "Historique des entrées/sorties de stock",
            "category": "inventory",
            "params": [
                {"name": "date_from", "type": "date", "required": True, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": True, "label": "Date fin"},
                {"name": "product_id", "type": "uuid", "required": False, "label": "Produit"},
                {"name": "movement_type", "type": "string", "required": False, "label": "Type mouvement"},
            ]
        },
    ],
    "sales": [
        {
            "id": "sales_by_customer",
            "name_fr": "Ventes par client",
            "name_ar": "المبيعات حسب العميل",
            "name_en": "Sales by Customer",
            "description_fr": "Chiffre d'affaires détaillé par client",
            "category": "sales",
            "params": [
                {"name": "date_from", "type": "date", "required": True, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": True, "label": "Date fin"},
                {"name": "customer_id", "type": "uuid", "required": False, "label": "Client"},
            ]
        },
        {
            "id": "sales_by_product",
            "name_fr": "Ventes par produit",
            "name_ar": "المبيعات حسب المنتج",
            "name_en": "Sales by Product",
            "description_fr": "Quantités et chiffre d'affaires TTC issus des factures émises, ventilés par devise",
            "description_en": "Sold quantities and invoiced tax-inclusive revenue, grouped by currency",
            "description_ar": "الكميات المباعة والإيرادات شاملة الضريبة من الفواتير الصادرة، حسب العملة",
            "category": "sales",
            "params": [
                {"name": "date_from", "type": "date", "required": True, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": True, "label": "Date fin"},
                {"name": "category_id", "type": "uuid", "required": False, "label": "Catégorie"},
            ]
        },
        {
            "id": "sales_orders_status",
            "name_fr": "État des commandes clients",
            "name_ar": "حالة أوامر العملاء",
            "name_en": "Sales Orders Status",
            "description_fr": "Suivi des commandes par statut",
            "category": "sales",
            "params": [
                {"name": "date_from", "type": "date", "required": False, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": False, "label": "Date fin"},
            ]
        },
    ],
    "purchases": [
        {
            "id": "purchases_by_supplier",
            "name_fr": "Achats par fournisseur",
            "name_ar": "المشتريات حسب المورد",
            "name_en": "Purchases by Supplier",
            "description_fr": "Volume d'achats détaillé par fournisseur",
            "category": "purchases",
            "params": [
                {"name": "date_from", "type": "date", "required": True, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": True, "label": "Date fin"},
                {"name": "supplier_id", "type": "uuid", "required": False, "label": "Fournisseur"},
            ]
        },
        {
            "id": "purchase_orders_status",
            "name_fr": "État des commandes fournisseurs",
            "name_ar": "حالة أوامر الموردين",
            "name_en": "Purchase Orders Status",
            "description_fr": "Suivi des commandes fournisseurs par statut",
            "category": "purchases",
            "params": [
                {"name": "date_from", "type": "date", "required": False, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": False, "label": "Date fin"},
            ]
        },
    ],
    "accounting": [
        {
            "id": "trial_balance",
            "name_fr": "Balance de vérification",
            "name_ar": "ميزان المراجعة",
            "name_en": "Trial Balance",
            "description_fr": "Balance générale des comptes",
            "category": "accounting",
            "params": [
                {"name": "as_of_date", "type": "date", "required": True, "label": "Date d'arrêté"},
            ]
        },
        {
            "id": "general_ledger",
            "name_fr": "Grand livre",
            "name_ar": "الدفتر العام",
            "name_en": "General Ledger",
            "description_fr": "Mouvements détaillés par compte",
            "category": "accounting",
            "params": [
                {"name": "account_id", "type": "uuid", "required": True, "label": "Compte"},
                {"name": "date_from", "type": "date", "required": True, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": True, "label": "Date fin"},
            ]
        },
        {
            "id": "aged_receivables",
            "name_fr": "Balance âgée clients",
            "name_ar": "ميزان العميل المسن",
            "name_en": "Aged Receivables",
            "description_fr": "Créances clients par ancienneté",
            "category": "accounting",
            "params": [
                {"name": "as_of_date", "type": "date", "required": True, "label": "Date d'arrêté"},
            ]
        },
        {
            "id": "aged_payables",
            "name_fr": "Balance âgée fournisseurs",
            "name_ar": "ميزان المورد المسن",
            "name_en": "Aged Payables",
            "description_fr": "Dettes fournisseurs par ancienneté",
            "category": "accounting",
            "params": [
                {"name": "as_of_date", "type": "date", "required": True, "label": "Date d'arrêté"},
            ]
        },
    ],
    "deliveries": [
        {
            "id": "delivery_performance",
            "name_fr": "Performance livraisons",
            "name_ar": "أداء التسليم",
            "name_en": "Delivery Performance",
            "description_fr": "Taux de livraison à temps, par livreur, par région",
            "category": "deliveries",
            "params": [
                {"name": "date_from", "type": "date", "required": True, "label": "Date début"},
                {"name": "date_to", "type": "date", "required": True, "label": "Date fin"},
                {"name": "driver_id", "type": "uuid", "required": False, "label": "Livreur"},
            ]
        },
    ],
}


@router.get("")
async def list_reports(
    category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("reports:read")),
):
    """List all available reports, optionally filtered by category"""
    if category and category in REPORTS:
        return {"reports": REPORTS[category]}

    # Flatten all reports
    all_reports = []
    for cat, reports in REPORTS.items():
        for r in reports:
            r_copy = r.copy()
            r_copy["category"] = cat
            all_reports.append(r_copy)

    return {"reports": all_reports}


@router.get("/categories")
async def list_report_categories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("reports:read")),
):
    """List report categories"""
    return {
        "categories": [
            {"id": "inventory", "name_fr": "Inventaire", "name_ar": "المخزون", "name_en": "Inventory"},
            {"id": "sales", "name_fr": "Ventes", "name_ar": "المبيعات", "name_en": "Sales"},
            {"id": "purchases", "name_fr": "Achats", "name_ar": "المشتريات", "name_en": "Purchases"},
            {"id": "accounting", "name_fr": "Comptabilité", "name_ar": "المحاسبة", "name_en": "Accounting"},
            {"id": "deliveries", "name_fr": "Livraisons", "name_ar": "التسليم", "name_en": "Deliveries"},
        ]
    }


async def generate_stock_levels_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Generate stock levels report"""
    from app.models.product import Product
    from app.models.supplier import Warehouse
    from app.models.inventory import StockLot
    from uuid import UUID

    query = select(Product).where(Product.is_deleted == False, Product.track_stock == True)

    if params.get("category_id"):
        query = query.where(Product.category_id == UUID(params["category_id"]))

    result = await db.execute(query)
    products = result.scalars().all()

    warehouse_id = params.get("warehouse_id")
    low_stock_only = params.get("low_stock_only", False)

    data = []
    for p in products:
        # Get stock per warehouse
        if warehouse_id:
            lots = await db.execute(
                select(StockLot).where(
                    StockLot.product_id == p.id,
                    StockLot.warehouse_id == UUID(warehouse_id),
                    StockLot.quantity > 0
                )
            )
        else:
            lots = await db.execute(
                select(StockLot).where(
                    StockLot.product_id == p.id,
                    StockLot.quantity > 0
                )
            )

        total_qty = sum(float(l.quantity) for l in lots.scalars().all())

        if low_stock_only and total_qty > (p.reorder_point or 0):
            continue

        data.append({
            "product_id": str(p.id),
            "sku": p.sku,
            "name_fr": p.name_fr,
            "name_ar": p.name_ar,
            "name_en": p.name_en,
            "category": p.category.name_fr if p.category else "",
            "base_unit": p.base_unit.code if p.base_unit else "",
            "qty_on_hand": total_qty,
            "reorder_point": p.reorder_point,
            "max_stock": p.max_stock,
            "status": "LOW" if total_qty <= (p.reorder_point or 0) else "OK",
            "avg_cost": float(p.avg_cost or 0),
            "total_value": total_qty * float(p.avg_cost or 0),
        })

    return data


async def generate_stock_valuation_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Generate stock valuation report"""
    from app.models.product import Product
    from app.models.inventory import StockLot
    from uuid import UUID

    as_of_date = params.get("as_of_date")
    if as_of_date:
        as_of_date = datetime.fromisoformat(as_of_date).replace(tzinfo=timezone.utc)
    else:
        as_of_date = datetime.now(timezone.utc)

    query = select(Product).where(Product.is_deleted == False, Product.track_stock == True)
    result = await db.execute(query)
    products = result.scalars().all()

    warehouse_id = params.get("warehouse_id")
    data = []
    grand_total = 0

    for p in products:
        lots_query = select(StockLot).where(
            StockLot.product_id == p.id,
            StockLot.quantity > 0
        )
        if warehouse_id:
            lots_query = lots_query.where(StockLot.warehouse_id == UUID(warehouse_id))

        lots = await db.execute(lots_query)
        lots_list = lots.scalars().all()

        total_qty = sum(float(l.quantity) for l in lots_list)
        total_value = sum(float(l.quantity) * float(l.unit_cost or 0) for l in lots_list)
        grand_total += total_value

        if total_qty > 0:
            data.append({
                "product_id": str(p.id),
                "sku": p.sku,
                "name_fr": p.name_fr,
                "category": p.category.name_fr if p.category else "",
                "qty_on_hand": total_qty,
                "unit_cost": total_value / total_qty if total_qty > 0 else 0,
                "total_value": total_value,
            })

    # Add summary row
    data.append({
        "product_id": "TOTAL",
        "sku": "",
        "name_fr": "TOTAL GÉNÉRAL",
        "category": "",
        "qty_on_hand": sum(d["qty_on_hand"] for d in data),
        "unit_cost": 0,
        "total_value": grand_total,
    })

    return data


async def generate_expiring_lots_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Generate expiring lots report"""
    from app.models.inventory import StockLot
    from app.models.product import Product
    from app.models.supplier import Warehouse
    from uuid import UUID

    days = params.get("days", 30)
    cutoff_date = datetime.now(timezone.utc).date() + timedelta(days=days)

    query = select(StockLot).options(
        selectinload(StockLot.product),
        selectinload(StockLot.warehouse)
    ).where(
        StockLot.quantity > 0,
        StockLot.expiry_date.is_not(None),
        StockLot.expiry_date <= cutoff_date
    )

    if params.get("warehouse_id"):
        query = query.where(StockLot.warehouse_id == UUID(params["warehouse_id"]))

    result = await db.execute(query)
    lots = result.scalars().all()

    data = []
    for lot in lots:
        days_to_expiry = (lot.expiry_date - datetime.now(timezone.utc).date()).days
        data.append({
            "lot_id": str(lot.id),
            "lot_number": lot.lot_number,
            "product_id": str(lot.product_id),
            "product_name_fr": lot.product.name_fr if lot.product else "",
            "product_sku": lot.product.sku if lot.product else "",
            "warehouse": lot.warehouse.name_fr if lot.warehouse else "",
            "quantity": float(lot.quantity),
            "unit": lot.product.base_unit.code if lot.product and lot.product.base_unit else "",
            "expiry_date": lot.expiry_date.isoformat() if lot.expiry_date else None,
            "days_to_expiry": days_to_expiry,
            "status": "EXPIRED" if days_to_expiry < 0 else "EXPIRING_SOON" if days_to_expiry <= 7 else "WARNING",
        })

    return data


async def generate_stock_movements_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Generate stock movements report"""
    from app.models.inventory import StockMovement, MovementType
    from app.models.product import Product
    from uuid import UUID

    date_from = datetime.fromisoformat(params["date_from"]).replace(tzinfo=timezone.utc)
    date_to = datetime.fromisoformat(params["date_to"]).replace(hour=23, minute=59, second=59, tzinfo=timezone.utc)

    query = select(StockMovement).options(
        selectinload(StockMovement.product),
        selectinload(StockMovement.lot),
        selectinload(StockMovement.warehouse)
    ).where(
        StockMovement.is_deleted == False,
        StockMovement.created_at >= date_from,
        StockMovement.created_at <= date_to
    )

    if params.get("product_id"):
        query = query.where(StockMovement.product_id == UUID(params["product_id"]))
    if params.get("movement_type"):
        query = query.where(StockMovement.movement_type == MovementType(params["movement_type"]))

    query = query.order_by(StockMovement.created_at.desc())
    result = await db.execute(query)
    movements = result.scalars().all()

    data = []
    for m in movements:
        data.append({
            "movement_id": str(m.id),
            "date": m.created_at.isoformat() if m.created_at else None,
            "type": m.movement_type.value,
            "product_id": str(m.product_id),
            "product_name_fr": m.product.name_fr if m.product else "",
            "product_sku": m.product.sku if m.product else "",
            "lot_number": m.lot.lot_number if m.lot else "",
            "warehouse": m.warehouse.name_fr if m.warehouse else "",
            "quantity": float(m.quantity),
            "unit_cost": float(m.unit_cost or 0),
            "reference_type": m.reference_type,
            "reference_number": m.reference_number,
            "notes": m.notes,
        })

    return data


async def generate_sales_by_customer_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Generate sales by customer report"""
    from app.models.customer import Customer, Invoice as CustomerInvoice
    from uuid import UUID

    date_from = datetime.fromisoformat(params["date_from"]).replace(tzinfo=timezone.utc)
    date_to = datetime.fromisoformat(params["date_to"]).replace(hour=23, minute=59, second=59, tzinfo=timezone.utc)

    query = select(Customer).where(Customer.is_deleted == False)

    if params.get("customer_id"):
        query = query.where(Customer.id == UUID(params["customer_id"]))

    result = await db.execute(query)
    customers = result.scalars().all()

    data = []
    for c in customers:
        invoices = await db.execute(
            select(CustomerInvoice).where(
                CustomerInvoice.customer_id == c.id,
                CustomerInvoice.is_deleted == False,
                CustomerInvoice.status == "paid",
                CustomerInvoice.invoice_date >= date_from,
                CustomerInvoice.invoice_date <= date_to
            )
        )
        inv_list = invoices.scalars().all()

        total_ht = sum(float(i.total_ht or 0) for i in inv_list)
        total_tva = sum(float(i.total_tva or 0) for i in inv_list)
        total_ttc = sum(float(i.total_ttc or 0) for i in inv_list)

        if total_ttc > 0 or params.get("customer_id"):  # Show if has sales or specific customer requested
            data.append({
                "customer_id": str(c.id),
                "customer_code": c.code,
                "name_fr": c.name_fr,
                "name_ar": c.name_ar,
                "city": c.city,
                "invoice_count": len(inv_list),
                "total_ht": total_ht,
                "total_tva": total_tva,
                "total_ttc": total_ttc,
            })

    # Sort by total_ttc descending
    data.sort(key=lambda x: x["total_ttc"], reverse=True)
    return data


async def generate_sales_by_product_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Aggregate issued invoice lines by product and currency."""
    try:
        start_date = date.fromisoformat(params["date_from"][:10])
        end_date = date.fromisoformat(params["date_to"][:10])
        category_id = UUID(params["category_id"]) if params.get("category_id") else None
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="A valid date range and category ID are required") from exc

    if end_date < start_date:
        raise HTTPException(status_code=422, detail="date_to must be on or after date_from")

    start_at = datetime.combine(start_date, time.min)
    end_before = datetime.combine(end_date + timedelta(days=1), time.min)
    query = (
        select(
            Product.id.label("product_id"),
            Product.sku,
            Product.name_fr,
            Category.name_fr.label("category"),
            CustomerInvoice.currency,
            func.sum(InvoiceItem.qty).label("qty_sold"),
            func.sum(InvoiceItem.line_total).label("revenue"),
        )
        .select_from(InvoiceItem)
        .join(CustomerInvoice, InvoiceItem.invoice_id == CustomerInvoice.id)
        .join(Product, InvoiceItem.product_id == Product.id)
        .outerjoin(Category, Product.category_id == Category.id)
        .where(
            CustomerInvoice.invoice_date >= start_at,
            CustomerInvoice.invoice_date < end_before,
            CustomerInvoice.status.in_(("sent", "paid", "partial", "overdue")),
            CustomerInvoice.is_deleted.is_(False),
            Product.is_deleted.is_(False),
        )
    )
    if category_id:
        query = query.where(Product.category_id == category_id)

    result = await db.execute(
        query.group_by(
            Product.id,
            Product.sku,
            Product.name_fr,
            Category.name_fr,
            CustomerInvoice.currency,
        ).order_by(func.sum(InvoiceItem.line_total).desc())
    )

    data = []
    for row in result:
        quantity = Decimal(row.qty_sold or 0)
        revenue = Decimal(row.revenue or 0)
        data.append(
            {
                "product_id": str(row.product_id),
                "sku": row.sku,
                "name_fr": row.name_fr,
                "category": row.category or "",
                "currency": row.currency,
                "quantity_sold": float(quantity),
                "average_unit_price_ttc": float(revenue / quantity) if quantity else 0.0,
                "revenue_ttc": float(revenue),
            }
        )
    return data


async def generate_trial_balance_report(db: AsyncSession, params: Dict[str, Any]) -> List[Dict]:
    """Calculate posted journal balances through the requested date."""
    try:
        as_of_date = date.fromisoformat(params["as_of_date"][:10])
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="A valid as_of_date is required") from exc

    end_before = datetime.combine(as_of_date + timedelta(days=1), time.min)
    posted_balances = (
        select(
            JournalLine.account_id.label("account_id"),
            func.sum(JournalLine.debit).label("debits"),
            func.sum(JournalLine.credit).label("credits"),
        )
        .join(JournalEntry, JournalEntry.id == JournalLine.journal_id)
        .where(
            JournalEntry.status == JournalStatus.POSTED,
            JournalEntry.date < end_before,
            JournalEntry.is_deleted.is_(False),
        )
        .group_by(JournalLine.account_id)
        .subquery()
    )
    result = await db.execute(
        select(
            Account,
            posted_balances.c.debits,
            posted_balances.c.credits,
        )
        .outerjoin(posted_balances, posted_balances.c.account_id == Account.id)
        .where(Account.is_deleted.is_(False), Account.is_active.is_(True))
        .order_by(Account.code)
    )

    data = []
    for account, debits, credits in result:
        net_balance = Decimal(debits or 0) - Decimal(credits or 0)
        data.append(
            {
                "account_code": account.code,
                "account_name_fr": account.name_fr,
                "account_type": account.account_type.value,
                "debit_balance": float(max(net_balance, Decimal("0"))),
                "credit_balance": float(max(-net_balance, Decimal("0"))),
                "balance": float(net_balance),
            }
        )
    return data


REPORT_GENERATORS = {
    "stock_levels": generate_stock_levels_report,
    "stock_valuation": generate_stock_valuation_report,
    "expiring_lots": generate_expiring_lots_report,
    "stock_movements": generate_stock_movements_report,
    "sales_by_customer": generate_sales_by_customer_report,
    "sales_by_product": generate_sales_by_product_report,
    "trial_balance": generate_trial_balance_report,
}


@router.post("/{report_id}/generate")
async def generate_report(
    report_id: str,
    params: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("reports:generate")),
):
    """Generate report data"""
    if report_id not in REPORT_GENERATORS:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found")

    generator = REPORT_GENERATORS[report_id]
    data = await generator(db, params)

    # Find report metadata
    report_meta = None
    for cat, reports in REPORTS.items():
        for r in reports:
            if r["id"] == report_id:
                report_meta = r
                break

    return {
        "report_id": report_id,
        "report_name": report_meta["name_fr"] if report_meta else report_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": current_user.full_name,
        "params": params,
        "data": data,
        "row_count": len(data),
    }


@router.post("/{report_id}/export")
async def export_report(
    report_id: str,
    export_request: Dict[str, Any],  # {format: "excel"|"pdf"|"csv", params: {...}}
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("reports:export")),
):
    """Export report in specified format"""
    format_type = export_request.get("format", "excel")
    params = export_request.get("params", {})

    if report_id not in REPORT_GENERATORS:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found")

    generator = REPORT_GENERATORS[report_id]
    data = await generator(db, params)

    if format_type == "excel":
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        from io import BytesIO

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = report_id[:31]

        header_font = Font(name='Calibri', bold=True, size=11, color='FFFFFF')
        header_fill = PatternFill(start_color='3B82F6', end_color='3B82F6', fill_type='solid')
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        if data:
            headers = list(data[0].keys())
            ws.append(headers)
            for cell in ws[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center')

            for row in data:
                ws.append([row.get(h, "") for h in headers])

            # Auto-fit columns
            for col in ws.columns:
                max_len = 0
                letter = get_column_letter(col[0].column)
                for cell in col:
                    try:
                        max_len = max(max_len, len(str(cell.value)))
                    except:
                        pass
                ws.column_dimensions[letter].width = min(max_len + 2, 40)

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        filename = f"{report_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        return Response(
            content=output.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    elif format_type == "csv":
        import csv
        from io import StringIO

        output = StringIO()
        if data:
            writer = csv.DictWriter(output, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        filename = f"{report_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    elif format_type == "pdf":
        # PDF generation would require reportlab or weasyprint
        # For now, return a simple response
        raise HTTPException(status_code=501, detail="PDF export not yet implemented")

    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format_type}")