from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.core.error import AccessError, NotFoundError
from src.enums.permissions import PermissionEnum
from src.enums.trips import TravelPurposeEnum, TravelTypeEnum
from src.models import TaskTemplate, User
from src.models.trips import Trip
from src.schemas.trips import TripCreate, TripUpdate
from src.services.trips import TripService


@pytest.fixture
def mock_trip_repo():
    return AsyncMock()


@pytest.fixture
def mock_task_repo():
    repo = AsyncMock()
    repo.session = AsyncMock()
    repo.session.add_all = MagicMock()
    repo.session.add = MagicMock()
    repo.session.flush = AsyncMock()
    repo.session.commit = AsyncMock()
    repo.session.refresh = AsyncMock()
    return repo


@pytest.fixture
def mock_template_repo():
    return AsyncMock()


@pytest.fixture
def mock_notification_service():
    return AsyncMock()


@pytest.fixture
def mock_weather_service():
    return AsyncMock()


@pytest.fixture
def mock_geo_service():
    return AsyncMock()


@pytest.fixture
def service(
    mock_trip_repo,
    mock_task_repo,
    mock_template_repo,
    mock_notification_service,
    mock_weather_service,
    mock_geo_service,
):
    return TripService(
        mock_trip_repo,
        mock_task_repo,
        mock_template_repo,
        mock_notification_service,
        mock_weather_service,
        mock_geo_service,
    )


# ============================
# get_trip
# ============================


@pytest.mark.asyncio
async def test_get_trip_success(service, mock_trip_repo):
    trip = Trip(id=1)
    mock_trip_repo.get.return_value = trip

    res = await service.get_trip(1)

    assert res == trip
    mock_trip_repo.get.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_get_trip_not_found(service, mock_trip_repo):
    mock_trip_repo.get.return_value = None

    with pytest.raises(NotFoundError):
        await service.get_trip(1)


# ============================
# get_trips
# ============================


@pytest.mark.asyncio
async def test_get_trips_only_owned(service, mock_trip_repo):
    user = User(id=5)
    trips = [Trip(id=1)]
    mock_trip_repo.get_by_owner.return_value = trips

    res = await service.get_trips(user=user, only_owned=True)

    assert res == trips
    mock_trip_repo.get_by_owner.assert_called_once_with(user)


@pytest.mark.asyncio
async def test_get_trips_as_member(service, mock_trip_repo):
    user = User(id=5)
    trips = [Trip(id=1)]
    mock_trip_repo.get_by_member.return_value = trips

    res = await service.get_trips(user=user, only_owned=False)

    assert res == trips
    mock_trip_repo.get_by_member.assert_called_once_with(user)


# ============================
# check_user_permissions_on_trip
# ============================


@pytest.mark.asyncio
async def test_check_permissions_update_ok(service):
    user = User(id=1)
    trip = Trip(id=10, members=[user])

    await service.check_user_permissions_on_trip(user, trip, PermissionEnum.UPDATE)


@pytest.mark.asyncio
async def test_check_permissions_update_fail(service):
    user = User(id=1)
    trip = Trip(id=10, members=[User(id=2)])

    with pytest.raises(AccessError):
        await service.check_user_permissions_on_trip(user, trip, PermissionEnum.UPDATE)


@pytest.mark.asyncio
async def test_check_permissions_delete_ok(service):
    user = User(id=1)
    trip = Trip(id=10, owner_id=1)

    await service.check_user_permissions_on_trip(user, trip, PermissionEnum.DELETE)


@pytest.mark.asyncio
async def test_check_permissions_delete_fail(service):
    user = User(id=1)
    trip = Trip(id=10, owner_id=99)

    with pytest.raises(AccessError):
        await service.check_user_permissions_on_trip(user, trip, PermissionEnum.DELETE)


# ============================
# update_trip
# ============================


@pytest.mark.asyncio
async def test_update_trip(service, mock_trip_repo):
    trip = Trip(id=1)
    data = TripUpdate(country="Россия", city="Москва")

    mock_trip_repo.update_with_members.return_value = trip

    result = await service.update_trip(trip, data)

    assert result == trip
    mock_trip_repo.update_with_members.assert_called_once_with(trip, data)


# ============================
# delete_trip
# ============================


@pytest.mark.asyncio
async def test_delete_trip(service, mock_trip_repo):
    trip = Trip(id=1)

    await service.delete_trip(trip)

    mock_trip_repo.delete.assert_called_once_with(trip)


# ============================
# match_template
# ============================


@pytest.mark.asyncio
async def test_match_template(service):
    template = TaskTemplate(id=1)
    service.matcher.match = AsyncMock(return_value=True)

    result = await service.match_template(template, {"country": "RU"})

    assert result is True
    service.matcher.match.assert_called_once()


# ============================
# create_trip


@pytest.mark.asyncio
async def test_create_trip_without_autogenerate(service, mock_trip_repo):
    owner = User(id=5)
    trip_data = TripCreate(
        start_date=datetime(2021, 10, 1, tzinfo=UTC),
        end_date=datetime(2021, 10, 10, tzinfo=UTC),
        members_ids=[5],
        auto_generate_tasks=True,
        transport=TravelTypeEnum.PLANE,
        purpose=TravelPurposeEnum.BEACH,
        country="Россия",
        city="Москва",
    )
    trip = Trip(id=10, members=[owner])
    mock_trip_repo.create_by_owner_id.return_value = trip

    res = await service.create_trip(trip_data, owner)

    assert res == trip
    mock_trip_repo.create_by_owner_id.assert_called_once()
