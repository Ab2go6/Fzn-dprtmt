from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(from_attributes=True)

    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class FilterParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    search: Optional[str] = None
    sort_by: Optional[str] = None
    sort_order: str = Field(default="desc", pattern=r"^(asc|desc)$")

    # Date range filters
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None

    # Status filter
    status: Optional[str] = None
    is_deleted: bool = False


class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None


class ErrorResponse(BaseModel):
    error: str
    code: str
    detail: Optional[str] = None
    field: Optional[str] = None


class BulkActionRequest(BaseModel):
    ids: List[str] = Field(..., min_length=1)
    action: str


class BulkActionResponse(BaseModel):
    success: int
    failed: int
    errors: List[dict] = []


class SelectOption(BaseModel):
    value: str
    label_fr: str
    label_ar: str
    label_en: str
    disabled: bool = False


class StatsCard(BaseModel):
    label_fr: str
    label_ar: str
    label_en: str
    value: Any
    change: Optional[float] = None
    change_label_fr: Optional[str] = None
    change_label_ar: Optional[str] = None
    change_label_en: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None


class ChartDataPoint(BaseModel):
    label: str
    value: float
    category: Optional[str] = None


class ChartDataset(BaseModel):
    label_fr: str
    label_ar: str
    label_en: str
    data: List[float]
    background_color: Optional[str] = None
    border_color: Optional[str] = None


class ChartResponse(BaseModel):
    labels: List[str]
    datasets: List[ChartDataset]


class HealthCheckResponse(BaseModel):
    status: str
    version: str
    environment: str
    database: str
    timestamp: datetime


class FileUploadResponse(BaseModel):
    filename: str
    url: str
    size: int
    mime_type: str