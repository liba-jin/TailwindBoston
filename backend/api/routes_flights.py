

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from core.database import get_db
from models.schemas import FlightSchema
from services.flight_service import get_upcoming_flights

router_flights = APIRouter(prefix="/api/flights", tags=["Flights"])

@router_flights.get("/", response_model=list[FlightSchema])
def get_flights(
    direction: str = Query("all", description="all | departure | arrival"),
    db: Session = Depends(get_db)
):
    return get_upcoming_flights(db, direction=direction)

@router_flights.get("/refresh")
def refresh_flights(db: Session = Depends(get_db)):
    from services.flight_service import fetch_and_store_flights
    fetch_and_store_flights(db)
    return {"status": "flights refreshed"}