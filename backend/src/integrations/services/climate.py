import aiohttp
from src.schemas.climate import ClimateResponseSchema
from src.settings import settings

class WeatherService:

    @staticmethod
    async def get_weather(lat: float, lon: float) -> dict:
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_mean,precipitation_sum",
            "timezone": "GMT",
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(settings.WEATHER_API_URL, params=params) as resp:
                return await resp.json()

    @staticmethod
    async def get_weather_summary(lat: float, lon: float) -> ClimateResponseSchema:
        data = await WeatherService.get_weather(lat, lon)

        temps = data["daily"]["temperature_2m_mean"]
        precips = data["daily"]["precipitation_sum"]

        summary = ClimateResponseSchema(
            min_temperature=min(temps),
            max_temperature=max(temps),
            max_precipitation=max(precips),
        )

        return summary
