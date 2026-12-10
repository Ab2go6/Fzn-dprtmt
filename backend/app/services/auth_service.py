from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
import secrets

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.config import get_settings
from app.core.exceptions import (
    UnauthorizedException,
    ConflictException,
    ValidationException,
    NotFoundException,
)
from app.models.user import User, RefreshToken, UserStatus
from app.schemas.auth import LoginRequest, RegisterRequest, Token, TokenPayload
from app.services.audit_service import AuditService

settings = get_settings()


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)

    async def authenticate(self, email: str, password: str) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            return None

        if not verify_password(password, user.hashed_password):
            return None

        if user.status != UserStatus.ACTIVE:
            return None

        if user.is_deleted:
            return None

        return user

    async def login(self, request: LoginRequest, ip_address: str = None, user_agent: str = None) -> Token:
        user = await self.authenticate(request.email, request.password)

        if not user:
            await self.audit.log(
                user_id=None,
                action="login_failed",
                entity_type="User",
                entity_id=None,
                description_fr=f"Tentative de connexion échouée pour {request.email}",
                description_ar=f"فشل محاولة تسجيل الدخول لـ {request.email}",
                description_en=f"Failed login attempt for {request.email}",
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"email": request.email, "reason": "invalid_credentials_or_inactive"}
            )
            raise UnauthorizedException("Invalid email or password")

        # Update last login
        user.last_login_at = datetime.now(timezone.utc)
        user.failed_login_attempts = 0
        user.locked_until = None
        await self.db.commit()

        # Create tokens
        expires_delta = timedelta(days=30) if request.remember_me else None
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role.value},
            expires_delta=expires_delta
        )

        # Generate a short random refresh token (for bcrypt compatibility - max 72 bytes)
        raw_refresh_token = secrets.token_urlsafe(32)  # ~43 chars, well under 72 bytes
        refresh_token_hash = get_password_hash(raw_refresh_token)
        expires_at = datetime.now(timezone.utc) + (timedelta(days=30) if request.remember_me else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))

        db_refresh = RefreshToken(
            token_hash=refresh_token_hash,
            user_id=user.id,
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.add(db_refresh)
        await self.db.commit()

        # Audit log
        await self.audit.log(
            user_id=user.id,
            action="login",
            entity_type="User",
            entity_id=user.id,
            description_fr=f"Connexion réussie",
            description_ar=f"تسجيل دخول ناجح",
            description_en=f"Successful login",
            ip_address=ip_address,
            user_agent=user_agent
        )

        # Return the raw token to client (they'll use it for refresh)
        return Token(
            access_token=access_token,
            refresh_token=raw_refresh_token,
            expires_in=int((expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)).total_seconds())
        )

    async def refresh_token(self, refresh_token: str, ip_address: str = None, user_agent: str = None) -> Token:
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise ValueError("Not a refresh token")
        except ValueError:
            raise UnauthorizedException("Invalid refresh token")

        user_id = uuid.UUID(payload["sub"])
        token_hash = get_password_hash(refresh_token)

        result = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.user_id == user_id,
                RefreshToken.revoked == False,
                RefreshToken.expires_at > datetime.now(timezone.utc)
            )
        )
        db_token = result.scalar_one_or_none()

        if not db_token:
            raise UnauthorizedException("Refresh token expired or revoked")

        # Get user
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user or user.status != UserStatus.ACTIVE or user.is_deleted:
            raise UnauthorizedException("User not found or inactive")

        # Revoke old refresh token
        db_token.revoked = True

        # Create new tokens
        new_access = create_access_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role.value}
        )
        new_refresh = create_refresh_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role.value}
        )

        # Store new refresh token
        new_refresh_hash = get_password_hash(new_refresh)
        new_expires = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

        new_db_token = RefreshToken(
            token_hash=new_refresh_hash,
            user_id=user.id,
            expires_at=new_expires,
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.add(new_db_token)
        await self.db.commit()

        return Token(
            access_token=new_access,
            refresh_token=new_refresh,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    async def logout(self, refresh_token: str, user_id: uuid.UUID) -> None:
        token_hash = get_password_hash(refresh_token)
        await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.token_hash == token_hash, RefreshToken.user_id == user_id)
            .values(revoked=True)
        )
        await self.db.commit()

        await self.audit.log(
            user_id=user_id,
            action="logout",
            entity_type="User",
            entity_id=user_id,
            description_fr="Déconnexion",
            description_ar="تسجيل خروج",
            description_en="Logout"
        )

    async def logout_all(self, user_id: uuid.UUID) -> None:
        await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked == False)
            .values(revoked=True)
        )
        await self.db.commit()

    async def change_password(self, user_id: uuid.UUID, current_password: str, new_password: str) -> None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        if not verify_password(current_password, user.hashed_password):
            raise ValidationException("Current password is incorrect")

        user.hashed_password = get_password_hash(new_password)
        await self.db.commit()

        # Revoke all refresh tokens
        await self.logout_all(user_id)

        await self.audit.log(
            user_id=user_id,
            action="update",
            entity_type="User",
            entity_id=user_id,
            description_fr="Mot de passe modifié",
            description_ar="تم تغيير كلمة المرور",
            description_en="Password changed",
            changed_fields=["password"]
        )

    async def register(self, request: RegisterRequest, ip_address: str = None) -> User:
        # Check if email exists
        result = await self.db.execute(select(User).where(User.email == request.email))
        if result.scalar_one_or_none():
            raise ConflictException("Email already registered", code="EMAIL_EXISTS")

        # Check if username exists
        result = await self.db.execute(select(User).where(User.username == request.username))
        if result.scalar_one_or_none():
            raise ConflictException("Username already taken", code="USERNAME_EXISTS")

        user = User(
            email=request.email,
            username=request.username,
            hashed_password=get_password_hash(request.password),
            full_name=request.full_name,
            phone=request.phone,
            role=UserRole.VIEWER,  # Default role, admin can change
            language=request.language,
            status=UserStatus.PENDING,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        await self.audit.log(
            user_id=user.id,
            action="create",
            entity_type="User",
            entity_id=user.id,
            description_fr=f"Nouvel utilisateur inscrit: {user.email}",
            description_ar=f"مستخدم جديد مسجل: {user.email}",
            description_en=f"New user registered: {user.email}",
            new_values={"email": user.email, "username": user.username, "role": user.role.value},
            ip_address=ip_address
        )

        return user

    async def request_password_reset(self, email: str) -> str:
        """Generate password reset token (in production, send via email)"""
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            # Don't reveal if email exists
            return "reset_token"

        # In production, generate secure token and send email
        # For now, return a placeholder
        reset_token = create_access_token(
            data={"sub": str(user.id), "type": "password_reset"},
            expires_delta=timedelta(hours=1)
        )

        await self.audit.log(
            user_id=user.id,
            action="update",
            entity_type="User",
            entity_id=user.id,
            description_fr="Demande de réinitialisation de mot de passe",
            description_ar="طلب إعادة تعيين كلمة المرور",
            description_en="Password reset requested"
        )

        return reset_token

    async def confirm_password_reset(self, token: str, new_password: str) -> None:
        try:
            payload = decode_token(token)
            if payload.get("type") != "password_reset":
                raise ValueError("Invalid token type")
        except ValueError:
            raise ValidationException("Invalid or expired reset token")

        user_id = uuid.UUID(payload["sub"])
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        user.hashed_password = get_password_hash(new_password)
        await self.db.commit()

        await self.logout_all(user_id)

        await self.audit.log(
            user_id=user_id,
            action="update",
            entity_type="User",
            entity_id=user_id,
            description_fr="Mot de passe réinitialisé",
            description_ar="تم إعادة تعيين كلمة المرور",
            description_en="Password reset",
            changed_fields=["password"]
        )