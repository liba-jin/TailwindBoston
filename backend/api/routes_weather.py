from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from models.schemas import WeatherSchema
from models.db_models import Weather
from services.weather_service import get_current_weather, parse_and_store_weather

router_weather = APIRouter(prefix="/api/weather", tags=["Weather"])

@router_weather.get("/current", response_model=WeatherSchema)
def current_weather(db: Session = Depends(get_db)):
    w = get_current_weather(db)
    if not w:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="No weather data available")
    return w

@router_weather.get("/history", response_model=list[WeatherSchema])
def weather_history(limit: int = 24, db: Session = Depends(get_db)):
    return db.query(Weather).order_by(Weather.observed_at.desc()).limit(limit).all()

@router_weather.get("/refresh")
def refresh_weather(db: Session = Depends(get_db)):
    parse_and_store_weather(db)
    return {"status": "weather refreshed"}