from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


# ===== BOM Schemas =====

class BOMItemBase(BaseModel):
    component_id: UUID
    quantity: Decimal = Field(default=1, gt=0)
    unit_id: UUID
    unit_cost: Decimal = Field(default=0, ge=0)
    sort_order: int = 0
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class BOMItemCreate(BOMItemBase):
    pass


class BOMItemResponse(BOMItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    bom_id: UUID
    total_cost: Decimal
    created_at: datetime
    component: Optional["ProductResponse"] = None
    unit: Optional["UnitResponse"] = None


class BOMBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    product_id: UUID
    version: str = Field(default="1.0", max_length=20)
    is_active: bool = True
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    items: List[BOMItemCreate] = Field(default_factory=list)


class BOMCreate(BOMBase):
    pass


class BOMUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    product_id: Optional[UUID] = None
    version: Optional[str] = Field(None, max_length=20)
    is_active: Optional[bool] = None
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    items: Optional[List[BOMItemCreate]] = None


class BOMResponse(BOMBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    total_cost: Decimal
    items_count: int
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    product: Optional["ProductResponse"] = None
    items: List[BOMItemResponse] = []


class BOMListResponse(BaseModel):
    items: List[BOMResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Production Order Schemas =====

class ProductionOrderBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    bom_id: UUID
    quantity: Decimal = Field(default=1, gt=0)
    priority: str = Field(default="medium", pattern="^(low|medium|high|urgent)$")
    work_center_id: Optional[UUID] = None
    assigned_to: Optional[UUID] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class ProductionOrderCreate(ProductionOrderBase):
    pass


class ProductionOrderUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    bom_id: Optional[UUID] = None
    quantity: Optional[Decimal] = Field(None, gt=0)
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    work_center_id: Optional[UUID] = None
    assigned_to: Optional[UUID] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[str] = Field(None, pattern="^(planned|in_progress|completed|cancelled|on_hold)$")
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class ProductionOrderResponse(ProductionOrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    produced_quantity: Decimal
    status: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    bom: Optional["BOMResponse"] = None
    work_center: Optional["WorkCenterResponse"] = None
    assignee: Optional["UserResponse"] = None


class ProductionOrderListResponse(BaseModel):
    items: List[ProductionOrderResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Work Center Schemas =====

class WorkCenterBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    capacity_per_hour: Decimal = Field(default=0, ge=0)
    cost_per_hour: Decimal = Field(default=0, ge=0)
    is_active: bool = True


class WorkCenterCreate(WorkCenterBase):
    pass


class WorkCenterUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    capacity_per_hour: Optional[Decimal] = Field(None, ge=0)
    cost_per_hour: Optional[Decimal] = Field(None, ge=0)
    is_active: Optional[bool] = None


class WorkCenterResponse(WorkCenterBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    production_orders: List["ProductionOrderResponse"] = []


class WorkCenterListResponse(BaseModel):
    items: List[WorkCenterResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# Forward references
from app.schemas.product import ProductResponse, UnitResponse
from app.schemas.user import UserResponse

BOMItemResponse.model_rebuild()
BOMResponse.model_rebuild()
ProductionOrderResponse.model_rebuild()
WorkCenterResponse.model_rebuild()