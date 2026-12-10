from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from app.models.user import UserRole, UserStatus, Permission


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100, pattern=r"^[a-zA-Z0-9_.-]+$")
    full_name: str = Field(..., min_length=2, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    role: UserRole = UserRole.VIEWER
    language: str = Field(default="fr", pattern=r"^(fr|ar|en)$")
    timezone: str = Field(default="Africa/Casablanca")
    is_active: bool = True


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@company.ma",
                "username": "john.doe",
                "full_name": "John Doe",
                "phone": "+212600000000",
                "role": "sales",
                "language": "fr",
                "password": "SecurePass123",
                "confirm_password": "SecurePass123"
            }
        }


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100, pattern=r"^[a-zA-Z0-9_.-]+$")
    full_name: Optional[str] = Field(None, min_length=2, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    role: Optional[UserRole] = None
    language: Optional[str] = Field(None, pattern=r"^(fr|ar|en)$")
    timezone: Optional[str] = None
    is_active: Optional[bool] = None
    status: Optional[UserStatus] = None
    avatar_url: Optional[str] = Field(None, max_length=500)


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: UserStatus
    is_superuser: bool
    is_verified: bool
    last_login_at: Optional[datetime]
    failed_login_attempts: int
    created_at: datetime
    updated_at: datetime


class UserListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    username: str
    full_name: str
    phone: Optional[str]
    role: UserRole
    status: UserStatus
    language: str
    is_superuser: bool
    last_login_at: Optional[datetime]
    created_at: datetime


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    username: str
    full_name: str
    phone: Optional[str]
    avatar_url: Optional[str]
    role: UserRole
    status: UserStatus
    language: str
    timezone: str
    is_superuser: bool
    is_verified: bool
    last_login_at: Optional[datetime]
    created_at: datetime
    permissions: List[str] = []


class UserBulkAction(BaseModel):
    user_ids: List[str] = Field(..., min_length=1)
    action: str = Field(..., pattern=r"^(activate|deactivate|delete|reset_password)$")


# Alias for backward compatibility
UserProfile = UserProfileResponse


class PasswordResetByAdmin(BaseModel):
    user_id: str
    new_password: str = Field(..., min_length=8, max_length=128)
    send_email: bool = True