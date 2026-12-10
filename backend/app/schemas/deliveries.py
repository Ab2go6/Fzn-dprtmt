from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


# ===== Delivery Schemas =====

class DeliveryBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    order_id: UUID
    driver_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    route_id: Optional[UUID] = None
    planned_date: Optional[datetime] = None
    delivery_address: str = Field(..., min_length=1)
    delivery_city: str = Field(..., min_length=1, max_length=100)
    delivery_state: Optional[str] = Field(None, max_length=100)
    delivery_postal_code: Optional[str] = Field(None, max_length=20)
    delivery_country: str = Field(default="Morocco", max_length=100)
    delivery_notes: Optional[str] = None
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)


class DeliveryCreate(DeliveryBase):
    pass


class DeliveryUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    order_id: Optional[UUID] = None
    driver_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    route_id: Optional[UUID] = None
    planned_date: Optional[datetime] = None
    delivery_address: Optional[str] = None
    delivery_city: Optional[str] = Field(None, max_length=100)
    delivery_state: Optional[str] = Field(None, max_length=100)
    delivery_postal_code: Optional[str] = Field(None, max_length=20)
    delivery_country: Optional[str] = Field(None, max_length=100)
    delivery_notes: Optional[str] = None
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    status: Optional[str] = Field(None, pattern="^(pending|assigned|in_transit|delivered|failed|returned)$")


class DeliveryResponse(DeliveryBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    delivery_date: Optional[datetime] = None
    proof_of_delivery_url: Optional[str] = None
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    order: Optional["SalesOrderResponse"] = None
    driver: Optional["DriverResponse"] = None
    vehicle: Optional["VehicleResponse"] = None
    route: Optional["RouteResponse"] = None


class DeliveryListResponse(BaseModel):
    items: List[DeliveryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Route Schemas =====

class RouteBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    name_fr: str = Field(..., min_length=1, max_length=255)
    name_ar: str = Field(..., min_length=1, max_length=255)
    name_en: str = Field(..., min_length=1, max_length=255)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    is_active: bool = True
    estimated_duration: int = Field(default=0, ge=0)  # minutes
    estimated_distance: Decimal = Field(default=0, ge=0)  # km


class RouteCreate(RouteBase):
    pass


class RouteUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    name_fr: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, min_length=1, max_length=255)
    name_en: Optional[str] = Field(None, min_length=1, max_length=255)
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    is_active: Optional[bool] = None
    estimated_duration: Optional[int] = Field(None, ge=0)
    estimated_distance: Optional[Decimal] = Field(None, ge=0)


class RouteResponse(RouteBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    stops_count: int
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    deliveries: List["DeliveryResponse"] = []


class RouteListResponse(BaseModel):
    items: List[RouteResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Vehicle Schemas =====

class VehicleBase(BaseModel):
    license_plate: str = Field(..., min_length=1, max_length=20)
    brand: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1900, le=2100)
    capacity_volume: Decimal = Field(default=0, ge=0)  # m3
    capacity_weight: Decimal = Field(default=0, ge=0)  # kg
    fuel_type: str = Field(default="diesel", pattern="^(diesel|petrol|electric|hybrid|cng)$")
    status: str = Field(default="available", pattern="^(available|in_use|maintenance|out_of_service)$")
    last_maintenance: Optional[datetime] = None
    next_maintenance: Optional[datetime] = None
    insurance_expiry: Optional[datetime] = None
    registration_expiry: Optional[datetime] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    license_plate: Optional[str] = Field(None, min_length=1, max_length=20)
    brand: Optional[str] = Field(None, min_length=1, max_length=100)
    model: Optional[str] = Field(None, min_length=1, max_length=100)
    year: Optional[int] = Field(None, ge=1900, le=2100)
    capacity_volume: Optional[Decimal] = Field(None, ge=0)
    capacity_weight: Optional[Decimal] = Field(None, ge=0)
    fuel_type: Optional[str] = Field(None, pattern="^(diesel|petrol|electric|hybrid|cng)$")
    status: Optional[str] = Field(None, pattern="^(available|in_use|maintenance|out_of_service)$")
    last_maintenance: Optional[datetime] = None
    next_maintenance: Optional[datetime] = None
    insurance_expiry: Optional[datetime] = None
    registration_expiry: Optional[datetime] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class VehicleResponse(VehicleBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    driver_id: Optional[UUID] = None
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    driver: Optional["DriverResponse"] = None
    deliveries: List["DeliveryResponse"] = []


class VehicleListResponse(BaseModel):
    items: List[VehicleResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ===== Driver Schemas =====

class DriverBase(BaseModel):
    employee_id: str = Field(..., min_length=1, max_length=50)
    full_name: str = Field(..., min_length=1, max_length=255)
    license_number: str = Field(..., min_length=1, max_length=50)
    license_expiry: datetime
    license_type: str = Field(default="B", max_length=20)
    phone: Optional[str] = Field(None, max_length=30)
    email: Optional[str] = Field(None, max_length=255)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    status: str = Field(default="available", pattern="^(available|on_delivery|on_break|off_duty|unavailable)$")
    hire_date: datetime
    vehicle_id: Optional[UUID] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class DriverCreate(DriverBase):
    pass


class DriverUpdate(BaseModel):
    employee_id: Optional[str] = Field(None, min_length=1, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    license_number: Optional[str] = Field(None, min_length=1, max_length=50)
    license_expiry: Optional[datetime] = None
    license_type: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=30)
    email: Optional[str] = Field(None, max_length=255)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = Field(None, pattern="^(available|on_delivery|on_break|off_duty|unavailable)$")
    hire_date: Optional[datetime] = None
    vehicle_id: Optional[UUID] = None
    notes_fr: Optional[str] = None
    notes_ar: Optional[str] = None
    notes_en: Optional[str] = None


class DriverResponse(DriverBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    vehicle: Optional["VehicleResponse"] = None
    deliveries: List["DeliveryResponse"] = []


class DriverListResponse(BaseModel):
    items: List[DriverResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# Forward references
from app.schemas.customer import SalesOrderResponse

DeliveryResponse.model_rebuild()
RouteResponse.model_rebuild()
VehicleResponse.model_rebuild()
DriverResponse.model_rebuild()