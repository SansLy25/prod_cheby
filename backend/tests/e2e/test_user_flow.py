from datetime import UTC, datetime, timedelta

import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_user_flow(client: AsyncClient) -> None:
    # Registration
    response = await client.post(
        "/api/v1/users/auth/register",
        json={
            "email": "test12@example.com",
            "password": "password123SDf.",
            "first_name": "Alex",
            "second_name": "John",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    register_data = response.json()
    assert "user" in register_data
    assert "tokens" in register_data

    access_token = register_data["tokens"]["access_token"]

    # Login
    response = await client.post(
        "/api/v1/users/auth/login",
        json={"email": "test12@example.com", "password": "password123SDf."},
    )
    assert response.status_code == status.HTTP_200_OK
    login_data = response.json()
    assert "access_token" in login_data

    # Profile
    response = await client.get(
        "/api/v1/users/profile",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    profile_data = response.json()
    assert profile_data["email"] == "test12@example.com"


@pytest.mark.asyncio
async def test_user_trip_flow(client: AsyncClient) -> None:
    # --- Регистрация пользователя ---
    response = await client.post(
        "/api/v1/users/auth/register",
        json={
            "email": "testtrip@example.com",
            "password": "password123SDf.",
            "first_name": "Alex",
            "second_name": "John",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    register_data = response.json()
    assert "user" in register_data
    assert "tokens" in register_data

    access_token = register_data["tokens"]["access_token"]

    # --- Создание поездки ---
    start_date = datetime.now(tz=UTC)
    end_date = start_date + timedelta(days=30)

    trip_payload = {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "destination_type": "domestic",
        "city": "Новосибирск",
        "country": "Россия",
        "description": "Тестовая поездка",
        "purpose": "culture",
        "transport": "plane",
        "with_kids": False,
        "with_pets": False,
        "kids_ages": [0],
        "members_ids": [0],
        "auto_generate_tasks": True,
    }

    response = await client.post(
        "/api/v1/trips",  # как в твоем проекте
        json=trip_payload,
        headers={"Authorization": f"Bearer {access_token}"},
        follow_redirects=True,  # <- важно, чтобы 307 редирект не ломал тест
    )
    assert response.status_code == status.HTTP_201_CREATED
    trip_data = response.json()
    assert trip_data["city"] == "Новосибирск"
    assert trip_data["country"] == "Россия"


@pytest.mark.asyncio
async def test_user_trip_with_task_flow(client: AsyncClient) -> None:
    # --- Регистрация пользователя ---
    response = await client.post(
        "/api/v1/users/auth/register",
        json={
            "email": "taskuser@example.com",
            "password": "password123SDf.",
            "first_name": "Alex",
            "second_name": "John",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    register_data = response.json()
    access_token = register_data["tokens"]["access_token"]

    # --- Создание поездки ---
    start_date = datetime.now(tz=UTC)
    end_date = start_date + timedelta(days=30)

    trip_payload = {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "destination_type": "domestic",
        "city": "Новосибирск",
        "country": "Россия",
        "description": "Тестовая поездка",
        "purpose": "culture",
        "transport": "plane",
        "with_kids": False,
        "with_pets": False,
        "kids_ages": [0],
        "members_ids": [0],
        "auto_generate_tasks": True,
    }

    response = await client.post(
        "/api/v1/trips",
        json=trip_payload,
        headers={"Authorization": f"Bearer {access_token}"},
        follow_redirects=True,
    )
    assert response.status_code in (status.HTTP_201_CREATED, status.HTTP_307_TEMPORARY_REDIRECT)
    trip_data = response.json()
    trip_id = trip_data["id"]

    # --- Создание задачи для поездки ---
    task_payload = {
        "title": "Test Task",
        "description": "Task for testing",
        "due_time": (datetime.now(tz=UTC) + timedelta(days=1)).isoformat(),
        "status": "pending",
        "categories_ids": [0],
        "is_common": True,
    }

    response = await client.post(
        f"/api/v1/tasks/trip/{trip_id}",
        json=task_payload,
        headers={"Authorization": f"Bearer {access_token}"},
        follow_redirects=True,
    )
    assert response.status_code in (status.HTTP_201_CREATED, status.HTTP_307_TEMPORARY_REDIRECT)
