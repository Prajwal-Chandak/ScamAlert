"""Authentication, JWT issuance, password reset, and session tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_and_login_success(client: AsyncClient):
    """Test successful citizen registration followed by login."""
    email = "new.user@example.com"
    # 1. Register
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword456!",
            "full_name": "Priya Sharma",
            "phone_number": "+919876543211",
        },
    )
    assert reg_res.status_code == 201
    user_data = reg_res.json()
    assert user_data["email"] == email
    assert user_data["role"] == "user"
    assert user_data["reputation_score"] == 10

    # 2. Login
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "SecurePassword456!"},
    )
    assert login_res.status_code == 200
    tokens = login_res.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["user"]["email"] == email


@pytest.mark.asyncio
async def test_duplicate_registration_rejected(client: AsyncClient):
    """Test that registering an existing email returns 409 Conflict."""
    email = "dup.user@example.com"
    # First registration
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": "First User"},
    )
    # Duplicate registration
    res = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": "Duplicate User"},
    )
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"]


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    """Test that wrong password returns 401 Unauthorized."""
    email = "valid.user@example.com"
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "CorrectPassword123!", "full_name": "Valid User"},
    )
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "WrongPassword!"},
    )
    assert res.status_code == 401
    assert "Invalid email or password" in res.json()["detail"]


@pytest.mark.asyncio
async def test_token_refresh(client: AsyncClient):
    """Test refresh token exchange and rotation."""
    email = "refresh.user@example.com"
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": "Refresh User"},
    )
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    refresh_tok = login_res.json()["refresh_token"]

    # Exchange refresh token
    refresh_res = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_tok},
    )
    assert refresh_res.status_code == 200
    new_tokens = refresh_res.json()
    assert "access_token" in new_tokens
    assert new_tokens["refresh_token"] != refresh_tok  # Rotated


@pytest.mark.asyncio
async def test_forgot_and_reset_password(client: AsyncClient):
    """Test initiating and completing password reset."""
    email = "reset.user@example.com"
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "OldPassword123!", "full_name": "Reset User"},
    )

    # Request reset token
    forgot_res = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": email},
    )
    assert forgot_res.status_code == 200
    message = forgot_res.json()["message"]
    # Extract token returned in test message
    token = message.split("Token for testing: ")[1].rstrip(")")

    # Complete reset
    reset_res = await client.post(
        "/api/v1/auth/reset-password",
        json={"token": token, "new_password": "NewBrandPassword123!"},
    )
    assert reset_res.status_code == 200

    # Verify login with new password
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "NewBrandPassword123!"},
    )
    assert login_res.status_code == 200


@pytest.mark.asyncio
async def test_get_me_and_delete_account(client: AsyncClient):
    """Test getting current user profile and account deletion."""
    email = "delete.user@example.com"
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": "Delete Me"},
    )
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # Get Me
    me_res = await client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email

    # Delete Account
    del_res = await client.delete("/api/v1/auth/account", headers=headers)
    assert del_res.status_code == 200

    # Verify user cannot log in anymore
    relogin_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert relogin_res.status_code == 401
