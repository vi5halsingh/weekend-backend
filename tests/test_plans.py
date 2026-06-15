import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

async def _get_auth_headers(client: AsyncClient, email: str, name: str) -> dict:
    register_payload = {
        "full_name": name,
        "email": email,
        "password": "securepassword123",
        "gender": "MALE",
        "age": 25,
        "profession": "Developer",
        "city": "New York",
        "state": "NY",
        "country": "USA",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "phone_number": "1234567890",
        "whatsapp_number": "1234567890",
        "interests": ["coding"]
    }
    await client.post("/api/v1/auth/register", json=register_payload)
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "securepassword123"}
    )
    token = login_res.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.mark.asyncio
async def test_create_and_join_plan(client: AsyncClient, db: AsyncSession) -> None:
    headers_creator = await _get_auth_headers(client, "creator@example.com", "Creator User")
    headers_joiner = await _get_auth_headers(client, "joiner@example.com", "Joiner User")

    # 1. Create a plan (with AUTO approval)
    plan_payload = {
        "title": "Central Park Picnic",
        "description": "Let's gather for some snacks and board games in Central Park.",
        "activity_type": "Social",
        "date": "2026-06-25",
        "start_time": "12:00:00",
        "end_time": "15:00:00",
        "budget": 15.00,
        "skill_level": "BEGINNER",
        "max_participants": 4,
        "approval_mode": "AUTO",
        "latitude": 40.785091,
        "longitude": -73.968285,
        "city": "New York"
    }

    res = await client.post("/api/v1/plans", json=plan_payload, headers=headers_creator)
    assert res.status_code == 201
    res_data = res.json()
    assert res_data["success"] is True
    plan_id = res_data["data"]["id"]
    assert res_data["data"]["title"] == "Central Park Picnic"
    assert res_data["data"]["participant_count"] == 1  # Creator is automatically registered

    # 2. Query active plans list
    list_res = await client.get("/api/v1/plans", headers=headers_joiner)
    assert list_res.status_code == 200
    assert len(list_res.json()["data"]) == 1

    # 3. Join the plan using the second user
    join_res = await client.post(f"/api/v1/plans/{plan_id}/join", headers=headers_joiner)
    assert join_res.status_code == 200
    assert join_res.json()["data"]["status"] == "APPROVED"  # Since mode is AUTO

    # 4. Fetch list of participants
    parts_res = await client.get(f"/api/v1/plans/{plan_id}/participants", headers=headers_creator)
    assert parts_res.status_code == 200
    assert len(parts_res.json()["data"]) == 2
