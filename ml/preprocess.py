import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder

# ─────────────────────────────────────────────
# US Federal Holidays (2016–2025)
# ─────────────────────────────────────────────
US_HOLIDAYS = pd.to_datetime([
    # New Year's Day
    "2016-01-01","2017-01-01","2018-01-01","2019-01-01","2020-01-01",
    "2021-01-01","2022-01-01","2023-01-01","2024-01-01","2025-01-01",
    # Memorial Day (last Monday of May)
    "2016-05-30","2017-05-29","2018-05-28","2019-05-27","2020-05-25",
    "2021-05-31","2022-05-30","2023-05-29","2024-05-27","2025-05-26",
    # Independence Day
    "2016-07-04","2017-07-04","2018-07-04","2019-07-04","2020-07-04",
    "2021-07-04","2022-07-04","2023-07-04","2024-07-04","2025-07-04",
    # Labor Day (first Monday of September)
    "2016-09-05","2017-09-04","2018-09-03","2019-09-02","2020-09-07",
    "2021-09-06","2022-09-05","2023-09-04","2024-09-02","2025-09-01",
    # Thanksgiving (fourth Thursday of November)
    "2016-11-24","2017-11-23","2018-11-22","2019-11-28","2020-11-26",
    "2021-11-25","2022-11-24","2023-11-23","2024-11-28","2025-11-27",
    # Christmas
    "2016-12-25","2017-12-25","2018-12-25","2019-12-25","2020-12-25",
    "2021-12-25","2022-12-25","2023-12-25","2024-12-25","2025-12-25",
])

# Day before/after holidays also see high delays
HOLIDAY_WINDOW = set()
for h in US_HOLIDAYS:
    for delta in [-1, 0, 1]:
        HOLIDAY_WINDOW.add((h + pd.Timedelta(days=delta)).date())

# ─────────────────────────────────────────────
# Feature column lists
# ─────────────────────────────────────────────
CATEGORICAL_COLS = ['Carrier Code', 'Destination Airport', 'TimeOfDay', 'Season']

WEATHER_COLS = [
    'HourlyDryBulbTemperature', 'HourlyDewPointTemperature',
    'HourlyRelativeHumidity',   'HourlyPrecipitation',
    'HourlyVisibility',         'HourlyWindSpeed',
    'HourlyWindDirection',      'HourlyWindGustSpeed',
    'HourlyStationPressure',    'HourlySeaLevelPressure',
    'HourlyAltimeterSetting',   'HourlyWetBulbTemperature',
]

# Historical rate features (computed from past data — no leakage)
HISTORICAL_RATE_COLS = [
    'CarrierDelayRate',
    'RouteDelayRate',
    'TimeSlotDelayRate',
    'DayTypeDelayRate',
    'MonthDelayRate',
]

# Live inbound tracking features (from Flystack at prediction time)
INBOUND_COLS = [
    'InboundDelayMinutes',
    'InboundDelayed',
]

FEATURE_COLS = (
    CATEGORICAL_COLS +
    [
        'Month', 'DayOfWeek', 'DayOfMonth',
        'IsWeekend', 'IsHoliday', 'DepHour',
        'BadWeather',
    ] +
    WEATHER_COLS +
    HISTORICAL_RATE_COLS +
    INBOUND_COLS
)

DELAY_COL = 'Departure delay (Minutes)'
THRESHOLD = 15


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def _time_of_day(h):
    if 5 <= h < 12:    return 'Morning'
    elif 12 <= h < 17: return 'Afternoon'
    elif 17 <= h < 21: return 'Evening'
    else:              return 'Night'

def _season(m):
    if m in [12, 1, 2]:  return 'Winter'
    elif m in [3, 4, 5]: return 'Spring'
    elif m in [6, 7, 8]: return 'Summer'
    else:                return 'Fall'

def _day_type(row):
    if row['IsHoliday']:  return 'Holiday'
    if row['IsWeekend']:  return 'Weekend'
    return 'Weekday'


# ─────────────────────────────────────────────
# 1. Load & basic clean
# ─────────────────────────────────────────────
def load_and_clean(path: str) -> pd.DataFrame:
    print(f"[Preprocess] Loading {path}")
    df = pd.read_csv(path, low_memory=False)
    print(f"[Preprocess] Raw shape: {df.shape}")

    # Parse dates
    df['Datetime']   = pd.to_datetime(df['Date (MM/DD/YYYY)'], format='%d-%m-%y', errors='coerce')
    df['Month']      = df['Datetime'].dt.month
    df['DayOfWeek']  = df['Datetime'].dt.dayofweek
    df['DayOfMonth'] = df['Datetime'].dt.day
    df['IsWeekend']  = df['DayOfWeek'].isin([5, 6]).astype(int)
    df['IsHoliday']  = df['Datetime'].dt.date.apply(
                            lambda d: int(d in HOLIDAY_WINDOW))

    # Departure hour
    df['SchedDep'] = pd.to_datetime(
        df['Scheduled departure time'], format='%d-%m-%y %H:%M', errors='coerce'
    )
    df['DepHour']   = df['SchedDep'].dt.hour
    df['TimeOfDay'] = df['DepHour'].apply(_time_of_day)
    df['Season']    = df['Month'].apply(_season)

    # Coerce weather to numeric
    for col in WEATHER_COLS:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Bad weather flag
    df['BadWeather'] = (
        (df['HourlyVisibility']    < 3)   |
        (df['HourlyWindSpeed']     > 25)  |
        (df['HourlyPrecipitation'] > 0.1)
    ).astype(int)

    # Coerce delay columns to numeric
    delay_breakdown = [
        DELAY_COL,
        'Delay Carrier (Minutes)',
        'Delay Weather (Minutes)',
        'Delay National Aviation System (Minutes)',
        'Delay Security (Minutes)',
        'Delay Late Aircraft Arrival (Minutes)',
    ]
    for col in delay_breakdown:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df.dropna(subset=[DELAY_COL])
    print(f"[Preprocess] Clean shape: {df.shape}")
    return df


# ─────────────────────────────────────────────
# 2. Build target
# ─────────────────────────────────────────────
def build_targets(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['IsDelayed'] = (df[DELAY_COL] >= THRESHOLD).astype(int)
    print(f"[Preprocess] Delay rate: {df['IsDelayed'].mean()*100:.1f}%")
    return df


# ─────────────────────────────────────────────
# 3. Historical rate features (no leakage)
#    Computed from TRAINING data only,
#    then mapped onto the full dataset.
# ─────────────────────────────────────────────
def add_historical_rates(df: pd.DataFrame, rates: dict = None) -> tuple[pd.DataFrame, dict]:
    """
    If rates=None  → compute from df (training mode).
    If rates given → apply pre-computed rates (inference mode).
    Returns (df_with_rates, rates_dict).
    """
    df = df.copy()

    if rates is None:
        rates = {}

        # Carrier delay rate
        rates['carrier'] = df.groupby('Carrier Code')['IsDelayed'].mean().to_dict()

        # Route delay rate (Carrier + Destination)
        rates['route'] = (
            df.groupby(['Carrier Code', 'Destination Airport'])['IsDelayed']
            .mean().to_dict()
        )

        # Time slot delay rate
        rates['timeslot'] = df.groupby('TimeOfDay')['IsDelayed'].mean().to_dict()

        # Day type delay rate
        df['DayType'] = df.apply(_day_type, axis=1)
        rates['daytype'] = df.groupby('DayType')['IsDelayed'].mean().to_dict()

        # Month delay rate
        rates['month'] = df.groupby('Month')['IsDelayed'].mean().to_dict()

        print("[Preprocess] Historical rates computed.")

    # Apply rates (use global mean as fallback for unseen categories)
    global_mean = df['IsDelayed'].mean()

    df['CarrierDelayRate'] = df['Carrier Code'].map(rates['carrier']).fillna(global_mean)

    df['RouteDelayRate'] = df.apply(
        lambda r: rates['route'].get(
            (r['Carrier Code'], r['Destination Airport']), global_mean
        ), axis=1
    )

    df['TimeSlotDelayRate'] = df['TimeOfDay'].map(rates['timeslot']).fillna(global_mean)

    if 'DayType' not in df.columns:
        df['DayType'] = df.apply(_day_type, axis=1)
    df['DayTypeDelayRate'] = df['DayType'].map(rates['daytype']).fillna(global_mean)

    df['MonthDelayRate'] = df['Month'].map(rates['month']).fillna(global_mean)

    return df, rates


# ─────────────────────────────────────────────
# 4. Inbound flight features
#    At training time → use historical
#    'Delay Late Aircraft Arrival (Minutes)'
#    At inference time → use live Flystack data
# ─────────────────────────────────────────────
def add_inbound_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    At training time, use the historical
    'Delay Late Aircraft Arrival' column as a proxy
    for inbound delay. At prediction time this is
    replaced by a live Flystack API call.
    """
    df = df.copy()
    inbound_col = 'Delay Late Aircraft Arrival (Minutes)'

    if inbound_col in df.columns:
        df['InboundDelayMinutes'] = df[inbound_col].fillna(0).clip(lower=0)
        df['InboundDelayed']      = (df['InboundDelayMinutes'] >= THRESHOLD).astype(int)
    else:
        df['InboundDelayMinutes'] = 0
        df['InboundDelayed']      = 0

    return df


# ─────────────────────────────────────────────
# 5. Label encode categoricals
# ─────────────────────────────────────────────
def encode_features(df: pd.DataFrame, encoders: dict = None):
    """
    If encoders=None  → fit new encoders (training mode).
    If encoders given → apply existing encoders (inference mode).
    Returns (df_encoded, encoders_dict).
    """
    df   = df.copy()
    fit  = encoders is None
    if fit:
        encoders = {}

    for col in CATEGORICAL_COLS:
        le = encoders.get(col, LabelEncoder())
        if fit:
            df[col] = le.fit_transform(df[col].astype(str))
            encoders[col] = le
        else:
            # Handle unseen labels gracefully
            known = set(le.classes_)
            df[col] = df[col].astype(str).apply(
                lambda x: x if x in known else le.classes_[0]
            )
            df[col] = le.transform(df[col])

    return df, encoders


# ─────────────────────────────────────────────
# 6. Full pipeline convenience functions
# ─────────────────────────────────────────────
def full_pipeline_train(path: str):
    """Run full preprocessing pipeline for training. Returns X, y_clf, y_reg and artifacts."""
    df = load_and_clean(path)
    df = build_targets(df)
    df = add_inbound_features(df)
    df, rates    = add_historical_rates(df)
    df, encoders = encode_features(df)

    clean    = df[FEATURE_COLS + ['IsDelayed', DELAY_COL]].dropna()
    X        = clean[FEATURE_COLS]
    y_clf    = clean['IsDelayed']

    delayed  = clean[clean['IsDelayed'] == 1]
    X_reg    = delayed[FEATURE_COLS]
    y_reg    = delayed[DELAY_COL]

    artifacts = {'rates': rates, 'encoders': encoders}
    return X, y_clf, X_reg, y_reg, artifacts


def prepare_inference_row(flight: dict, weather: dict,
                           inbound_delay_minutes: float,
                           rates: dict, encoders: dict) -> pd.DataFrame:
    """
    Build a single feature row for live prediction.
    - flight: dict with carrier, destination, scheduled_time etc.
    - weather: dict with current KBOS weather observation
    - inbound_delay_minutes: live inbound delay from Flystack (0 if on-time)
    - rates: pre-computed historical rates from training
    - encoders: fitted LabelEncoders from training
    """
    from datetime import datetime
    dt = flight.get('scheduled_time')
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt)

    h = dt.hour  if dt else 0
    m = dt.month if dt else 1

    tod     = _time_of_day(h)
    season  = _season(m)
    dow     = dt.weekday() if dt else 0
    is_we   = int(dow in [5, 6])
    is_hol  = int(dt.date() in HOLIDAY_WINDOW if dt else False)
    day_type = 'Holiday' if is_hol else ('Weekend' if is_we else 'Weekday')

    carrier = str(flight.get('carrier_code', 'UNK'))
    dest    = str(flight.get('destination_iata', 'UNK'))
    global_mean = 0.25  # fallback

    row = {
        # Categorical
        'Carrier Code':        carrier,
        'Destination Airport': dest,
        'TimeOfDay':           tod,
        'Season':              season,
        # Temporal
        'Month':               m,
        'DayOfWeek':           dow,
        'DayOfMonth':          dt.day if dt else 1,
        'IsWeekend':           is_we,
        'IsHoliday':           is_hol,
        'DepHour':             h,
        # Weather
        'BadWeather':          int((weather.get('visibility_miles', 10) < 3) or
                                   (weather.get('wind_speed_mph', 0)    > 25) or
                                   (weather.get('precipitation_in', 0)  > 0.1)),

        'HourlyDryBulbTemperature':  weather.get('temperature_f', 0),
        'HourlyDewPointTemperature': weather.get('dew_point_f', 0),
        'HourlyRelativeHumidity':    weather.get('relative_humidity', 0),
        'HourlyPrecipitation':       weather.get('precipitation_in', 0),
        'HourlyVisibility':          weather.get('visibility_miles', 10),
        'HourlyWindSpeed':           weather.get('wind_speed_mph', 0),
        'HourlyWindDirection':       weather.get('wind_direction_deg', 0),
        'HourlyWindGustSpeed':       weather.get('wind_gust_mph', 0),
        'HourlyStationPressure':     weather.get('station_pressure_mb', 1013),
        'HourlySeaLevelPressure':    weather.get('sea_level_pressure_mb', 1013),
        'HourlyAltimeterSetting':    weather.get('altimeter_setting', 29.92),
        'HourlyWetBulbTemperature':  weather.get('wet_bulb_temp_f', 0),
        # Historical rates
        'CarrierDelayRate':   rates.get('carrier', {}).get(carrier, global_mean),
        'RouteDelayRate':     rates.get('route', {}).get((carrier, dest), global_mean),
        'TimeSlotDelayRate':  rates.get('timeslot', {}).get(tod, global_mean),
        'DayTypeDelayRate':   rates.get('daytype', {}).get(day_type, global_mean),
        'MonthDelayRate':     rates.get('month', {}).get(m, global_mean),
        # Inbound tracking
        'InboundDelayMinutes': max(inbound_delay_minutes, 0),
        'InboundDelayed':      int(inbound_delay_minutes >= THRESHOLD),
    }

    df = pd.DataFrame([row])
    df, _ = encode_features(df, encoders=encoders)
    return df[FEATURE_COLS]