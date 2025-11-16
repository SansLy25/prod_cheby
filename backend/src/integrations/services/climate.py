from datetime import datetime

import aiohttp

from src.schemas.climate import ClimateResponseSchema
from src.settings import settings


class WeatherService:
    @staticmethod
    def _to_date_str(dt: datetime) -> str:
        return dt.strftime("%Y-%m-%d")

    @staticmethod
    async def get_weather(lat: float, lon: float, start_date: datetime, end_date: datetime) -> dict:
        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": WeatherService._to_date_str(start_date),
            "end_date": WeatherService._to_date_str(end_date),
            "daily": "temperature_2m_mean,precipitation_sum",
            "format": "json",
        }

        async with aiohttp.ClientSession() as session, session.get(settings.WEATHER_API_URL, params=params) as resp:
            return await resp.json()

    @staticmethod
    async def get_weather_summary(
        lat: float, lon: float, start_date: datetime, end_date: datetime
    ) -> ClimateResponseSchema:
        data = await WeatherService.get_weather(lat, lon, start_date, end_date)

        temps = data["daily"]["temperature_2m_mean"]
        precips = data["daily"]["precipitation_sum"]

        return ClimateResponseSchema(
            min_temperature=min(temps),
            max_temperature=max(temps),
            max_precipitation=max(precips),
        )
