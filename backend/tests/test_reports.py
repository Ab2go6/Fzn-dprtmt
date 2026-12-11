from datetime import datetime
from decimal import Decimal
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1.reports import (
    generate_sales_by_product_report,
    generate_trial_balance_report,
)
from app.models import Base
from app.models.accounting import Account, AccountType, JournalEntry, JournalLine, JournalStatus
from app.models.customer import (
    Customer,
    Invoice,
    InvoiceItem,
    PaymentTerms as CustomerPaymentTerms,
)
from app.models.product import Category, Product, Unit
from app.models.user import User, UserRole, UserStatus


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.mark.asyncio
async def test_sales_by_product_uses_issued_invoice_lines_and_keeps_currencies_separate(db_session):
    user = User(
        id=uuid4(),
        email="reports@example.test",
        username="reports",
        hashed_password="not-a-login-hash",
        full_name="Reports User",
        role=UserRole.SUPER_ADMIN,
        status=UserStatus.ACTIVE,
        is_superuser=True,
    )
    unit = Unit(
        id=uuid4(),
        code="KG",
        name_fr="Kilogramme",
        name_ar="كيلوغرام",
        name_en="Kilogram",
        symbol_fr="kg",
        symbol_ar="كغ",
        symbol_en="kg",
    )
    category = Category(
        id=uuid4(),
        code="COF",
        name_fr="Café",
        name_ar="قهوة",
        name_en="Coffee",
    )
    product = Product(
        id=uuid4(),
        sku="COF-001",
        name_fr="Café",
        name_ar="قهوة",
        name_en="Coffee",
        base_unit=unit,
        category=category,
    )
    customer = Customer(
        id=uuid4(),
        code="C-001",
        name_fr="Client",
        name_ar="عميل",
        name_en="Customer",
    )
    paid_invoice = Invoice(
        id=uuid4(),
        invoice_number="INV-001",
        customer=customer,
        status="paid",
        invoice_date=datetime(2026, 11, 12, 12),
        due_date=datetime(2026, 11, 30),
        currency="MAD",
        payment_terms=CustomerPaymentTerms.CASH,
        created_by_id=user.id,
    )
    dollar_invoice = Invoice(
        id=uuid4(),
        invoice_number="INV-002",
        customer=customer,
        status="sent",
        invoice_date=datetime(2026, 11, 13, 12),
        due_date=datetime(2026, 11, 30),
        currency="USD",
        payment_terms=CustomerPaymentTerms.CASH,
        created_by_id=user.id,
    )
    draft_invoice = Invoice(
        id=uuid4(),
        invoice_number="INV-003",
        customer=customer,
        status="draft",
        invoice_date=datetime(2026, 11, 14, 12),
        due_date=datetime(2026, 11, 30),
        currency="MAD",
        payment_terms=CustomerPaymentTerms.CASH,
        created_by_id=user.id,
    )
    db_session.add_all([user, unit, category, product, customer, paid_invoice, dollar_invoice, draft_invoice])
    await db_session.flush()
    db_session.add_all(
        [
            InvoiceItem(
                id=uuid4(),
                invoice=paid_invoice,
                product=product,
                description_fr="Café",
                qty=Decimal("2"),
                unit=unit,
                unit_price=Decimal("10"),
                discount_percent=Decimal("0"),
                discount_amount=Decimal("0"),
                tax_rate=Decimal("20"),
                tax_amount=Decimal("4"),
                line_total=Decimal("24"),
            ),
            InvoiceItem(
                id=uuid4(),
                invoice=dollar_invoice,
                product=product,
                description_fr="Coffee",
                qty=Decimal("1"),
                unit=unit,
                unit_price=Decimal("10"),
                discount_percent=Decimal("0"),
                discount_amount=Decimal("0"),
                tax_rate=Decimal("0"),
                tax_amount=Decimal("0"),
                line_total=Decimal("10"),
            ),
            InvoiceItem(
                id=uuid4(),
                invoice=draft_invoice,
                product=product,
                description_fr="Draft coffee",
                qty=Decimal("50"),
                unit=unit,
                unit_price=Decimal("10"),
                discount_percent=Decimal("0"),
                discount_amount=Decimal("0"),
                tax_rate=Decimal("0"),
                tax_amount=Decimal("0"),
                line_total=Decimal("500"),
            ),
        ]
    )
    await db_session.commit()

    report = await generate_sales_by_product_report(
        db_session,
        {"date_from": "2026-11-01", "date_to": "2026-11-30"},
    )

    assert report == [
        {
            "product_id": str(product.id),
            "sku": "COF-001",
            "name_fr": "Café",
            "category": "Café",
            "currency": "MAD",
            "quantity_sold": 2.0,
            "average_unit_price_ttc": 12.0,
            "revenue_ttc": 24.0,
        },
        {
            "product_id": str(product.id),
            "sku": "COF-001",
            "name_fr": "Café",
            "category": "Café",
            "currency": "USD",
            "quantity_sold": 1.0,
            "average_unit_price_ttc": 10.0,
            "revenue_ttc": 10.0,
        },
    ]


@pytest.mark.asyncio
async def test_trial_balance_counts_only_posted_entries_through_requested_day(db_session):
    user_id = uuid4()
    user = User(
        id=user_id,
        email="accounting@example.test",
        username="accounting",
        hashed_password="not-a-login-hash",
        full_name="Accounting User",
        role=UserRole.ACCOUNTING,
        status=UserStatus.ACTIVE,
    )
    debit_account = Account(
        id=uuid4(),
        code="1000",
        name_fr="Banque",
        name_ar="البنك",
        name_en="Bank",
        account_type=AccountType.ASSET,
    )
    credit_account = Account(
        id=uuid4(),
        code="7000",
        name_fr="Ventes",
        name_ar="المبيعات",
        name_en="Sales",
        account_type=AccountType.REVENUE,
    )
    posted_entry = JournalEntry(
        id=uuid4(),
        code="JE-001",
        date=datetime(2026, 11, 20, 10),
        status=JournalStatus.POSTED,
        created_by=user_id,
        total_debit=Decimal("100"),
        total_credit=Decimal("100"),
    )
    draft_entry = JournalEntry(
        id=uuid4(),
        code="JE-002",
        date=datetime(2026, 11, 20, 11),
        status=JournalStatus.DRAFT,
        created_by=user_id,
        total_debit=Decimal("500"),
        total_credit=Decimal("500"),
    )
    future_entry = JournalEntry(
        id=uuid4(),
        code="JE-003",
        date=datetime(2026, 12, 1, 0),
        status=JournalStatus.POSTED,
        created_by=user_id,
        total_debit=Decimal("900"),
        total_credit=Decimal("900"),
    )
    db_session.add_all([user, debit_account, credit_account, posted_entry, draft_entry, future_entry])
    await db_session.flush()
    db_session.add_all(
        [
            JournalLine(
                id=uuid4(),
                journal=posted_entry,
                account=debit_account,
                debit=Decimal("100"),
                credit=Decimal("0"),
            ),
            JournalLine(
                id=uuid4(),
                journal=posted_entry,
                account=credit_account,
                debit=Decimal("0"),
                credit=Decimal("100"),
            ),
            JournalLine(
                id=uuid4(),
                journal=draft_entry,
                account=debit_account,
                debit=Decimal("500"),
                credit=Decimal("0"),
            ),
            JournalLine(
                id=uuid4(),
                journal=future_entry,
                account=debit_account,
                debit=Decimal("900"),
                credit=Decimal("0"),
            ),
        ]
    )
    await db_session.commit()

    report = await generate_trial_balance_report(db_session, {"as_of_date": "2026-11-30"})

    assert report == [
        {
            "account_code": "1000",
            "account_name_fr": "Banque",
            "account_type": "asset",
            "debit_balance": 100.0,
            "credit_balance": 0.0,
            "balance": 100.0,
        },
        {
            "account_code": "7000",
            "account_name_fr": "Ventes",
            "account_type": "revenue",
            "debit_balance": 0.0,
            "credit_balance": 100.0,
            "balance": -100.0,
        },
    ]
