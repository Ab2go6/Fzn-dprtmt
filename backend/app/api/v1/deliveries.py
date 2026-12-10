from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User
from app.models.deliveries import Delivery, Route, Vehicle, Driver
from app.schemas.deliveries import (
    DeliveryCreate, DeliveryUpdate, DeliveryResponse, DeliveryListResponse,
    RouteCreate, RouteUpdate, RouteResponse, RouteListResponse,
    VehicleCreate, VehicleUpdate, VehicleResponse, VehicleListResponse,
    DriverCreate, DriverUpdate, DriverResponse, DriverListResponse,
)

router = APIRouter(tags=["Deliveries & Logistics"])


# ===== Deliveries =====

@router.get("", response_model=DeliveryListResponse)
async def list_deliveries(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    driver_id: Optional[str] = None,
    vehicle_id: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    query = select(Delivery).where(Delivery.is_deleted == False)

    if search:
        query = query.where(
            or_(
                Delivery.code.ilike(f"%{search}%"),
                Delivery.delivery_address.ilike(f"%{search}%"),
                Delivery.delivery_city.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.where(Delivery.status == status)
    if driver_id:
        query = query.where(Delivery.driver_id == driver_id)
    if vehicle_id:
        query = query.where(Delivery.vehicle_id == vehicle_id)
    if date_from:
        query = query.where(Delivery.delivery_date >= date_from)
    if date_to:
        query = query.where(Delivery.delivery_date <= date_to)

    sort_column = getattr(Delivery, sort_by, Delivery.created_at)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    deliveries = result.scalars().all()

    return DeliveryListResponse(
        items=deliveries,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("", response_model=DeliveryResponse, status_code=201)
async def create_delivery(
    data: DeliveryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    delivery = Delivery(**data.model_dump(), created_by=current_user.id)
    db.add(delivery)
    await db.commit()
    await db.refresh(delivery)
    return delivery


@router.get("/{delivery_id}", response_model=DeliveryResponse)
async def get_delivery(
    delivery_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    result = await db.execute(
        select(Delivery)
        .options(
            selectinload(Delivery.order),
            selectinload(Delivery.driver),
            selectinload(Delivery.vehicle),
        )
        .where(Delivery.id == delivery_id, Delivery.is_deleted == False)
    )
    delivery = result.scalar_one_or_none()
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return delivery


@router.patch("/{delivery_id}", response_model=DeliveryResponse)
async def update_delivery(
    delivery_id: str,
    data: DeliveryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Delivery).where(Delivery.id == delivery_id, Delivery.is_deleted == False))
    delivery = result.scalar_one_or_none()
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(delivery, key, value)

    await db.commit()
    await db.refresh(delivery)
    return delivery


@router.post("/{delivery_id}/assign", response_model=DeliveryResponse)
async def assign_delivery(
    delivery_id: str,
    driver_id: Optional[str] = None,
    vehicle_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Delivery).where(Delivery.id == delivery_id, Delivery.is_deleted == False))
    delivery = result.scalar_one_or_none()
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")

    if driver_id:
        driver = await db.execute(select(Driver).where(Driver.id == driver_id, Driver.is_deleted == False))
        if not driver.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Driver not found")
        delivery.driver_id = driver_id

    if vehicle_id:
        vehicle = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id, Vehicle.is_deleted == False))
        if not vehicle.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Vehicle not found")
        delivery.vehicle_id = vehicle_id

    if delivery.status == "pending":
        delivery.status = "assigned"

    await db.commit()
    await db.refresh(delivery)
    return delivery


@router.post("/{delivery_id}/start", response_model=DeliveryResponse)
async def start_delivery(
    delivery_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Delivery).where(Delivery.id == delivery_id, Delivery.is_deleted == False))
    delivery = result.scalar_one_or_none()
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")

    if delivery.status != "assigned":
        raise HTTPException(status_code=400, detail="Only assigned deliveries can be started")

    delivery.status = "in_transit"
    await db.commit()
    await db.refresh(delivery)
    return delivery


@router.post("/{delivery_id}/complete", response_model=DeliveryResponse)
async def complete_delivery(
    delivery_id: str,
    proof_of_delivery_url: Optional[str] = None,
    delivery_notes: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Delivery).where(Delivery.id == delivery_id, Delivery.is_deleted == False))
    delivery = result.scalar_one_or_none()
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")

    if delivery.status != "in_transit":
        raise HTTPException(status_code=400, detail="Only in-transit deliveries can be completed")

    delivery.status = "delivered"
    delivery.delivery_date = func.now()
    if proof_of_delivery_url:
        delivery.proof_of_delivery_url = proof_of_delivery_url
    if delivery_notes:
        delivery.delivery_notes = delivery_notes

    await db.commit()
    await db.refresh(delivery)
    return delivery


# ===== Routes =====

@router.get("/routes", response_model=RouteListResponse)
async def list_routes(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    sort_by: str = Query("code"),
    sort_order: str = Query("asc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    query = select(Route).where(Route.is_deleted == False)

    if search:
        query = query.where(
            or_(
                Route.code.ilike(f"%{search}%"),
                Route.name_fr.ilike(f"%{search}%"),
                Route.name_ar.ilike(f"%{search}%"),
                Route.name_en.ilike(f"%{search}%"),
            )
        )
    if is_active is not None:
        query = query.where(Route.is_active == is_active)

    sort_column = getattr(Route, sort_by, Route.code)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    routes = result.scalars().all()

    return RouteListResponse(
        items=routes,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/routes", response_model=RouteResponse, status_code=201)
async def create_route(
    data: RouteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    existing = await db.execute(select(Route).where(Route.code == data.code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Route code already exists")

    route = Route(**data.model_dump(), created_by=current_user.id)
    db.add(route)
    await db.commit()
    await db.refresh(route)
    return route


@router.get("/routes/{route_id}", response_model=RouteResponse)
async def get_route(
    route_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    result = await db.execute(select(Route).where(Route.id == route_id, Route.is_deleted == False))
    route = result.scalar_one_or_none()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route


@router.patch("/routes/{route_id}", response_model=RouteResponse)
async def update_route(
    route_id: str,
    data: RouteUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Route).where(Route.id == route_id, Route.is_deleted == False))
    route = result.scalar_one_or_none()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    update_data = data.model_dump(exclude_unset=True)
    if "code" in update_data:
        existing = await db.execute(
            select(Route).where(Route.code == update_data["code"], Route.id != route_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Route code already exists")

    for key, value in update_data.items():
        setattr(route, key, value)

    await db.commit()
    await db.refresh(route)
    return route


@router.delete("/routes/{route_id}", status_code=204)
async def delete_route(
    route_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:delete")),
):
    result = await db.execute(select(Route).where(Route.id == route_id, Route.is_deleted == False))
    route = result.scalar_one_or_none()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    route.is_deleted = True
    await db.commit()


# ===== Vehicles =====

@router.get("/vehicles", response_model=VehicleListResponse)
async def list_vehicles(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    fuel_type: Optional[str] = None,
    sort_by: str = Query("license_plate"),
    sort_order: str = Query("asc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    query = select(Vehicle).where(Vehicle.is_deleted == False)

    if search:
        query = query.where(
            or_(
                Vehicle.license_plate.ilike(f"%{search}%"),
                Vehicle.brand.ilike(f"%{search}%"),
                Vehicle.model.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.where(Vehicle.status == status)
    if fuel_type:
        query = query.where(Vehicle.fuel_type == fuel_type)

    sort_column = getattr(Vehicle, sort_by, Vehicle.license_plate)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    vehicles = result.scalars().all()

    return VehicleListResponse(
        items=vehicles,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/vehicles", response_model=VehicleResponse, status_code=201)
async def create_vehicle(
    data: VehicleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    existing = await db.execute(select(Vehicle).where(Vehicle.license_plate == data.license_plate))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="License plate already exists")

    vehicle = Vehicle(**data.model_dump(), created_by=current_user.id)
    db.add(vehicle)
    await db.commit()
    await db.refresh(vehicle)
    return vehicle


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    result = await db.execute(
        select(Vehicle)
        .options(selectinload(Vehicle.driver))
        .where(Vehicle.id == vehicle_id, Vehicle.is_deleted == False)
    )
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@router.patch("/vehicles/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: str,
    data: VehicleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id, Vehicle.is_deleted == False))
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    update_data = data.model_dump(exclude_unset=True)
    if "license_plate" in update_data:
        existing = await db.execute(
            select(Vehicle).where(Vehicle.license_plate == update_data["license_plate"], Vehicle.id != vehicle_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="License plate already exists")

    for key, value in update_data.items():
        setattr(vehicle, key, value)

    await db.commit()
    await db.refresh(vehicle)
    return vehicle


@router.delete("/vehicles/{vehicle_id}", status_code=204)
async def delete_vehicle(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:delete")),
):
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id, Vehicle.is_deleted == False))
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    vehicle.is_deleted = True
    await db.commit()


# ===== Drivers =====

@router.get("/drivers", response_model=DriverListResponse)
async def list_drivers(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: Optional[str] = None,
    status: Optional[str] = None,
    sort_by: str = Query("full_name"),
    sort_order: str = Query("asc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    query = select(Driver).where(Driver.is_deleted == False)

    if search:
        query = query.where(
            or_(
                Driver.full_name.ilike(f"%{search}%"),
                Driver.employee_id.ilike(f"%{search}%"),
                Driver.license_number.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.where(Driver.status == status)

    sort_column = getattr(Driver, sort_by, Driver.full_name)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    drivers = result.scalars().all()

    return DriverListResponse(
        items=drivers,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/drivers", response_model=DriverResponse, status_code=201)
async def create_driver(
    data: DriverCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    existing = await db.execute(select(Driver).where(Driver.employee_id == data.employee_id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Employee ID already exists")

    existing = await db.execute(select(Driver).where(Driver.license_number == data.license_number))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="License number already exists")

    driver = Driver(**data.model_dump(), created_by=current_user.id)
    db.add(driver)
    await db.commit()
    await db.refresh(driver)
    return driver


@router.get("/drivers/{driver_id}", response_model=DriverResponse)
async def get_driver(
    driver_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:read")),
):
    result = await db.execute(
        select(Driver)
        .options(selectinload(Driver.vehicle))
        .where(Driver.id == driver_id, Driver.is_deleted == False)
    )
    driver = result.scalar_one_or_none()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    return driver


@router.patch("/drivers/{driver_id}", response_model=DriverResponse)
async def update_driver(
    driver_id: str,
    data: DriverUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:write")),
):
    result = await db.execute(select(Driver).where(Driver.id == driver_id, Driver.is_deleted == False))
    driver = result.scalar_one_or_none()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    update_data = data.model_dump(exclude_unset=True)
    if "employee_id" in update_data:
        existing = await db.execute(
            select(Driver).where(Driver.employee_id == update_data["employee_id"], Driver.id != driver_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Employee ID already exists")
    if "license_number" in update_data:
        existing = await db.execute(
            select(Driver).where(Driver.license_number == update_data["license_number"], Driver.id != driver_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="License number already exists")

    for key, value in update_data.items():
        setattr(driver, key, value)

    await db.commit()
    await db.refresh(driver)
    return driver


@router.delete("/drivers/{driver_id}", status_code=204)
async def delete_driver(
    driver_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("deliveries:delete")),
):
    result = await db.execute(select(Driver).where(Driver.id == driver_id, Driver.is_deleted == False))
    driver = result.scalar_one_or_none()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    driver.is_deleted = True
    await db.commit()