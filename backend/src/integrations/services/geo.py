import aiohttp
from src.settings import settings
from src.schemas.geo import GeoResponseSchema


class GeoService:

    @staticmethod
    async def get_coordinates(county: str = '', city: str = '') -> GeoResponseSchema | None:
        async with aiohttp.ClientSession() as session:
            params = {
                'county': county,
                'city': city,
                'API_KEY': settings.GEO_API_KEY,
            }
            base_url = settings.GEO_API_URL

            async with session.get(base_url, params=params) as resp:
                data = await resp.json()

                if not data:
                    return None

                lat = float(data[0]["lat"])
                lon = float(data[0]["lon"])
                return GeoResponseSchema(lat=lat, lon=lon)


