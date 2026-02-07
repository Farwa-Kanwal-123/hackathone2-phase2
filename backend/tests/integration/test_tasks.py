import pytest
import uuid
from httpx import AsyncClient
from backend.src.utils.jwt import create_jwt_token
from backend.src.config import BETTER_AUTH_SECRET

@pytest.fixture
def auth_headers():
    user_id = str(uuid.uuid4())
    email = f"test_{user_id[:8]}@example.com"
    token = create_jwt_token(user_id, email, BETTER_AUTH_SECRET, 3600)
    return {"Authorization": f"Bearer {token}"}, user_id

@pytest.mark.asyncio
async def test_create_task(client: AsyncClient, auth_headers):
    headers, user_id = auth_headers
    response = await client.post(
        f"/api/users/{user_id}/tasks",
        json={"title": "Test Task", "description": "This is a test task"},
        headers=headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "This is a test task"
    assert data["user_id"] == user_id
    assert "id" in data

@pytest.mark.asyncio
async def test_get_tasks(client: AsyncClient, auth_headers):
    headers, user_id = auth_headers
    # Create a task first
    await client.post(
        f"/api/users/{user_id}/tasks",
        json={"title": "Test Task", "description": "This is a test task"},
        headers=headers
    )

    response = await client.get(f"/api/users/{user_id}/tasks", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data[0]["title"] == "Test Task"
