from typing import Optional
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, String
from sqlalchemy.orm import Mapped, mapped_column
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User, UserRole
from app.models.base import BaseModel as DBBaseModel
from app.core.exceptions import NotFoundException, ValidationException
from app.services.audit_service import AuditService

router = APIRouter(tags=["Settings"])


# Pydantic schemas
class CompanySettingsBase(BaseModel):
    name_fr: str
    name_ar: str
    name_en: str
    trade_name_fr: Optional[str] = None
    trade_name_ar: Optional[str] = None
    trade_name_en: Optional[str] = None
    tax_id: Optional[str] = None
    vat_number: Optional[str] = None
    rc_number: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: str = "Morocco"
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: str = "#3B82F6"
    secondary_color: str = "#10B981"
    currency: str = "MAD"
    timezone: str = "Africa/Casablanca"
    date_format: str = "DD/MM/YYYY"
    number_format: str = "fr-MA"
    fiscal_year_start: int = 1


class CompanySettingsCreate(CompanySettingsBase):
    pass


class CompanySettingsUpdate(BaseModel):
    name_fr: Optional[str] = None
    name_ar: Optional[str] = None
    name_en: Optional[str] = None
    trade_name_fr: Optional[str] = None
    trade_name_ar: Optional[str] = None
    trade_name_en: Optional[str] = None
    tax_id: Optional[str] = None
    vat_number: Optional[str] = None
    rc_number: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    currency: Optional[str] = None
    timezone: Optional[str] = None
    date_format: Optional[str] = None
    number_format: Optional[str] = None
    fiscal_year_start: Optional[int] = None


class CompanySettingsResponse(CompanySettingsBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GeneralSettingsResponse(BaseModel):
    company_name: str
    default_language: str
    default_currency: str
    default_timezone: str
    date_format: str
    number_format: str
    maintenance_mode: bool
    registration_enabled: bool


# Company model (simple in-memory for now, could be a DB model)
# In production, this would be a proper Company model in the database
class CompanySettings(DBBaseModel):
    __tablename__ = "company_settings"

    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    trade_name_fr: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    trade_name_ar: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    trade_name_en: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tax_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    vat_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    rc_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    country: Mapped[str] = mapped_column(String(100), default="Morocco", nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    primary_color: Mapped[str] = mapped_column(String(7), default="#3B82F6", nullable=False)
    secondary_color: Mapped[str] = mapped_column(String(7), default="#10B981", nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="Africa/Casablanca", nullable=False)
    date_format: Mapped[str] = mapped_column(String(20), default="DD/MM/YYYY", nullable=False)
    number_format: Mapped[str] = mapped_column(String(20), default="fr-MA", nullable=False)
    fiscal_year_start: Mapped[int] = mapped_column(default=1, nullable=False)


async def get_or_create_company_settings(db: AsyncSession) -> CompanySettings:
    """Get or create company settings (singleton)"""
    result = await db.execute(select(CompanySettings))
    settings = result.scalar_one_or_none()

    if not settings:
        settings = CompanySettings(
            name_fr="FOUZANA",
            name_ar="فوزانة",
            name_en="FOUZANA",
            trade_name_fr="FOUZANA",
            trade_name_ar="فوزانة",
            trade_name_en="FOUZANA",
        )
        db.add(settings)
        await db.commit()
        await db.refresh(settings)

    return settings


@router.get("", response_model=GeneralSettingsResponse)
async def get_general_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:read")),
):
    """Get general system settings"""
    company = await get_or_create_company_settings(db)

    return GeneralSettingsResponse(
        company_name=company.name_fr,
        default_language="fr",
        default_currency=company.currency,
        default_timezone=company.timezone,
        date_format=company.date_format,
        number_format=company.number_format,
        maintenance_mode=False,
        registration_enabled=True,
    )


@router.get("/company", response_model=CompanySettingsResponse)
async def get_company_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:read")),
):
    """Get company settings"""
    company = await get_or_create_company_settings(db)
    return company


@router.patch("/company", response_model=CompanySettingsResponse)
async def update_company_settings(
    data: CompanySettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:write")),
):
    """Update company settings"""
    company = await get_or_create_company_settings(db)

    # Store old values for audit
    old_values = {
        "name_fr": company.name_fr,
        "name_ar": company.name_ar,
        "name_en": company.name_en,
        "tax_id": company.tax_id,
        "vat_number": company.vat_number,
        "rc_number": company.rc_number,
        "address": company.address,
        "city": company.city,
        "country": company.country,
        "phone": company.phone,
        "email": company.email,
        "currency": company.currency,
        "timezone": company.timezone,
    }

    # Update fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(company, field):
            setattr(company, field, value)

    await db.commit()
    await db.refresh(company)

    # Audit log
    audit = AuditService(db)
    new_values = {k: getattr(company, k) for k in old_values.keys()}
    await audit.log(
        user_id=current_user.id,
        action="update",
        entity_type="CompanySettings",
        entity_id=company.id,
        description_fr="Paramètres de l'entreprise mis à jour",
        description_ar="تم تحديث إعدادات الشركة",
        description_en="Company settings updated",
        old_values=old_values,
        new_values=new_values,
        changed_fields=list(update_data.keys()),
    )

    return company


@router.post("/company", response_model=CompanySettingsResponse, status_code=status.HTTP_201_CREATED)
async def create_company_settings(
    data: CompanySettingsCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings:write")),
):
    """Create company settings (only if none exist)"""
    existing = await db.execute(select(CompanySettings))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Company settings already exist")

    company = CompanySettings(**data.model_dump())
    db.add(company)
    await db.commit()
    await db.refresh(company)

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action="create",
        entity_type="CompanySettings",
        entity_id=company.id,
        description_fr="Paramètres de l'entreprise créés",
        description_ar="تم إنشاء إعدادات الشركة",
        description_en="Company settings created",
        new_values=data.model_dump(),
    )

    return company