from fastapi import APIRouter, Depends, Request, Response, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import EmailStr

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import UnauthorizedException, ValidationException
from app.api.deps import get_current_user, get_optional_user, get_language
from app.services.auth_service import AuthService
from app.services.audit_service import AuditService
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    Token,
    PasswordChangeRequest,
    PasswordResetRequest,
    PasswordResetConfirm,
    UserProfile,
)
from app.schemas.common import MessageResponse

router = APIRouter()
settings = get_settings()


def get_client_info(request: Request) -> tuple:
    ip = request.client.host if request.client else None
    # Check for forwarded IP
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        ip = forwarded.split(",")[0].strip()
    user_agent = request.headers.get("User-Agent")
    return ip, user_agent


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    response: Response,
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    ip, user_agent = get_client_info(request)
    auth_service = AuthService(db)
    token = await auth_service.login(login_data, ip_address=ip, user_agent=user_agent)

    # Set refresh token as httpOnly cookie for extra security
    response.set_cookie(
        key="refresh_token",
        value=token.refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/api/v1/auth"
    )

    return token


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: Request,
    response: Response,
    refresh_data: RefreshRequest = None,
    db: AsyncSession = Depends(get_db),
):
    # Try to get refresh token from cookie first, then body
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token and refresh_data:
        refresh_token = refresh_data.refresh_token

    if not refresh_token:
        raise UnauthorizedException("Refresh token required")

    ip, user_agent = get_client_info(request)
    auth_service = AuthService(db)
    token = await auth_service.refresh_token(refresh_token, ip_address=ip, user_agent=user_agent)

    # Update cookie
    response.set_cookie(
        key="refresh_token",
        value=token.refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/api/v1/auth"
    )

    return token


@router.post("/logout", response_model=MessageResponse)
async def logout(
    request: Request,
    response: Response,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    refresh_token = request.cookies.get("refresh_token")

    auth_service = AuthService(db)
    if refresh_token:
        await auth_service.logout(refresh_token, current_user.id)

    # Clear cookie
    response.delete_cookie(key="refresh_token", path="/api/v1/auth")

    return MessageResponse(message="Logged out successfully")


@router.post("/logout-all", response_model=MessageResponse)
async def logout_all(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    auth_service = AuthService(db)
    await auth_service.logout_all(current_user.id)

    return MessageResponse(message="Logged out from all devices")


@router.post("/register", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
async def register(
    request: Request,
    register_data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    ip, user_agent = get_client_info(request)
    auth_service = AuthService(db)
    user = await auth_service.register(register_data, ip_address=ip)

    # Return user profile (without tokens - they need to login)
    return UserProfile(
        id=str(user.id),
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        avatar_url=user.avatar_url,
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


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    password_data: PasswordChangeRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if password_data.new_password != password_data.confirm_password:
        raise ValidationException("Passwords do not match")

    auth_service = AuthService(db)
    await auth_service.change_password(current_user.id, password_data.current_password, password_data.new_password)

    return MessageResponse(message="Password changed successfully")


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    request: PasswordResetRequest,
    db: AsyncSession = Depends(get_db),
):
    auth_service = AuthService(db)
    await auth_service.request_password_reset(request.email)

    # Always return success to prevent email enumeration
    return MessageResponse(message="If the email exists, a reset link has been sent")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    reset_data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db),
):
    if reset_data.new_password != reset_data.confirm_password:
        raise ValidationException("Passwords do not match")

    auth_service = AuthService(db)
    await auth_service.confirm_password_reset(reset_data.token, reset_data.new_password)

    return MessageResponse(message="Password reset successfully")


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(get_language),
):
    from app.models.user import get_permissions_for_role

    permissions = [p.value for p in get_permissions_for_role(current_user.role)]

    return UserProfile(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        phone=current_user.phone,
        avatar_url=current_user.avatar_url,
        role=current_user.role,
        status=current_user.status,
        language=current_user.language,
        timezone=current_user.timezone,
        is_superuser=current_user.is_superuser,
        is_verified=current_user.is_verified,
        last_login_at=current_user.last_login_at,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
    )


@router.put("/me", response_model=UserProfile)
async def update_current_user_profile(
    update_data: dict,  # Use UserUpdate schema when created
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(get_language),
):
    # Simple profile update - extend with proper schema
    allowed_fields = ["full_name", "phone", "language", "timezone", "avatar_url"]

    for field, value in update_data.items():
        if field in allowed_fields and hasattr(current_user, field):
            setattr(current_user, field, value)

    await db.commit()
    await db.refresh(current_user)

    from app.models.user import get_permissions_for_role
    permissions = [p.value for p in get_permissions_for_role(current_user.role)]

    return UserProfile(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        phone=current_user.phone,
        avatar_url=current_user.avatar_url,
        role=current_user.role,
        status=current_user.status,
        language=current_user.language,
        timezone=current_user.timezone,
        is_superuser=current_user.is_superuser,
        is_verified=current_user.is_verified,
        last_login_at=current_user.last_login_at,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
    )