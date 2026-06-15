import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from sqlalchemy import select

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient, db: AsyncSession) -> None:
    payload = {
        "full_name": "Test User",
        "email": "register_test@example.com",
        "password": "securepassword123",
        "gender": "MALE",
        "age": 25,
        "profession": "Developer",
        "company": "Google",
        "college": "Stanford",
        "bio": "I write code and love weekends.",
        "phone_number": "1234567890",
        "whatsapp_number": "1234567890",
        "city": "Mountain View",
        "state": "California",
        "country": "USA",
        "latitude": 37.4220,
        "longitude": -122.0841,
        "interests": ["hiking", "gaming"]
    }

    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["success"] is True
    assert res_data["data"]["email"] == "register_test@example.com"
    assert "password_hash" not in res_data["data"]

    # Verify user exists in the database
    result = await db.execute(select(User).where(User.email == "register_test@example.com"))
    user = result.scalar_one_or_none()
    assert user is not None
    assert len(user.interests) == 2

@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    payload = {
        "full_name": "Duplicate User",
        "email": "dup@example.com",
        "password": "securepassword123",
        "gender": "FEMALE",
        "age": 22,
        "profession": "Designer",
        "city": "SF",
        "state": "CA",
        "country": "USA",
        "latitude": 37.7749,
        "longitude": -122.4194,
        "phone_number": "1234567890",
        "whatsapp_number": "1234567890",
        "interests": []
    }

    # Register first time
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201

    # Register second time
    response2 = await client.post("/api/v1/auth/register", json=payload)
    assert response2.status_code == 400
    assert response2.json()["success"] is False
    assert "already registered" in response2.json()["message"]

@pytest.mark.asyncio
async def test_login_user(client: AsyncClient) -> None:
    # Register first
    payload = {
        "full_name": "Login User",
        "email": "login_test@example.com",
        "password": "correctpassword",
        "gender": "OTHER",
        "age": 30,
        "profession": "Architect",
        "city": "NY",
        "state": "NY",
        "country": "USA",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "phone_number": "1234567890",
        "whatsapp_number": "1234567890",
        "interests": []
    }
    await client.post("/api/v1/auth/register", json=payload)

    # Login correct credentials
    login_payload = {
        "email": "login_test@example.com",
        "password": "correctpassword"
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["success"] is True
    assert "access_token" in res_data["data"]
    assert "refresh_token" in res_data["data"]

    # Login incorrect credentials
    login_payload_wrong = {
        "email": "login_test@example.com",
        "password": "wrongpassword"
    }
    response_wrong = await client.post("/api/v1/auth/login", json=login_payload_wrong)
    assert response_wrong.status_code == 400
    assert response_wrong.json()["success"] is False
