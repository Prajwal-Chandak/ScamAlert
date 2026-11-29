"""Authentication and user management Pydantic schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    """Payload for citizen registration."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128, description="Strong password (min 8 chars)")
    full_name: str = Field(..., min_length=2, max_length=150)
    phone_number: Optional[str] = Field(None, max_length=20)


class UserLogin(BaseModel):
    """Payload for user login."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class UserOut(BaseModel):
    """Public/authorized representation of a user."""

    id: str
    email: EmailStr
    full_name: str
    phone_number: Optional[str] = None
    role: str
    reputation_score: int
    is_active: bool
    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """JWT Token issuance response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class TokenRefreshRequest(BaseModel):
    """Payload for refresh token exchange."""

    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    """Payload to initiate password reset."""

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Payload to complete password reset with token."""

    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


class UserProfileUpdate(BaseModel):
    """Payload for updating user profile."""

    full_name: Optional[str] = Field(None, min_length=2, max_length=150)
    phone_number: Optional[str] = Field(None, max_length=20)


class UserPreferencesUpdate(BaseModel):
    """Payload for updating user notification preferences."""

    notify_email: Optional[bool] = None
    notify_push: Optional[bool] = None
    notify_sms: Optional[bool] = None
    preferred_region: Optional[str] = None
    subscribed_categories: Optional[List[str]] = None
    min_severity: Optional[str] = None
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None
    dark_mode: Optional[bool] = None


class UserPreferencesOut(BaseModel):
    """User preferences response."""

    notify_email: bool
    notify_push: bool
    notify_sms: bool
    preferred_region: str
    subscribed_categories: List[str]
    min_severity: str = "advisory"
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None
    dark_mode: bool

    model_config = ConfigDict(from_attributes=True)
