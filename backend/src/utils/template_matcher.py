from datetime import UTC, datetime

from src.integrations.services.climate import WeatherService
from src.integrations.services.geo import GeoService
from src.models import TaskTemplate
from src.schemas.tasks import TaskTemplateCondition


class TemplateMatcher:
    def __init__(self, geo_service: GeoService, weather_service: WeatherService) -> None:
        self.geo_service = geo_service
        self.weather_service = weather_service

    async def match(self, template: TaskTemplate, trip_data: dict) -> bool:
        cond = template.conditions
        if not cond:
            return True

        cond = TaskTemplateCondition(**cond)

        return all(
            [
                self._check_basic(cond, trip_data),
                self._check_time(cond, trip_data),
                self._check_location(cond, trip_data),
                await self._check_climate(cond, trip_data),
            ]
        )

    def _check_basic(self, c: TaskTemplateCondition, t: dict) -> bool:
        kids = t.get("kids_age") or []
        trip_purposes = t.get("purpose_types") or []

        basic_checks = [
            (c.destination_type is None or t.get("destination_type") == c.destination_type),
            (not c.transport_types or t.get("transport_type") in c.transport_types),
            (not c.purpose_types or any(p in trip_purposes for p in c.purpose_types)),
            (c.with_pets is None or t.get("with_pets") == c.with_pets),
            (c.with_kids is None or bool(kids) == c.with_kids),
            (c.min_age_kids is None or (kids and min(kids) >= c.min_age_kids)),
            (c.max_age_kids is None or (kids and max(kids) <= c.max_age_kids)),
            (c.return_trip is None or t.get("return_trip") == c.return_trip),
        ]

        return all(basic_checks)

    def _check_time(self, c: TaskTemplateCondition, t: dict) -> bool:
        now = datetime.now(UTC)

        start = t["start_date"]
        end = t["end_date"]

        duration = end - start
        time_to_start = start - now

        time_checks = [
            (c.min_timedelta_to_start_trip is None or time_to_start >= c.min_timedelta_to_start_trip),
            (c.max_timedelta_to_start_trip is None or time_to_start <= c.max_timedelta_to_start_trip),
            (c.min_duration_trip is None or duration >= c.min_duration_trip),
            (c.max_duration_trip is None or duration <= c.max_duration_trip),
        ]

        return all(time_checks)

    def _check_location(self, c: TaskTemplateCondition, t: dict) -> bool:
        return all(
            [
                (c.country is None or c.country == t.get("country")),
                (c.city is None or c.city == t.get("city")),
            ]
        )

    async def _check_climate(self, c: TaskTemplateCondition, t: dict) -> bool:
        climate_needed = any(
            [
                c.min_temperature is not None,
                c.max_temperature is not None,
                c.min_precipitation is not None,
                c.max_precipitation is not None,
            ]
        )

        if not climate_needed:
            return True

        if not (t.get("city") or t.get("country")):
            return True

        coords = await self.geo_service.get_coordinates(
            country=t.get("country") or "",
            city=t.get("city") or "",
        )
        if not coords:
            return True

        climate = await self.weather_service.get_weather_summary(
            lat=coords[0],
            lon=coords[1],
            start_date=t.get("start_date"),
            end_date=t.get("end_date"),
        )

        climate_checks = [
            (c.min_temperature is None or climate.min_temperature >= c.min_temperature),
            (c.max_temperature is None or climate.max_temperature <= c.max_temperature),
            (c.min_precipitation is None or climate.max_precipitation >= c.min_precipitation),
            (c.max_precipitation is None or climate.max_precipitation <= c.max_precipitation),
        ]

        return all(climate_checks)
