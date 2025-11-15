from collections.abc import Sequence
from datetime import datetime
from typing import Annotated

from fastapi import Depends

from src.core.error import AccessError, NotFoundError
from src.enums.permissions import PermissionEnum
from src.models import User, TaskTemplate
from src.models.trips import Trip
from src.repositories.tasks import TaskRepository, get_task_repository
from src.repositories.trips import TripRepository, get_trip_repository, TaskTemplateRepository, get_task_template_repository
from src.schemas.tasks import TaskTemplateCondition
from src.schemas.trips import TripCreate, TripUpdate
from src.integrations.services.geo import GeoService
from src.integrations.services.notifications import NotificationService
from src.integrations.services.climate import WeatherService
from src.utils.template_matcher import TemplateMatcher


class TripService:
    def __init__(
            self,
            trip_repository: TripRepository,
            task_repository: TaskRepository,
            template_repository: TaskTemplateRepository,
            notification_service: NotificationService,
            weather_service: WeatherService,
            geo_service: GeoService,

    ) -> None:
        self.trip_repository = trip_repository
        self.task_repository = task_repository
        self.template_repository = template_repository
        self.notification_service = notification_service
        self.weather_service = weather_service
        self.geo_service = geo_service
        self.matcher = TemplateMatcher(geo_service, weather_service)

    async def match_template(self, template: TaskTemplate, trip_data: dict) -> bool:
        return await self.matcher.match(template, trip_data)

    async def create_trip(self, trip_data: TripCreate, owner: User) -> Trip:
        """
        Создание нового путешествия
        """
        trip_data_dict = trip_data.model_dump()
        trip = await self.trip_repository.create_by_owner_id(trip_data_dict, owner.id)
        tasks = []

        if trip_data_dict.get("auto_generate"):
            for template in await self.template_repository.all():
                if await self.match_template(template, trip_data_dict):
                    task = await self.task_repository.create_by_template(template, trip_data_dict)
                    tasks.append(task)


        return await self.trip_repository.update_tasks(trip, tasks)

    async def get_trip(self, trip_id: int) -> Trip:
        """
        Получаем путешествие, тут прокинута зависимость для Permission.READ
        """
        trip = await self.trip_repository.get(trip_id)
        if not trip:
            raise NotFoundError

        return trip

    async def get_trips(self, user: User, only_owned: bool) -> Sequence[Trip]:
        """
        Получение своих путешествий, можно получить как membered так и owned путешествия
        """
        if only_owned:
            return await self.trip_repository.get_by_owner(user)

        return await self.trip_repository.get_by_member(user)

    async def check_user_permissions_on_trip(self, user: User, trip: Trip, permission: PermissionEnum) -> None:
        """
        Проверка прав пользователя на действие, для зависимостей
        """
        match permission:
            case PermissionEnum.UPDATE:
                if user not in trip.members:
                    raise AccessError
            case PermissionEnum.READ:
                if user not in trip.members:
                    raise AccessError
            case PermissionEnum.DELETE:
                if trip.owner_id != user.id:
                    raise AccessError

    async def update_trip(self, trip: Trip, trip_data: TripUpdate) -> Trip:
        """
        Обновляем путешествие, тут прокинута зависимость для Permission.UPDATE
        """
        return await self.trip_repository.update_with_members(trip, trip_data)

    async def delete_trip(self, trip: Trip) -> None:
        """
        Удаление путешествия, тут прокинута зависимость для Permission.DELETE
        """
        await self.trip_repository.delete(trip)


async def get_trip_service(
    trip_repository: Annotated[TripRepository, Depends(get_trip_repository)],
    task_template_repository: Annotated[TaskTemplateRepository, Depends(get_task_template_repository)],
    task_repository: Annotated[TaskRepository, Depends(get_task_repository)]
) -> TripService:
    return TripService(trip_repository, task_repository, task_template_repository, NotificationService(), WeatherService(), GeoService())
