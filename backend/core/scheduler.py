from apscheduler.schedulers.background import BackgroundScheduler
from core.database import SessionLocal
from core.config import settings

scheduler = BackgroundScheduler()

def _weather_job():
    db = SessionLocal()
    try:
        from services.weather_service import parse_and_store_weather
        parse_and_store_weather(db)
    finally:
        db.close()

def _flight_job():
    db = SessionLocal()
    try:
        from services.flight_service import fetch_and_store_flights
        fetch_and_store_flights(db)
    finally:
        db.close()

def _prediction_job():
    db = SessionLocal()
    try:
        from services.prediction_service import run_predictions
        run_predictions(db)
    finally:
        db.close()

def start_scheduler():
    interval = settings.WEATHER_FETCH_INTERVAL   # minutes

    # Weather — every hour
    scheduler.add_job(_weather_job,    'interval', minutes=interval,     id='weather')
    # Flights — every hour, offset 5 min after weather
    scheduler.add_job(_flight_job,     'interval', minutes=interval,     id='flights',     start_date='2000-01-01 00:05:00')
    # Predictions — every hour, offset 10 min (after both above)
    scheduler.add_job(_prediction_job, 'interval', minutes=interval,     id='predictions', start_date='2000-01-01 00:10:00')

    scheduler.start()
    print("[Scheduler] Started — weather, flights, predictions running.")

    # Run immediately on startup
    _weather_job()
    _flight_job()
    _prediction_job()