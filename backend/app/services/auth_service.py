"""Authentication, token rotation, profile management, and password reset service."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
import jwt
from app.core.exceptions import (
    AuthenticationFailedException,
    DuplicateEntityException,
    EntityNotFoundException,
    ScamAlertException,
)
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    hash_token,
    verify_password,
)
from app.models.user import RegisteredDevice, User, UserPreference, UserSession
from app.schemas.auth import (
    ForgotPasswordRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserLogin,
    UserOut,
    UserPreferencesOut,
    UserPreferencesUpdate,
    UserProfileUpdate,
    UserRegister,
)


async def register_user(db: AsyncSession, payload: UserRegister) -> UserOut:
    """Register a new citizen account with default reputation score and preferences."""
    # Check if email is already registered
    existing_user = await db.execute(select(User).where(User.email == payload.email.lower()))
    if existing_user.scalars().first():
        raise DuplicateEntityException("User", "email", payload.email)

    user = User(
        email=payload.email.lower(),
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name.strip(),
        phone_number=payload.phone_number.strip() if payload.phone_number else None,
        role="user",
        reputation_score=10,
        is_active=True,
        is_verified=False,
    )
    db.add(user)
    await db.flush()

    # Create default user preferences
    prefs = UserPreference(
        user_id=user.id,
        notify_email=True,
        notify_push=True,
        notify_sms=False,
        preferred_region="ALL",
        subscribed_categories=[],
        dark_mode=True,
    )
    db.add(prefs)
    await db.commit()
    await db.refresh(user)

    return UserOut.model_validate(user)


async def login_user(
    db: AsyncSession,
    payload: UserLogin,
    client_ip: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> TokenResponse:
    """Authenticate user credentials and issue access and refresh tokens."""
    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    user = result.scalars().first()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise AuthenticationFailedException("Invalid email or password.")

    if not user.is_active:
        raise AuthenticationFailedException("Account is disabled. Please contact support.")

    # Generate tokens
    access_token = create_access_token(subject=user.id, role=user.role)
    refresh_token = create_refresh_token(subject=user.id)
    token_hash = hash_token(refresh_token)

    # Decode refresh token expiration
    decoded_refresh = decode_token(refresh_token)
    expires_at = datetime.fromtimestamp(decoded_refresh["exp"], tz=timezone.utc)

    # Persist session
    session = UserSession(
        user_id=user.id,
        refresh_token_hash=token_hash,
        device_info=user_agent[:255] if user_agent else None,
        ip_address=client_ip,
        is_revoked=False,
        expires_at=expires_at,
    )
    db.add(session)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=1800,  # 30 mins
        user=UserOut.model_validate(user),
    )


async def refresh_user_token(db: AsyncSession, refresh_token: str) -> TokenResponse:
    """Validate refresh token, revoke old session, and issue a fresh token pair (rotation)."""
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise AuthenticationFailedException("Invalid token type. Expected refresh token.")
        user_id = payload.get("sub")
    except jwt.PyJWTError:
        raise AuthenticationFailedException("Invalid or expired refresh token.")

    token_hash = hash_token(refresh_token)
    result = await db.execute(
        select(UserSession).where(
            UserSession.refresh_token_hash == token_hash,
            UserSession.is_revoked.is_(False),
        )
    )
    session = result.scalars().first()
    if not session:
        raise AuthenticationFailedException("Refresh token is invalid or has been revoked.")

    # Retrieve user
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalars().first()
    if not user or not user.is_active:
        raise AuthenticationFailedException("User not found or inactive.")

    # Revoke old session (Rotation)
    session.is_revoked = True
    session.last_activity_at = datetime.now(timezone.utc)

    # Issue new token pair
    new_access_token = create_access_token(subject=user.id, role=user.role)
    new_refresh_token = create_refresh_token(subject=user.id)
    new_token_hash = hash_token(new_refresh_token)

    new_decoded = decode_token(new_refresh_token)
    new_expires_at = datetime.fromtimestamp(new_decoded["exp"], tz=timezone.utc)

    new_session = UserSession(
        user_id=user.id,
        refresh_token_hash=new_token_hash,
        device_info=session.device_info,
        ip_address=session.ip_address,
        is_revoked=False,
        expires_at=new_expires_at,
    )
    db.add(new_session)
    await db.commit()

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=1800,
        user=UserOut.model_validate(user),
    )


async def logout_user(db: AsyncSession, user: User, refresh_token: Optional[str] = None) -> bool:
    """Revoke user session and invalidate refresh token."""
    if refresh_token:
        token_hash = hash_token(refresh_token)
        await db.execute(
            update(UserSession)
            .where(UserSession.refresh_token_hash == token_hash)
            .values(is_revoked=True, last_activity_at=datetime.now(timezone.utc))
        )
    else:
        # Revoke all sessions for this user
        await db.execute(
            update(UserSession)
            .where(UserSession.user_id == user.id)
            .values(is_revoked=True, last_activity_at=datetime.now(timezone.utc))
        )
    await db.commit()
    return True


async def initiate_forgot_password(db: AsyncSession, payload: ForgotPasswordRequest) -> str:
    """Generate secure password reset token (returns token for testing / email delivery)."""
    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    user = result.scalars().first()
    if not user:
        # Return generic token to prevent user enumeration
        return "reset-token-dispatched"

    reset_token = create_password_reset_token(subject=user.id)
    return reset_token


async def complete_reset_password(db: AsyncSession, payload: ResetPasswordRequest) -> bool:
    """Verify reset token and update password."""
    try:
        token_payload = decode_token(payload.token)
        if token_payload.get("type") != "password_reset":
            raise ScamAlertException("Invalid token type for password reset.")
        user_id = token_payload.get("sub")
    except jwt.PyJWTError:
        raise ScamAlertException("Password reset link is invalid or expired.")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise EntityNotFoundException("User", user_id)

    user.hashed_password = get_password_hash(payload.new_password)
    # Revoke all existing sessions on password change
    await db.execute(
        update(UserSession)
        .where(UserSession.user_id == user.id)
        .values(is_revoked=True)
    )
    await db.commit()
    return True


async def update_user_profile(db: AsyncSession, user: User, payload: UserProfileUpdate) -> UserOut:
    """Update profile attributes."""
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.phone_number is not None:
        user.phone_number = payload.phone_number.strip()

    await db.commit()
    await db.refresh(user)
    return UserOut.model_validate(user)


async def update_user_preferences(
    db: AsyncSession,
    user: User,
    payload: UserPreferencesUpdate,
) -> UserPreferencesOut:
    """Update notification preferences for the user."""
    result = await db.execute(select(UserPreference).where(UserPreference.user_id == user.id))
    prefs = result.scalars().first()
    if not prefs:
        prefs = UserPreference(user_id=user.id)
        db.add(prefs)

    if payload.notify_email is not None:
        prefs.notify_email = payload.notify_email
    if payload.notify_push is not None:
        prefs.notify_push = payload.notify_push
    if payload.notify_sms is not None:
        prefs.notify_sms = payload.notify_sms
    if payload.preferred_region is not None:
        prefs.preferred_region = payload.preferred_region
    if payload.subscribed_categories is not None:
        prefs.subscribed_categories = payload.subscribed_categories
    if payload.min_severity is not None:
        prefs.min_severity = payload.min_severity
    if payload.quiet_hours_start is not None:
        prefs.quiet_hours_start = payload.quiet_hours_start
    if payload.quiet_hours_end is not None:
        prefs.quiet_hours_end = payload.quiet_hours_end
    if payload.dark_mode is not None:
        prefs.dark_mode = payload.dark_mode

    await db.commit()
    await db.refresh(prefs)
    return UserPreferencesOut.model_validate(prefs)


async def get_user_preferences(db: AsyncSession, user: User) -> UserPreferencesOut:
    """Retrieve user notification preferences."""
    result = await db.execute(select(UserPreference).where(UserPreference.user_id == user.id))
    prefs = result.scalars().first()
    if not prefs:
        prefs = UserPreference(
            user_id=user.id,
            notify_email=True,
            notify_push=True,
            notify_sms=False,
            preferred_region="ALL",
            subscribed_categories=[],
            dark_mode=True,
        )
        db.add(prefs)
        await db.commit()
        await db.refresh(prefs)
    return UserPreferencesOut.model_validate(prefs)


async def delete_user_account(db: AsyncSession, user: User) -> bool:
    """Permanently delete user account and associated personal credentials."""
    await db.delete(user)
    await db.commit()
    return True
