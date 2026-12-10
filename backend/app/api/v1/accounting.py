from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User
from app.models.accounting import Account, JournalEntry, JournalLine, AccountingInvoice, AccountingPayment
from app.schemas.accounting import (
    AccountCreate, AccountUpdate, AccountResponse, AccountListResponse,
    JournalEntryCreate, JournalEntryUpdate, JournalEntryResponse, JournalEntryListResponse,
    InvoiceCreate, InvoiceUpdate, InvoiceResponse, InvoiceListResponse,
    PaymentCreate, PaymentUpdate, PaymentResponse, PaymentListResponse,
)

router = APIRouter(tags=["Accounting"])


# ===== Chart of Accounts =====

@router.get("/accounts", response_model=AccountListResponse)
async def list_accounts(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    account_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    parent_id: Optional[str] = None,
    sort_by: str = Query("code"),
    sort_order: str = Query("asc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    query = select(Account).where(Account.is_deleted == False)

    if search:
        query = query.where(
            or_(
                Account.code.ilike(f"%{search}%"),
                Account.name_fr.ilike(f"%{search}%"),
                Account.name_ar.ilike(f"%{search}%"),
                Account.name_en.ilike(f"%{search}%"),
            )
        )
    if account_type:
        query = query.where(Account.account_type == account_type)
    if is_active is not None:
        query = query.where(Account.is_active == is_active)
    if parent_id:
        query = query.where(Account.parent_id == parent_id)

    # Sorting
    sort_column = getattr(Account, sort_by, Account.code)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    accounts = result.scalars().all()

    return AccountListResponse(
        items=accounts,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/accounts", response_model=AccountResponse, status_code=201)
async def create_account(
    data: AccountCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    # Check if code exists
    existing = await db.execute(select(Account).where(Account.code == data.code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Account code already exists")

    account = Account(**data.model_dump(), created_by=current_user.id)
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


@router.get("/accounts/{account_id}", response_model=AccountResponse)
async def get_account(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    result = await db.execute(select(Account).where(Account.id == account_id, Account.is_deleted == False))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.patch("/accounts/{account_id}", response_model=AccountResponse)
async def update_account(
    account_id: str,
    data: AccountUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    result = await db.execute(select(Account).where(Account.id == account_id, Account.is_deleted == False))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    update_data = data.model_dump(exclude_unset=True)
    if "code" in update_data:
        existing = await db.execute(
            select(Account).where(Account.code == update_data["code"], Account.id != account_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Account code already exists")

    for key, value in update_data.items():
        setattr(account, key, value)

    await db.commit()
    await db.refresh(account)
    return account


@router.delete("/accounts/{account_id}", status_code=204)
async def delete_account(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:delete")),
):
    result = await db.execute(select(Account).where(Account.id == account_id, Account.is_deleted == False))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Check for children
    children = await db.execute(select(Account).where(Account.parent_id == account_id, Account.is_deleted == False))
    if children.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Cannot delete account with children")

    # Check for journal lines
    lines = await db.execute(select(JournalLine).where(JournalLine.account_id == account_id))
    if lines.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Cannot delete account with journal lines")

    account.is_deleted = True
    await db.commit()


# ===== Journal Entries =====

@router.get("/journals", response_model=JournalEntryListResponse)
async def list_journals(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = Query("date"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    query = select(JournalEntry).where(JournalEntry.is_deleted == False)

    if search:
        query = query.where(
            or_(
                JournalEntry.code.ilike(f"%{search}%"),
                JournalEntry.reference.ilike(f"%{search}%"),
                JournalEntry.description_fr.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.where(JournalEntry.status == status)
    if date_from:
        query = query.where(JournalEntry.date >= date_from)
    if date_to:
        query = query.where(JournalEntry.date <= date_to)

    sort_column = getattr(JournalEntry, sort_by, JournalEntry.date)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    journals = result.scalars().all()

    return JournalEntryListResponse(
        items=journals,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/journals", response_model=JournalEntryResponse, status_code=201)
async def create_journal(
    data: JournalEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    # Validate balanced
    total_debit = sum(line.debit for line in data.lines)
    total_credit = sum(line.credit for line in data.lines)
    if abs(total_debit - total_credit) > 0.01:
        raise HTTPException(status_code=400, detail="Journal entry must be balanced")

    journal = JournalEntry(
        **data.model_dump(exclude={"lines"}),
        total_debit=total_debit,
        total_credit=total_credit,
        lines_count=len(data.lines),
        created_by=current_user.id,
    )
    db.add(journal)
    await db.flush()

    for line_data in data.lines:
        line = JournalLine(**line_data.model_dump(), journal_id=journal.id)
        db.add(line)

    await db.commit()
    await db.refresh(journal)
    return journal


@router.get("/journals/{journal_id}", response_model=JournalEntryResponse)
async def get_journal(
    journal_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    result = await db.execute(
        select(JournalEntry)
        .options(selectinload(JournalEntry.lines).selectinload(JournalLine.account))
        .where(JournalEntry.id == journal_id, JournalEntry.is_deleted == False)
    )
    journal = result.scalar_one_or_none()
    if not journal:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return journal


@router.patch("/journals/{journal_id}", response_model=JournalEntryResponse)
async def update_journal(
    journal_id: str,
    data: JournalEntryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    result = await db.execute(
        select(JournalEntry)
        .options(selectinload(JournalEntry.lines))
        .where(JournalEntry.id == journal_id, JournalEntry.is_deleted == False)
    )
    journal = result.scalar_one_or_none()
    if not journal:
        raise HTTPException(status_code=404, detail="Journal entry not found")

    if journal.status == "posted":
        raise HTTPException(status_code=400, detail="Cannot modify posted journal entry")

    update_data = data.model_dump(exclude_unset=True, exclude={"lines"})
    for key, value in update_data.items():
        setattr(journal, key, value)

    if data.lines is not None:
        total_debit = sum(line.debit for line in data.lines)
        total_credit = sum(line.credit for line in data.lines)
        if abs(total_debit - total_credit) > 0.01:
            raise HTTPException(status_code=400, detail="Journal entry must be balanced")

        journal.total_debit = total_debit
        journal.total_credit = total_credit
        journal.lines_count = len(data.lines)

        # Delete old lines
        for line in journal.lines:
            await db.delete(line)

        # Add new lines
        for line_data in data.lines:
            line = JournalLine(**line_data.model_dump(), journal_id=journal.id)
            db.add(line)

    await db.commit()
    await db.refresh(journal)
    return journal


@router.post("/journals/{journal_id}/post", response_model=JournalEntryResponse)
async def post_journal(
    journal_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:post")),
):
    result = await db.execute(
        select(JournalEntry)
        .options(selectinload(JournalEntry.lines).selectinload(JournalLine.account))
        .where(JournalEntry.id == journal_id, JournalEntry.is_deleted == False)
    )
    journal = result.scalar_one_or_none()
    if not journal:
        raise HTTPException(status_code=404, detail="Journal entry not found")

    if journal.status != "draft":
        raise HTTPException(status_code=400, detail="Only draft entries can be posted")

    # Update account balances
    for line in journal.lines:
        account = line.account
        if line.debit > 0:
            if account.account_type in ["asset", "expense"]:
                account.current_balance += line.debit
            else:
                account.current_balance -= line.debit
        if line.credit > 0:
            if account.account_type in ["liability", "equity", "revenue"]:
                account.current_balance += line.credit
            else:
                account.current_balance -= line.credit

    journal.status = "posted"
    journal.posted_by = current_user.id
    journal.posted_at = func.now()

    await db.commit()
    await db.refresh(journal)
    return journal


# ===== Invoices =====

@router.get("/invoices", response_model=InvoiceListResponse)
async def list_invoices(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    customer_id: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = Query("invoice_date"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    query = select(AccountingInvoice).where(AccountingInvoice.is_deleted == False)

    if search:
        query = query.where(
            or_(
                AccountingInvoice.code.ilike(f"%{search}%"),
                AccountingInvoice.reference.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.where(AccountingInvoice.status == status)
    if customer_id:
        query = query.where(AccountingInvoice.customer_id == customer_id)
    if date_from:
        query = query.where(AccountingInvoice.invoice_date >= date_from)
    if date_to:
        query = query.where(AccountingInvoice.invoice_date <= date_to)

    sort_column = getattr(AccountingInvoice, sort_by, AccountingInvoice.invoice_date)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    invoices = result.scalars().all()

    return InvoiceListResponse(
        items=invoices,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/invoices", response_model=InvoiceResponse, status_code=201)
async def create_invoice(
    data: InvoiceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    invoice = AccountingInvoice(**data.model_dump(), created_by=current_user.id)
    db.add(invoice)
    await db.commit()
    await db.refresh(invoice)
    return invoice


@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    result = await db.execute(select(AccountingInvoice).where(AccountingInvoice.id == invoice_id, AccountingInvoice.is_deleted == False))
    invoice = result.scalar_one_or_none()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


@router.patch("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: str,
    data: InvoiceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    result = await db.execute(select(AccountingInvoice).where(AccountingInvoice.id == invoice_id, AccountingInvoice.is_deleted == False))
    invoice = result.scalar_one_or_none()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(invoice, key, value)

    await db.commit()
    await db.refresh(invoice)
    return invoice


# ===== Payments =====

@router.get("/payments", response_model=PaymentListResponse)
async def list_payments(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    payment_method: Optional[str] = None,
    customer_id: Optional[str] = None,
    supplier_id: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = Query("payment_date"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    query = select(AccountingPayment).where(AccountingPayment.is_deleted == False)

    if search:
        query = query.where(
            or_(
                AccountingPayment.code.ilike(f"%{search}%"),
                AccountingPayment.reference.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.where(AccountingPayment.status == status)
    if payment_method:
        query = query.where(AccountingPayment.payment_method == payment_method)
    if customer_id:
        query = query.where(AccountingPayment.customer_id == customer_id)
    if supplier_id:
        query = query.where(AccountingPayment.supplier_id == supplier_id)
    if date_from:
        query = query.where(AccountingPayment.payment_date >= date_from)
    if date_to:
        query = query.where(AccountingPayment.payment_date <= date_to)

    sort_column = getattr(AccountingPayment, sort_by, AccountingPayment.payment_date)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    payments = result.scalars().all()

    return PaymentListResponse(
        items=payments,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/payments", response_model=PaymentResponse, status_code=201)
async def create_payment(
    data: PaymentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    payment = AccountingPayment(**data.model_dump(), created_by=current_user.id)
    db.add(payment)
    await db.commit()
    await db.refresh(payment)
    return payment


@router.get("/payments/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:read")),
):
    result = await db.execute(select(AccountingPayment).where(AccountingPayment.id == payment_id, AccountingPayment.is_deleted == False))
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


@router.patch("/payments/{payment_id}", response_model=PaymentResponse)
async def update_payment(
    payment_id: str,
    data: PaymentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("accounting:write")),
):
    result = await db.execute(select(AccountingPayment).where(AccountingPayment.id == payment_id, AccountingPayment.is_deleted == False))
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(payment, key, value)

    await db.commit()
    await db.refresh(payment)
    return payment