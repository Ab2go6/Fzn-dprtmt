from __future__ import annotations
import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import (
    String, Text, ForeignKey, Enum as SQLEnum, DateTime, Numeric, Boolean,
    Integer, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin


class DeliveryStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    FAILED = "failed"
    RETURNED = "returned"


class VehicleStatus(str, enum.Enum):
    AVAILABLE = "available"
    IN_USE = "in_use"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"


class DriverStatus(str, enum.Enum):
    AVAILABLE = "available"
    ON_DELIVERY = "on_delivery"
    ON_BREAK = "on_break"
    OFF_DUTY = "off_duty"
    UNAVAILABLE = "unavailable"


class FuelType(str, enum.Enum):
    DIESEL = "diesel"
    PETROL = "petrol"
    ELECTRIC = "electric"
    HYBRID = "hybrid"
    CNG = "cng"


class Delivery(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "deliveries"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    order_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("sales_orders.id"), nullable=False, index=True)
    driver_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("drivers.id"), nullable=True, index=True)
    vehicle_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("vehicles.id"), nullable=True, index=True)
    route_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("routes.id"), nullable=True)
    status: Mapped[str] = mapped_column(SQLEnum(DeliveryStatus), default=DeliveryStatus.PENDING, nullable=False, index=True)
    delivery_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    planned_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, index=True)
    delivery_address: Mapped[str] = mapped_column(Text, nullable=False)
    delivery_city: Mapped[str] = mapped_column(String(100), nullable=False)
    delivery_state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    delivery_postal_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    delivery_country: Mapped[str] = mapped_column(String(100), default="Morocco", nullable=False)
    delivery_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    proof_of_delivery_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    latitude: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 8), nullable=True)
    longitude: Mapped[Optional[Decimal]] = mapped_column(Numeric(11, 8), nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    order: Mapped["SalesOrder"] = relationship("SalesOrder", back_populates="logistics_deliveries")
    driver: Mapped[Optional["Driver"]] = relationship("Driver", back_populates="deliveries")
    vehicle: Mapped[Optional["Vehicle"]] = relationship("Vehicle", back_populates="deliveries")
    route: Mapped[Optional["Route"]] = relationship("Route", back_populates="deliveries")
    created_by_user: Mapped["User"] = relationship("User", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_deliveries_status_date", "status", "planned_date"),
        Index("ix_deliveries_driver_date", "driver_id", "planned_date"),
    )


class Route(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "routes"

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name_fr: Mapped[str] = mapped_column(String(255), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    description_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    stops_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    estimated_duration: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # minutes
    estimated_distance: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)  # km
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    deliveries: Mapped[List["Delivery"]] = relationship("Delivery", back_populates="route")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])


class Vehicle(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "vehicles"

    license_plate: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    capacity_volume: Mapped[Decimal] = mapped_column(Numeric(10, 3), default=0, nullable=False)  # m3
    capacity_weight: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)  # kg
    fuel_type: Mapped[str] = mapped_column(SQLEnum(FuelType), default=FuelType.DIESEL, nullable=False)
    status: Mapped[str] = mapped_column(SQLEnum(VehicleStatus), default=VehicleStatus.AVAILABLE, nullable=False, index=True)
    driver_id: Mapped[Optional[str]] = mapped_column(UUID(as_uuid=False), ForeignKey("drivers.id"), nullable=True)
    last_maintenance: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    next_maintenance: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    insurance_expiry: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    registration_expiry: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    notes_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    driver: Mapped[Optional["Driver"]] = relationship("Driver", back_populates="vehicle", foreign_keys=[driver_id])
    deliveries: Mapped[List["Delivery"]] = relationship("Delivery", back_populates="vehicle")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])


class Driver(BaseModel, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "drivers"

    employee_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    license_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    license_expiry: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    license_type: Mapped[str] = mapped_column(String(20), default="B", nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(SQLEnum(DriverStatus), default=DriverStatus.AVAILABLE, nullable=False, index=True)
    hire_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    notes_fr: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_ar: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)

    # Relationships
    vehicle: Mapped[Optional["Vehicle"]] = relationship("Vehicle", back_populates="driver")
    deliveries: Mapped[List["Delivery"]] = relationship("Delivery", back_populates="driver")
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_drivers_status_licence", "status", "license_expiry"),
    )


# Import at the end to avoid circular imports
from app.models.customer import SalesOrder
from app.models.user import User