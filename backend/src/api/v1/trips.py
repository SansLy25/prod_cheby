from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from src.core.error import AccessError, NotFoundError
from src.dependencies.users import get_current_user
from src.models.users import User
from src.schemas.trips import TripCreate, TripRead, TripUpdate
from src.services.trips import TripService, get_trip_service

router = APIRouter(prefix="/trips", tags=["Путешествия"])


@router.post("/", response_model=TripRead, status_code=status.HTTP_201_CREATED)
async def create_trip(
    trip_data: TripCreate,
    user: Annotated[User, Depends(get_current_user)],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
):
    return await trip_service.create_trip(trip_data, user.id)


@router.get("/{trip_id}", response_model=TripRead)
async def get_trip(
    trip_id: int,
    trip_service: Annotated[TripService, Depends(get_trip_service)],
):
    try:
        return await trip_service.get_trip(trip_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.patch("/{trip_id}", response_model=TripRead)
async def update_trip(
    trip_id: int,
    trip_data: TripUpdate,
    user: Annotated[User, Depends(get_current_user)],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
):
    try:
        return await trip_service.update_trip(trip_id, trip_data, user.id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except AccessError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip(
    trip_id: int,
    user: Annotated[User, Depends(get_current_user)],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
):
    try:
        await trip_service.delete_trip(trip_id, user.id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except AccessError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
