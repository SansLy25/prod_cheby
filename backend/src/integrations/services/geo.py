import asyncio

import aiohttp
from aiohttp import ClientError

from src.schemas.geo import GeoResponseSchema
from src.settings import settings


class GeoService:
    @staticmethod
    async def get_coordinates(
        query: str | None = None, city: str | None = None, country: str | None = None
    ) -> GeoResponseSchema:
        base_url = settings.GEO_BASE_URL

        # Выбираем способ запроса
        if query:
            params = {"q": query, "api_key": settings.GEO_API_KEY}
        else:
            params = {
                "city": city or "",
                "country": country or "",
                "api_key": settings.GEO_API_KEY,
            }

        # Максимум 2 попытки
        for _ in range(2):
            try:
                async with aiohttp.ClientSession() as session, session.get(base_url, params=params) as resp:
                    data = await resp.json()

                    if isinstance(data, list) and data:
                        item = data[0]
                        lat = float(item.get("lat", 0.0))
                        lon = float(item.get("lon", 0.0))
                        return GeoResponseSchema(lat=lat, lon=lon)

            except (TimeoutError, ClientError):
                await asyncio.sleep(1)

        return GeoResponseSchema(lat=0.0, lon=0.0)
