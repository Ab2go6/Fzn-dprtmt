from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func, or_, join
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import uuid
from decimal import Decimal

from app.core.database import get_db
from app.api.deps import get_current_user, get_pagination_params, require_permission, get_language
from app.models.product import Product, ProductType, ProductStatus, Category, Unit, ProductVariant
from app.schemas.product import (
    ProductCreate, ProductUpdate, ProductResponse, ProductListResponse,
    CategoryCreate, CategoryUpdate, CategoryResponse,
    UnitCreate, UnitUpdate, UnitResponse,
    ProductVariantCreate, ProductVariantUpdate, ProductVariantResponse,
)
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.audit_service import AuditService, AuditAction
from app.core.exceptions import NotFoundException, ConflictException, ValidationException

router = APIRouter()


def apply_product_filters(query, params: dict):
    if params.get("search"):
        search = f"%{params['search']}%"
        query = query.where(
            or_(
                Product.sku.ilike(search),
                Product.barcode.ilike(search),
                Product.name_fr.ilike(search),
                Product.name_ar.ilike(search),
                Product.name_en.ilike(search),
            )
        )
    if params.get("status"):
        query = query.where(Product.status == params["status"])
    if params.get("product_type"):
        query = query.where(Product.product_type == params["product_type"])
    if params.get("category_id"):
        query = query.where(Product.category_id == uuid.UUID(params["category_id"]))
    if params.get("is_deleted") is not None:
        query = query.where(Product.is_deleted == params["is_deleted"])
    return query


@router.get("", response_model=PaginatedResponse[ProductListResponse])
async def list_products(
    category_id: Optional[str] = Query(None),
    product_type: Optional[ProductType] = Query(None),
    low_stock: bool = Query(False),
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("product:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Product).options(selectinload(Product.category), selectinload(Product.base_unit))
    query = apply_product_filters(query, params)

    if category_id:
        query = query.where(Product.category_id == uuid.UUID(category_id))
    if product_type:
        query = query.where(Product.product_type == product_type)
    if low_stock:
        # This would need a subquery with stock levels - simplified for now
        query = query.where(Product.min_stock_level > 0)

    query = apply_sorting(query, params, Product)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    products = result.scalars().all()

    items = [
        ProductListResponse(
            id=str(p.id),
            sku=p.sku,
            barcode=p.barcode,
            name_fr=p.name_fr,
            name_ar=p.name_ar,
            name_en=p.name_en,
            product_type=p.product_type,
            status=p.status,
            category_id=str(p.category_id) if p.category_id else None,
            category_name_fr=p.category.name_fr if p.category else None,
            standard_cost=p.standard_cost,
            standard_price=p.standard_price,
            tax_rate=p.tax_rate,
            min_stock_level=p.min_stock_level,
            current_stock=Decimal("0"),  # Would come from stock query
            created_at=p.created_at,
            updated_at=p.updated_at,
        )
        for p in products
    ]

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


def apply_sorting(query, params: dict, model):
    sort_by = params.get("sort_by") or "created_at"
    sort_order = params.get("sort_order", "desc")
    if hasattr(model, sort_by):
        column = getattr(model, sort_by)
        query = query.order_by(column.desc() if sort_order == "desc" else column.asc())
    else:
        query = query.order_by(model.created_at.desc())
    return query


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user = Depends(require_permission("product:create")),
    db: AsyncSession = Depends(get_db),
):
    # Check SKU uniqueness
    result = await db.execute(select(Product).where(Product.sku == product_data.sku))
    if result.scalar_one_or_none():
        raise ConflictException("SKU already exists")

    if product_data.barcode:
        result = await db.execute(select(Product).where(Product.barcode == product_data.barcode))
        if result.scalar_one_or_none():
            raise ConflictException("Barcode already exists")

    # Validate foreign keys
    for field, model in [
        ("category_id", Category),
        ("base_unit_id", Unit),
        ("purchase_unit_id", Unit),
        ("sales_unit_id", Unit),
    ]:
        value = getattr(product_data, field)
        if value:
            result = await db.execute(select(model).where(model.id == uuid.UUID(value)))
            if not result.scalar_one_or_none():
                raise ValidationException(f"Invalid {field}")

    product = Product(**product_data.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product, ["category", "base_unit", "purchase_unit", "sales_unit"])

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="Product",
        entity_id=product.id,
        entity_display=product.sku,
        description_fr=f"Produit créé: {product.sku} - {product.name_fr}",
        description_ar=f"تم إنشاء منتج: {product.sku} - {product.name_fr}",
        description_en=f"Product created: {product.sku} - {product.name_fr}",
        new_values=product_data.model_dump()
    )

    return ProductResponse.model_validate(product, from_attributes=True)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: uuid.UUID,
    current_user = Depends(require_permission("product:read")),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(get_language),
):
    result = await db.execute(
        select(Product)
        .options(
            selectinload(Product.category),
            selectinload(Product.base_unit),
            selectinload(Product.purchase_unit),
            selectinload(Product.sales_unit),
            selectinload(Product.variants),
        )
        .where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()

    if not product:
        raise NotFoundException("Product")

    return ProductResponse.model_validate(product, from_attributes=True)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: uuid.UUID,
    product_data: ProductUpdate,
    current_user = Depends(require_permission("product:update")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if not product:
        raise NotFoundException("Product")

    old_values = {k: getattr(product, k) for k in product_data.model_dump(exclude_unset=True).keys()}

    update_data = product_data.model_dump(exclude_unset=True)

    if "sku" in update_data and update_data["sku"] != product.sku:
        result = await db.execute(select(Product).where(Product.sku == update_data["sku"]))
        if result.scalar_one_or_none():
            raise ConflictException("SKU already exists")

    if "barcode" in update_data and update_data["barcode"] and update_data["barcode"] != product.barcode:
        result = await db.execute(select(Product).where(Product.barcode == update_data["barcode"]))
        if result.scalar_one_or_none():
            raise ConflictException("Barcode already exists")

    for field, value in update_data.items():
        if field.endswith("_id") and value:
            setattr(product, field, uuid.UUID(value))
        else:
            setattr(product, field, value)

    await db.commit()
    await db.refresh(product, ["category", "base_unit", "purchase_unit", "sales_unit"])

    new_values = {k: getattr(product, k) for k in old_values.keys()}
    changed = [k for k in old_values if old_values[k] != new_values[k]]

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.UPDATE,
        entity_type="Product",
        entity_id=product.id,
        entity_display=product.sku,
        old_values=old_values,
        new_values=new_values,
        changed_fields=changed,
        description_fr=f"Produit modifié: {product.sku}",
        description_ar=f"تم تعديل منتج: {product.sku}",
        description_en=f"Product updated: {product.sku}",
    )

    return ProductResponse.model_validate(product, from_attributes=True)


@router.delete("/{product_id}", response_model=MessageResponse)
async def delete_product(
    product_id: uuid.UUID,
    current_user = Depends(require_permission("product:delete")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if not product:
        raise NotFoundException("Product")

    product.is_deleted = True
    product.status = ProductStatus.DISCONTINUED
    await db.commit()

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.DELETE,
        entity_type="Product",
        entity_id=product.id,
        entity_display=product.sku,
        description_fr=f"Produit supprimé: {product.sku}",
        description_ar=f"تم حذف منتج: {product.sku}",
        description_en=f"Product deleted: {product.sku}",
    )

    return MessageResponse(message="Product deleted successfully")


# Category endpoints
@router.get("/categories/tree", response_model=list[CategoryResponse])
async def get_category_tree(
    current_user = Depends(require_permission("product:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Category)
        .where(Category.parent_id == None, Category.is_deleted == False)
        .order_by(Category.sort_order)
    )
    root_categories = result.scalars().all()
    return [CategoryResponse.model_validate(c, from_attributes=True) for c in root_categories]


@router.get("/categories", response_model=PaginatedResponse[CategoryResponse])
async def list_categories(
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission("product:read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(Category).options(selectinload(Category.children))
    query = query.where(Category.is_deleted == params.get("is_deleted", False))

    if params.get("search"):
        search = f"%{params['search']}%"
        query = query.where(
            or_(
                Category.code.ilike(search),
                Category.name_fr.ilike(search),
                Category.name_ar.ilike(search),
                Category.name_en.ilike(search),
            )
        )

    query = query.order_by(Category.sort_order, Category.name_fr)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    categories = result.scalars().all()

    items = [CategoryResponse.model_validate(c, from_attributes=True) for c in categories]

    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total, has_prev=page > 1
    )


@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user = Depends(require_permission("product:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Category).where(Category.code == category_data.code))
    if result.scalar_one_or_none():
        raise ConflictException("Category code already exists")

    if category_data.parent_id:
        result = await db.execute(select(Category).where(Category.id == uuid.UUID(category_data.parent_id)))
        if not result.scalar_one_or_none():
            raise ValidationException("Parent category not found")

    category = Category(**category_data.model_dump())
    db.add(category)
    await db.commit()
    await db.refresh(category)

    return CategoryResponse.model_validate(category, from_attributes=True)


# Unit endpoints
@router.get("/units", response_model=list[UnitResponse])
async def list_units(
    current_user = Depends(require_permission("product:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Unit).where(Unit.is_deleted == False).order_by(Unit.code)
    )
    units = result.scalars().all()
    return [UnitResponse.model_validate(u, from_attributes=True) for u in units]


@router.post("/units", response_model=UnitResponse, status_code=status.HTTP_201_CREATED)
async def create_unit(
    unit_data: UnitCreate,
    current_user = Depends(require_permission("product:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Unit).where(Unit.code == unit_data.code))
    if result.scalar_one_or_none():
        raise ConflictException("Unit code already exists")

    unit = Unit(**unit_data.model_dump())
    db.add(unit)
    await db.commit()
    await db.refresh(unit)

    return UnitResponse.model_validate(unit, from_attributes=True)


# Variant endpoints
@router.get("/{product_id}/variants", response_model=list[ProductVariantResponse])
async def list_variants(
    product_id: uuid.UUID,
    current_user = Depends(require_permission("product:read")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ProductVariant)
        .where(ProductVariant.product_id == product_id, ProductVariant.is_deleted == False)
        .order_by(ProductVariant.sku)
    )
    variants = result.scalars().all()
    return [ProductVariantResponse.model_validate(v, from_attributes=True) for v in variants]


@router.post("/{product_id}/variants", response_model=ProductVariantResponse, status_code=status.HTTP_201_CREATED)
async def create_variant(
    product_id: uuid.UUID,
    variant_data: ProductVariantCreate,
    current_user = Depends(require_permission("product:create")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise NotFoundException("Product")

    result = await db.execute(select(ProductVariant).where(ProductVariant.sku == variant_data.sku))
    if result.scalar_one_or_none():
        raise ConflictException("Variant SKU already exists")

    if variant_data.barcode:
        result = await db.execute(select(ProductVariant).where(ProductVariant.barcode == variant_data.barcode))
        if result.scalar_one_or_none():
            raise ConflictException("Barcode already exists")

    variant = ProductVariant(product_id=product_id, **variant_data.model_dump(exclude={"product_id"}))
    db.add(variant)
    await db.commit()
    await db.refresh(variant)

    return ProductVariantResponse.model_validate(variant, from_attributes=True)