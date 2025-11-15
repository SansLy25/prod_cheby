from pydantic import BaseModel


class ClimateResponseSchema(BaseModel):
    min_temperature: float
    max_temperature: float
    max_precipitation: float
