from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from app.core.database import get_db
from app.api.deps import get_current_user, get_pagination_params, require_permission
from app.models.user import User, UserRole, UserStatus, Permission
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.audit_service import AuditService, AuditAction
from app.core.security import get_password_hash

router = APIRouter()


def apply_filters(query, params: dict, model=User):
    if params.get("search"):
        search = f"%{params['search']}%"
        query = query.where(
            or_(
                model.email.ilike(search),
                model.username.ilike(search),
                model.full_name.ilike(search),
                model.phone.ilike(search),
            )
        )
    if params.get("status"):
        query = query.where(model.status == params["status"])
    if params.get("is_deleted") is not None:
        query = query.where(model.is_deleted == params["is_deleted"])
    if params.get("date_from"):
        query = query.where(model.created_at >= params["date_from"])
    if params.get("date_to"):
        query = query.where(model.created_at <= params["date_to"])
    return query


def apply_sorting(query, params: dict, model=User):
    sort_by = params.get("sort_by") or "created_at"
    sort_order = params.get("sort_order", "desc")

    if hasattr(model, sort_by):
        column = getattr(model, sort_by)
        if sort_order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())
    else:
        query = query.order_by(model.created_at.desc())
    return query


@router.get("", response_model=PaginatedResponse[UserListResponse])
async def list_users(
    params: dict = Depends(get_pagination_params),
    current_user = Depends(require_permission(Permission.USER_READ)),
    db: AsyncSession = Depends(get_db),
):
    query = select(User)
    query = apply_filters(query, params)
    query = apply_sorting(query, params)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Paginate
    page = params["page"]
    page_size = params["page_size"]
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    users = result.scalars().all()

    items = [
        UserListResponse(
            id=str(u.id),
            email=u.email,
            username=u.username,
            full_name=u.full_name,
            phone=u.phone,
            role=u.role,
            status=u.status,
            language=u.language,
            is_superuser=u.is_superuser,
            last_login_at=u.last_login_at,
            created_at=u.created_at,
        )
        for u in users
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


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user = Depends(require_permission(Permission.USER_CREATE)),
    db: AsyncSession = Depends(get_db),
):
    # Check email uniqueness
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        from app.core.exceptions import ConflictException
        raise ConflictException("Email already registered")

    # Check username uniqueness
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        from app.core.exceptions import ConflictException
        raise ConflictException("Username already taken")

    if user_data.password != user_data.confirm_password:
        from app.core.exceptions import ValidationException
        raise ValidationException("Passwords do not match")

    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        phone=user_data.phone,
        role=user_data.role,
        language=user_data.language,
        timezone=user_data.timezone or "Africa/Casablanca",
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Audit
    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="User",
        entity_id=user.id,
        entity_display=user.email,
        description_fr=f"Utilisateur créé: {user.email}",
        description_ar=f"تم إنشاء مستخدم: {user.email}",
        description_en=f"User created: {user.email}",
        new_values={"email": user.email, "username": user.username, "role": user.role.value}
    )

    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        role=user.role,
        status=user.status,
        language=user.language,
        timezone=user.timezone,
        is_superuser=user.is_superuser,
        is_verified=user.is_verified,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: uuid.UUID,
    current_user = Depends(require_permission(Permission.USER_READ)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("User")

    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        role=user.role,
        status=user.status,
        language=user.language,
        timezone=user.timezone,
        is_superuser=user.is_superuser,
        is_verified=user.is_verified,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    user_data: UserUpdate,
    current_user = Depends(require_permission(Permission.USER_UPDATE)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("User")

    # Track changes for audit
    old_values = {
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "phone": user.phone,
        "role": user.role.value,
        "status": user.status.value,
        "language": user.language,
    }

    update_data = user_data.model_dump(exclude_unset=True)

    # Check email uniqueness if changing
    if "email" in update_data and update_data["email"] != user.email:
        result = await db.execute(select(User).where(User.email == update_data["email"]))
        if result.scalar_one_or_none():
            from app.core.exceptions import ConflictException
            raise ConflictException("Email already registered")

    # Check username uniqueness if changing
    if "username" in update_data and update_data["username"] != user.username:
        result = await db.execute(select(User).where(User.username == update_data["username"]))
        if result.scalar_one_or_none():
            from app.core.exceptions import ConflictException
            raise ConflictException("Username already taken")

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    new_values = {
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "phone": user.phone,
        "role": user.role.value,
        "status": user.status.value,
        "language": user.language,
    }

    changed = [k for k in old_values if old_values[k] != new_values[k]]

    # Audit
    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.UPDATE,
        entity_type="User",
        entity_id=user.id,
        entity_display=user.email,
        old_values=old_values,
        new_values=new_values,
        changed_fields=changed,
        description_fr=f"Utilisateur modifié: {user.email}",
        description_ar=f"تم تعديل مستخدم: {user.email}",
        description_en=f"User updated: {user.email}",
    )

    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        role=user.role,
        status=user.status,
        language=user.language,
        timezone=user.timezone,
        is_superuser=user.is_superuser,
        is_verified=user.is_verified,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: uuid.UUID,
    current_user = Depends(require_permission(Permission.USER_DELETE)),
    db: AsyncSession = Depends(get_db),
):
    if user_id == current_user.id:
        from app.core.exceptions import ValidationException
        raise ValidationException("Cannot delete yourself")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("User")

    # Soft delete
    user.is_deleted = True
    user.status = UserStatus.INACTIVE
    await db.commit()

    # Audit
    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.DELETE,
        entity_type="User",
        entity_id=user.id,
        entity_display=user.email,
        description_fr=f"Utilisateur supprimé: {user.email}",
        description_ar=f"تم حذف مستخدم: {user.email}",
        description_en=f"User deleted: {user.email}",
    )

    return MessageResponse(message="User deleted successfully")


@router.post("/bulk", response_model=MessageResponse)
async def bulk_action_users(
    action_data: dict,  # Use UserBulkAction schema
    current_user = Depends(require_permission(Permission.USER_UPDATE)),
    db: AsyncSession = Depends(get_db),
):
    user_ids = action_data.get("user_ids", [])
    action = action_data.get("action")

    if not user_ids:
        from app.core.exceptions import ValidationException
        raise ValidationException("No users selected")

    if current_user.id in user_ids:
        from app.core.exceptions import ValidationException
        raise ValidationException("Cannot perform bulk action on yourself")

    result = await db.execute(select(User).where(User.id.in_(user_ids)))
    users = result.scalars().all()

    count = 0
    for user in users:
        if action == "activate":
            user.status = UserStatus.ACTIVE
            user.is_deleted = False
        elif action == "deactivate":
            user.status = UserStatus.INACTIVE
        elif action == "delete":
            user.is_deleted = True
            user.status = UserStatus.INACTIVE
        elif action == "reset_password":
            # Generate temporary password - in production send via email
            user.hashed_password = get_password_hash("TempPass123!")
        count += 1

    await db.commit()

    audit = AuditService(db)
    await audit.log(
        user_id=current_user.id,
        action=AuditAction.BULK_ACTION,
        entity_type="User",
        entity_id=None,
        description_fr=f"Action groupée '{action}' sur {count} utilisateurs",
        description_ar=f"إجراء جماعي '{action}' على {count} مستخدمين",
        description_en=f"Bulk action '{action}' on {count} users",
        metadata={"action": action, "user_ids": [str(uid) for uid in user_ids], "count": count}
    )

    return MessageResponse(message=f"{action.capitalize()} applied to {count} users")