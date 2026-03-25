import requests
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.db_models import Flight
from core.config import settings

OPENSKY_BASE = "https://opensky-network.org/api"


def _icao_to_iata(code: str | None) -> str | None:
    """Best-effort ICAO → IATA: strip leading K for US airports (KBOS → BOS)."""
    if not code:
        return None
    code = code.strip()
    if len(code) == 4 and code.startswith("K"):
        return code[1:]
    return code


def _fetch_opensky(direction: str, hours_back: int = 12) -> list[dict]:
    """
    Fetch recent BOS flights from OpenSky Network — no API key required.
    direction: 'departure' | 'arrival'
    Anonymous access has ~1 hr data delay, max 7-day window.
    """
    now   = datetime.utcnow()
    end   = int((now - timedelta(hours=1)).timestamp())
    begin = int((now - timedelta(hours=hours_back)).timestamp())

    airport  = settings.AIRPORT_ICAO          # KBOS
    endpoint = (
        f"{OPENSKY_BASE}/flights/departure" if direction == "departure"
        else f"{OPENSKY_BASE}/flights/arrival"
    )

    try:
        resp = requests.get(
            endpoint,
            params={"airport": airport, "begin": begin, "end": end},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json() or []
    except Exception as e:
        print(f"[FlightService] OpenSky {direction} failed: {e}")
        return []


def _parse_opensky_flight(raw: dict, direction: str) -> dict:
    callsign   = (raw.get("callsign") or "").strip()
    first_seen = raw.get("firstSeen")
    last_seen  = raw.get("lastSeen")

    # Departure time for departures, arrival time for arrivals
    ts = first_seen if direction == "departure" else last_seen
    scheduled_time = datetime.utcfromtimestamp(ts) if ts else None

    # Carrier = first 3 chars of ICAO callsign (e.g. AAL, UAL, DAL)
    carrier = callsign[:3] if len(callsign) >= 3 else None

    origin      = _icao_to_iata(raw.get("estDepartureAirport"))
    destination = _icao_to_iata(raw.get("estArrivalAirport"))

    return {
        "flight_iata":      callsign or None,
        "carrier_code":     carrier,
        "flight_number":    callsign[3:].lstrip("0") if len(callsign) > 3 else None,
        "origin_iata":      origin or "N/A",
        "destination_iata": destination or "N/A",
        "direction":        direction,
        "scheduled_time":   scheduled_time,
        "estimated_time":   scheduled_time,
        "status":           "landed" if last_seen else "en-route",
        "gate":             None,
        "terminal":         None,
    }


def fetch_and_store_flights(db: Session):
    """Fetch BOS departures + arrivals from OpenSky and store new records."""
    all_flights = []

    for direction in ["departure", "arrival"]:
        raw_list = _fetch_opensky(direction, hours_back=12)
        print(f"[FlightService] OpenSky returned {len(raw_list)} {direction}s")
        parsed = [_parse_opensky_flight(r, direction) for r in raw_list]
        all_flights.extend(parsed)

    stored = 0
    for f in all_flights:
        if not f.get("flight_iata") or not f.get("scheduled_time"):
            continue
        exists = db.query(Flight).filter(
            Flight.flight_iata   == f["flight_iata"],
            Flight.scheduled_time == f["scheduled_time"],
        ).first()
        if exists:
            continue
        db.add(Flight(**f))
        stored += 1

    db.commit()
    print(f"[FlightService] Stored {stored} new flights at {datetime.utcnow()}")


def get_upcoming_flights(db: Session, direction: str = "all") -> list[Flight]:
    """Return flights from the last 12 hours onwards."""
    since = datetime.utcnow() - timedelta(hours=12)
    q = db.query(Flight).filter(Flight.scheduled_time >= since)
    if direction != "all":
        q = q.filter(Flight.direction == direction)
    return q.order_by(Flight.scheduled_time.desc()).all()
