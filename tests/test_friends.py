import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from sqlalchemy import select

async def _get_user_and_headers(client: AsyncClient, email: str, name: str) -> tuple[str, dict]:
    register_payload = {
        "full_name": name,
        "email": email,
        "password": "securepassword123",
        "gender": "FEMALE",
        "age": 28,
        "profession": "PM",
        "city": "Austin",
        "state": "Texas",
        "country": "USA",
        "latitude": 30.2672,
        "longitude": -97.7431,
        "phone_number": "1234567890",
        "whatsapp_number": "1234567890",
        "interests": ["networking"]
    }
    res = await client.post("/api/v1/auth/register", json=register_payload)
    user_id = res.json()["data"]["id"]
    
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "securepassword123"}
    )
    token = login_res.json()["data"]["access_token"]
    return user_id, {"Authorization": f"Bearer {token}"}

@pytest.mark.asyncio
async def test_friend_request_flow(client: AsyncClient, db: AsyncSession) -> None:
    sender_id, headers_sender = await _get_user_and_headers(client, "sender@example.com", "Sender Friend")
    receiver_id, headers_receiver = await _get_user_and_headers(client, "receiver@example.com", "Receiver Friend")

    # 1. Send Friend Request
    req_payload = {"receiver_id": receiver_id}
    res = await client.post("/api/v1/friends/request", json=req_payload, headers=headers_sender)
    assert res.status_code == 201
    assert res.json()["success"] is True
    request_id = res.json()["data"]["id"]
    assert res.json()["data"]["status"] == "PENDING"

    # 2. View pending requests on receiver side
    pending_res = await client.get("/api/v1/friends/pending", headers=headers_receiver)
    assert pending_res.status_code == 200
    assert len(pending_res.json()["data"]) == 1
    assert pending_res.json()["data"][0]["id"] == request_id

    # 3. Accept Friend Request
    accept_res = await client.post(
        f"/api/v1/friends/accept?request_id={request_id}",
        headers=headers_receiver
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["success"] is True

    # 4. Verify Friendships list on both sides
    friends_res = await client.get("/api/v1/friends", headers=headers_sender)
    assert friends_res.status_code == 200
    assert len(friends_res.json()["data"]) == 1
    assert friends_res.json()["data"][0]["friend"]["full_name"] == "Receiver Friend"
