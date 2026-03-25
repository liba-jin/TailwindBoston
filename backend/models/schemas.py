from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional
import math

class FlightSchema(BaseModel):
    id: int
    flight_iata: Optional[str]
    carrier_code: Optional[str]
    flight_number: Optional[str]
    origin_iata: Optional[str]
    destination_iata: Optional[str]
    direction: Optional[str]
    scheduled_time: Optional[datetime]
    estimated_time: Optional[datetime]
    status: Optional[str]
    gate: Optional[str]
    terminal: Optional[str]

    class Config:
        from_attributes = True

class WeatherSchema(BaseModel):
    id: int
    station: str
    observed_at: datetime
    temperature_f: Optional[float]
    dew_point_f: Optional[float]
    relative_humidity: Optional[float]
    precipitation_in: Optional[float]
    visibility_miles: Optional[float]
    wind_speed_mph: Optional[float]
    wind_direction_deg: Optional[float]
    wind_gust_mph: Optional[float]
    sea_level_pressure_mb: Optional[float]
    bad_weather_flag: Optional[bool]
    sky_conditions: Optional[str]

    @field_validator(
        'temperature_f', 'dew_point_f', 'relative_humidity', 'precipitation_in',
        'visibility_miles', 'wind_speed_mph', 'wind_direction_deg', 'wind_gust_mph',
        'sea_level_pressure_mb', mode='before'
    )
    @classmethod
    def sanitize_float(cls, v):
        if v is None:
            return None
        try:
            return None if math.isnan(v) or math.isinf(v) else v
        except (TypeError, ValueError):
            return None

    class Config:
        from_attributes = True

class PredictionSchema(BaseModel):
    id: int
    flight_iata: Optional[str]
    scheduled_time: Optional[datetime]
    is_delayed: bool
    delay_minutes: Optional[float]
    confidence: Optional[float]
    predicted_at: datetime

    class Config:
        from_attributes = True

class PredictionResponse(BaseModel):
    flight_iata: str
    scheduled_time: datetime
    is_delayed: bool
    delay_minutes: Optional[float]
    status_label: str           # "ON-TIME" or "DELAYED"