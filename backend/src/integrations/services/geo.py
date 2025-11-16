import aiohttp
from aiohttp import ClientError

from src.settings import settings


class GeoService:
    @staticmethod
    async def get_coordinates(city: str, country: str) -> tuple[float, float] | None:
        base_url = "https://geocode-maps.yandex.ru/v1/"
        params = {"apikey": settings.GEO_API_KEY, "geocode": f"{city}, {country}", "format": "json"}

        try:
            async with aiohttp.ClientSession() as session, session.get(base_url, params=params) as resp:
                data = await resp.json()

                feature_member = data.get("response", {}).get("GeoObjectCollection", {}).get("featureMember", [])
                if not feature_member:
                    return None

                pos = feature_member[0]["GeoObject"]["Point"]["pos"]
                lon_str, lat_str = pos.split()
                return float(lat_str), float(lon_str)

        except (TimeoutError, ClientError, KeyError, ValueError):
            msg = "Ошибка при запросе координат"
            raise RuntimeError(msg) from None
