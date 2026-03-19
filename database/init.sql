-- BOS Flight Delay Predictor — Database Init

CREATE TABLE IF NOT EXISTS flights (
    id                SERIAL PRIMARY KEY,
    flight_iata       VARCHAR(10),
    carrier_code      VARCHAR(5),
    flight_number     VARCHAR(10),
    tail_number       VARCHAR(15),
    origin_iata       VARCHAR(5),
    destination_iata  VARCHAR(5),
    direction         VARCHAR(15),
    scheduled_time    TIMESTAMP,
    estimated_time    TIMESTAMP,
    actual_time       TIMESTAMP,
    status            VARCHAR(30),
    gate              VARCHAR(10),
    terminal          VARCHAR(10),
    fetched_at        TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS weather (
    id                      SERIAL PRIMARY KEY,
    station                 VARCHAR(10) DEFAULT 'BOS',
    observed_at             TIMESTAMP,
    temperature_f           FLOAT,
    dew_point_f             FLOAT,
    relative_humidity       FLOAT,
    precipitation_in        FLOAT,
    visibility_miles        FLOAT,
    wind_speed_mph          FLOAT,
    wind_direction_deg      FLOAT,
    wind_gust_mph           FLOAT,
    station_pressure_mb     FLOAT,
    sea_level_pressure_mb   FLOAT,
    altimeter_setting       FLOAT,
    wet_bulb_temp_f         FLOAT,
    sky_conditions          TEXT,
    present_weather_type    TEXT,
    bad_weather_flag        BOOLEAN DEFAULT FALSE,
    fetched_at              TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS predictions (
    id              SERIAL PRIMARY KEY,
    flight_iata     VARCHAR(10),
    flight_id       INTEGER REFERENCES flights(id),
    scheduled_time  TIMESTAMP,
    is_delayed      BOOLEAN,
    delay_minutes   FLOAT,
    confidence      FLOAT,
    predicted_at    TIMESTAMP DEFAULT NOW()
);

-- Indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_flights_scheduled  ON flights(scheduled_time);
CREATE INDEX IF NOT EXISTS idx_flights_iata        ON flights(flight_iata);
CREATE INDEX IF NOT EXISTS idx_weather_observed    ON weather(observed_at);
CREATE INDEX IF NOT EXISTS idx_predictions_flight  ON predictions(flight_iata);