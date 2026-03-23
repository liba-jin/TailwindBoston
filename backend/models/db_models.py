from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.sql import func
from core.database import Base

class Flight(Base):
    __tablename__ = "flights"

    id                  = Column(Integer, primary_key=True, index=True)
    flight_iata         = Column(String, index=True)
    carrier_code        = Column(String)
    flight_number       = Column(String)
    tail_number         = Column(String, nullable=True)
    origin_iata         = Column(String)           # BOS for departures
    destination_iata    = Column(String)           # BOS for arrivals
    direction           = Column(String)           # 'departure' or 'arrival'
    scheduled_time      = Column(DateTime)
    estimated_time      = Column(DateTime, nullable=True)
    actual_time         = Column(DateTime, nullable=True)
    status              = Column(String, nullable=True)
    gate                = Column(String, nullable=True)
    terminal            = Column(String, nullable=True)
    fetched_at          = Column(DateTime, server_default=func.now())

class Weather(Base):
    __tablename__ = "weather"

    id                          = Column(Integer, primary_key=True, index=True)
    station                     = Column(String, default="BOS")
    observed_at                 = Column(DateTime, index=True)
    temperature_f               = Column(Float, nullable=True)
    dew_point_f                 = Column(Float, nullable=True)
    relative_humidity           = Column(Float, nullable=True)
    precipitation_in            = Column(Float, nullable=True)
    visibility_miles            = Column(Float, nullable=True)
    wind_speed_mph              = Column(Float, nullable=True)
    wind_direction_deg          = Column(Float, nullable=True)
    wind_gust_mph               = Column(Float, nullable=True)
    station_pressure_mb         = Column(Float, nullable=True)
    sea_level_pressure_mb       = Column(Float, nullable=True)
    altimeter_setting           = Column(Float, nullable=True)
    wet_bulb_temp_f             = Column(Float, nullable=True)
    sky_conditions              = Column(String, nullable=True)
    present_weather_type        = Column(String, nullable=True)
    bad_weather_flag            = Column(Boolean, default=False)
    fetched_at                  = Column(DateTime, server_default=func.now())

class Prediction(Base):
    __tablename__ = "predictions"

    id                  = Column(Integer, primary_key=True, index=True)
    flight_iata         = Column(String, index=True)
    flight_id           = Column(Integer, nullable=True)
    scheduled_time      = Column(DateTime)
    is_delayed          = Column(Boolean)
    delay_minutes       = Column(Float, nullable=True)
    confidence          = Column(Float, nullable=True)
    predicted_at        = Column(DateTime, server_default=func.now())