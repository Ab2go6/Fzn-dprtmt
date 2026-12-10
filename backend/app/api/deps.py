from typing import Optional, Generator
from fastapi import Depends, HTTPException, status, Header, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt, JWTError
from pydantic import ValidationError
import uuid

from app.core.config import get_settings
from app.core.database import AsyncSessionLocal
from app.core.security import verify_token_type, ALGORITHM
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.models.user import User, UserRole, UserStatus, Permission, get_permissions_for_role
from app.schemas.auth import TokenPayload

settings = get_settings()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_db() -> Generator[AsyncSession, None, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_exception = UnauthorizedException("Could not validate credentials")

    if not token:
        raise credentials_exception

    try:
        payload = verify_token_type(token, "access")
        token_data = TokenPayload(**payload)
    except (JWTError, ValidationError, ValueError):
        raise credentials_exception

    user_id = uuid.UUID(token_data.sub)
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise credentials_exception

    if user.status != UserStatus.ACTIVE:
        raise ForbiddenException("User account is not active")

    if user.is_deleted:
        raise ForbiddenException("User account has been deleted")

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.status != UserStatus.ACTIVE:
        raise ForbiddenException("Inactive user")
    return current_user


def require_permission(permission: Permission):
    async def permission_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.is_superuser:
            return current_user

        user_permissions = get_permissions_for_role(current_user.role)
        if permission not in user_permissions:
            raise ForbiddenException(f"Permission required: {permission.value}")

        return current_user

    return permission_checker


def require_any_permission(*permissions: Permission):
    async def permission_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.is_superuser:
            return current_user

        user_permissions = get_permissions_for_role(current_user.role)
        if not any(p in user_permissions for p in permissions):
            raise ForbiddenException(f"One of these permissions required: {[p.value for p in permissions]}")

        return current_user

    return permission_checker


def require_role(*roles: UserRole):
    async def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.is_superuser:
            return current_user

        if current_user.role not in roles:
            raise ForbiddenException(f"Role required: {[r.value for r in roles]}")

        return current_user

    return role_checker


# Pagination
def get_pagination_params(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    sort_by: Optional[str] = Query(None, description="Sort field"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$", description="Sort order"),
    search: Optional[str] = Query(None, description="Search term"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    status: Optional[str] = Query(None, description="Filter by status"),
    is_deleted: bool = Query(False, description="Include deleted"),
) -> dict:
    return {
        "page": page,
        "page_size": page_size,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "search": search,
        "date_from": date_from,
        "date_to": date_to,
        "status": status,
        "is_deleted": is_deleted,
    }


# Language header
def get_language(
    accept_language: Optional[str] = Header(None, alias="Accept-Language"),
) -> str:
    if not accept_language:
        return settings.DEFAULT_LANGUAGE

    # Parse Accept-Language header (e.g., "fr-FR,fr;q=0.9,ar;q=0.8,en;q=0.7")
    for lang_part in accept_language.split(","):
        lang = lang_part.split(";")[0].strip().lower()
        if lang.startswith("fr"):
            return "fr"
        if lang.startswith("ar"):
            return "ar"
        if lang.startswith("en"):
            return "en"

    return settings.DEFAULT_LANGUAGE


# Optional current user (for public endpoints that can benefit from auth)
async def get_optional_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> Optional[User]:
    if not token:
        return None

    try:
        payload = verify_token_type(token, "access")
        token_data = TokenPayload(**payload)
        user_id = uuid.UUID(token_data.sub)
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if user and user.status == UserStatus.ACTIVE and not user.is_deleted:
            return user
    except Exception:
        pass

    return None