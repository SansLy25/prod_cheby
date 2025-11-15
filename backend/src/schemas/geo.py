from pydantic import BaseModel


class GeoResponseSchema(BaseModel):
    lat: float
    lon: float
