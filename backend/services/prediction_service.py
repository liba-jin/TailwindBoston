import joblib
import requests
import numpy as np
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.db_models import Flight, Weather, Prediction
from core.config import settings

MODEL_DIR = settings.MODEL_DIR

# Load all model artifacts once at startup
try:
    clf      = joblib.load(f"{MODEL_DIR}/classifier.pkl")
    reg      = joblib.load(f"{MODEL_DIR}/regressor.pkl")
    rates    = joblib.load(f"{MODEL_DIR}/rates.pkl")
    encoders = joblib.load(f"{MODEL_DIR}/encoders.pkl")
    print("[PredictionService] All model artifacts loaded.")
except Exception as e:
    clf = reg = rates = encoders = None
    print(f"[PredictionService] Load failed: {e}")


# ─────────────────────────────────────────────
# Live inbound delay lookup via Flystack
# ─────────────────────────────────────────────
def _get_inbound_delay(tail_number: str) -> float:
    """
    Given a tail number, find the inbound flight currently
    en route to BOS and return its delay in minutes.
    Returns 0.0 if not found or API call fails.
    """
    if not tail_number or not settings.FLYSTACK_API_KEY:
        return 0.0
    try:
        url     = f"https://api.flystack.dev/flights/tracking"
        headers = {"Authorization": f"Bearer {settings.FLYSTACK_API_KEY}"}
        params  = {"tail": tail_number, "arr_iata": settings.AIRPORT_IATA}
        resp    = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        data    = resp.json().get("data", [])
        if data:
            flight  = data[0]
            arr     = flight.get("arrival", {})
            sched   = arr.get("scheduled")
            est     = arr.get("estimated") or arr.get("actual")
            if sched and est:
                from datetime import datetime
                s = datetime.fromisoformat(str(sched).replace("Z", "+00:00"))
                e = datetime.fromisoformat(str(est).replace("Z", "+00:00"))
                delay = (e - s).total_seconds() / 60
                return max(delay, 0.0)
    except Exception as ex:
        print(f"[PredictionService] Inbound lookup failed for {tail_number}: {ex}")
    return 0.0


# ─────────────────────────────────────────────
# Build weather dict from ORM object
# ─────────────────────────────────────────────
def _weather_dict(w: Weather) -> dict:
    return {
        'temperature_f':         w.temperature_f,
        'dew_point_f':           w.dew_point_f,
        'relative_humidity':     w.relative_humidity,
        'precipitation_in':      w.precipitation_in,
        'visibility_miles':      w.visibility_miles,
        'wind_speed_mph':        w.wind_speed_mph,
        'wind_direction_deg':    w.wind_direction_deg,
        'wind_gust_mph':         w.wind_gust_mph,
        'station_pressure_mb':   w.station_pressure_mb,
        'sea_level_pressure_mb': w.sea_level_pressure_mb,
        'altimeter_setting':     w.altimeter_setting,
        'wet_bulb_temp_f':       w.wet_bulb_temp_f,
    }



# Main prediction runner

def run_predictions(db: Session):
    if any(x is None for x in [clf, reg, rates, encoders]):
        print("[PredictionService] Artifacts not loaded — skipping.")
        return

    from preprocess import prepare_inference_row

    since = datetime.utcnow() - timedelta(hours=12)
    flights = db.query(Flight).filter(
        Flight.scheduled_time >= since
    ).all()

    weather = db.query(Weather).order_by(Weather.observed_at.desc()).first()
    if not weather:
        print("[PredictionService] No weather data — skipping.")
        return

    weather_dict = _weather_dict(weather)
    saved = 0

    for flight in flights:
        try:
            # Skip if already predicted
            exists = db.query(Prediction).filter(
                Prediction.flight_iata   == flight.flight_iata,
                Prediction.scheduled_time == flight.scheduled_time,
            ).first()
            if exists:
                continue

            # Get live inbound delay for this tail number
            inbound_delay = _get_inbound_delay(flight.tail_number)

            flight_dict = {
                'carrier_code':     flight.carrier_code,
                'destination_iata': flight.destination_iata,
                'scheduled_time':   flight.scheduled_time,
            }

            # Build feature row
            X = prepare_inference_row(
                flight=flight_dict,
                weather=weather_dict,
                inbound_delay_minutes=inbound_delay,
                rates=rates,
                encoders=encoders,
            )

            is_delayed    = bool(clf.predict(X)[0])
            proba         = clf.predict_proba(X)[0]
            confidence    = float(np.max(proba))
            delay_minutes = float(reg.predict(X)[0]) if is_delayed else None

            db.add(Prediction(
                flight_iata    = flight.flight_iata,
                flight_id      = flight.id,
                scheduled_time = flight.scheduled_time,
                is_delayed     = is_delayed,
                delay_minutes  = delay_minutes,
                confidence     = confidence,
            ))
            saved += 1

        except Exception as e:
            print(f"[PredictionService] Error on {flight.flight_iata}: {e}")
            continue

    db.commit()
    print(f"[PredictionService] {saved} predictions saved at {datetime.utcnow()}")