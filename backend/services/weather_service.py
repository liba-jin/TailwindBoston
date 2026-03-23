import requests
import pandas as pd
from io import StringIO
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.db_models import Weather
from core.config import settings

IEM_URL = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"

def fetch_weather_from_iem(hours_back: int = 2) -> pd.DataFrame:
    """Fetch recent hourly weather for KBOS from IEM ASOS."""
    now = datetime.utcnow()
    start = now - timedelta(hours=hours_back)

    params = {
        "station": settings.AIRPORT_IATA,       # BOS
        "data": "all",
        "year1": start.year,  "month1": start.month,  "day1": start.day,
        "year2": now.year,    "month2": now.month,    "day2": now.day,
        "tz": "Etc/UTC",
        "format": "onlycomma",
        "latlon": "no",
        "missing": "M",
        "trace": "T",
        "direct": "no",
        "report_type": "1",
    }

    try:
        resp = requests.get(IEM_URL, params=params, timeout=30)
        resp.raise_for_status()
        df = pd.read_csv(StringIO(resp.text))
        df = df[df['station'] == settings.AIRPORT_IATA]
        return df
    except Exception as e:
        print(f"[WeatherService] IEM fetch failed: {e}")
        return pd.DataFrame()

def parse_and_store_weather(db: Session):
    """Fetch latest weather, clean it, and store in DB."""
    df = fetch_weather_from_iem(hours_back=2)
    if df.empty:
        print("[WeatherService] No data returned.")
        return

    # Coerce numeric cols
    num_cols = ['tmpf', 'dwpf', 'relh', 'p01i', 'vsby',
                'sknt', 'drct', 'gust', 'mslp', 'alti']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    for _, row in df.iterrows():
        try:
            obs_time = pd.to_datetime(row.get('valid'), errors='coerce')
            if pd.isna(obs_time):
                continue

            # Avoid duplicates
            exists = db.query(Weather).filter(
                Weather.observed_at == obs_time
            ).first()
            if exists:
                continue

            vis   = row.get('vsby', None)
            wind  = row.get('sknt', None)
            precip = row.get('p01i', None)

            bad_weather = bool(
                (vis   is not None and vis   < 3)   or
                (wind  is not None and wind  > 25)  or
                (precip is not None and precip > 0.1)
            )

            record = Weather(
                station               = settings.AIRPORT_IATA,
                observed_at           = obs_time,
                temperature_f         = row.get('tmpf'),
                dew_point_f           = row.get('dwpf'),
                relative_humidity     = row.get('relh'),
                precipitation_in      = precip,
                visibility_miles      = vis,
                wind_speed_mph        = wind,
                wind_direction_deg    = row.get('drct'),
                wind_gust_mph         = row.get('gust'),
                sea_level_pressure_mb = row.get('mslp'),
                altimeter_setting     = row.get('alti'),
                sky_conditions        = str(row.get('skyc1', '')),
                bad_weather_flag      = bad_weather,
            )
            db.add(record)
        except Exception as e:
            print(f"[WeatherService] Row error: {e}")
            continue

    db.commit()
    print(f"[WeatherService] Weather updated at {datetime.utcnow()}")

def get_current_weather(db: Session) -> Weather | None:
    """Return the most recent weather observation."""
    return db.query(Weather).order_by(Weather.observed_at.desc()).first()