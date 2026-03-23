==BOS Flight Delay Predictor==

============= Quick Start  ===============

Setp 1 -> Prerequisites (Install the below tools):
Python 3.11+
Node.js 20+
Docker + Docker Compose
PostgreSQL 15 (or use Docker)
Flystack API key → flystack.dev
AviationStack API key → aviationstack.com

Setp 2 -> Clone the repository:
git clone https://github.com/yourusername/bos-flight-delay-predictor.git
cd bos-flight-delay-predictor

Setp 3 -> cp .env.example .env
# Open .env and fill in your API keys and database credentials

Setp 4 -> Install Python dependencies
pip install -r requirements.txt

Setp 5 -> Train the ML models:
The repository includes the dataset (data/processed/flight_weather_data.csv) covering BOS flights and KBOS weather from 2016–2025. You need to train the models locally before running the app — this generates the .pkl files the backend needs.

[cd ml
# Step 1 — Train initial models
python train.py --data ../data/processed/flight_weather_data.csv
# Step 2 — Test, tune and save the best model
python test_model.py --data ../data/processed/flight_weather_data.csv]
cd ..

This will generate four files in ml/models/:

[File                        Purpose
classifier.pkl      Predicts delayed vs on-time
regressor.pkl       Predicts delay duration in minutes
rates.pkl           Historical delay rates per carrier, route, time slot, day type and month
encoders.pkl        Fitted label encoders for categorical columns]

"Want fresher data? You can download the latest BTS flight data from transtats.bts.gov and the latest KBOS weather from IEM ASOS. Replace the CSV, retrain, and your models will reflect the most current patterns."

Setp 5 -> Launch with Docker
docker-compose up --build

Service                         URL
Frontend                http://localhost:5173
API                     http://localhost:8000
API Docs (Swagger)      http://localhost:8000/docs
PostgreSQL              localhost:5432

====================================Description=============================

A full-stack machine learning application that predicts flight delay for flights departing from or arriving at Boston Logan International Airport. It combines real-time weather data with live flight schedules to give pasanger and operational teams an early warning of likely delays before thay happen.

#Preview
Dashboard showing live flights, current weather at KBOS, and ML-powered delay predictions with estimated delay duration.

#How It Works

===The Problem===
Flight delays cost the US aviation industry billions of dollars annually and affect millions of passengers every year. Most delay notifications reach passengers too late — after the delay has already started. This project aims to predict delays before departure by combining real-time conditions with historical patterns, giving passengers and operations teams an early warning before they even reach the airport.

===The Data Pipeline===
Every hour, the system automatically:

==> Pulls the latest weather observation at KBOS from the NOAA IEM ASOS feed
==> Fetches upcoming BOS departures and arrivals from Flystack (AviationStack as fallback)
==> For each upcoming flight, looks up the inbound aircraft's current position and delay via Flystack live tracking
==> Runs both ML models and stores predictions in PostgreSQL


===The Prediction Engine===
The system runs two machine learning models in sequence:
Step 1 — Will this flight be delayed?
A DecisionTreeClassifier takes in a combination of five signal categories and predicts whether the flight will be delayed by 15 minutes or more — the FAA's official delay threshold:

=> Current weather at KBOS — visibility, wind speed, precipitation, temperature and more
=> Schedule context — departure hour, day of week, month, season, and whether it falls on or near a holiday
=> Carrier & route — the specific airline and destination pairing
=> Historical delay rates — how often this carrier, route, time slot, day type, and month have delayed in the past 10 years
=> Live inbound tracking — whether the aircraft assigned to this flight is currently arriving late at BOS

Step 2 — If delayed, by how many minutes?
If Step 1 predicts a delay, a DecisionTreeRegressor estimates the expected delay duration in minutes. This model is trained exclusively on historically delayed flights so it specialises in understanding delay severity rather than splitting its capacity between on-time and delayed cases.

==== How Inbound Tracking Works =====
Every commercial flight reuses the same aircraft across multiple legs in a day. If a plane is flying BOS → LAX → BOS, and the LAX → BOS leg is running 45 minutes late, the next BOS departure using that aircraft will almost certainly be delayed too. The system uses the flight's tail number to look up the inbound aircraft's current status via Flystack in real time and feeds that delay directly into the model as a feature.

==== How Historical Rates Work ====
Rather than using the raw delay breakdown columns (Delay Carrier, Delay Weather, Delay Security etc.) directly as features — which would cause data leakage since those values only exist after a delay has happened — the system instead computes aggregate historical delay rates from 10 years of past data. For example:

==> American Airlines departs BOS on time 71% of the time → CarrierDelayRate = 0.29
==> Friday evening flights in December delay 43% of the time → combined signal from DayTypeDelayRate + TimeSlotDelayRate + MonthDelayRate

These rates are computed once during training and saved as rates.pkl. At prediction time they are looked up by carrier, route, time slot, day type, and month — giving the model a rich sense of historical context with no risk of leakage.

=== Why Decision Trees? ===
=> Interpretable — you can trace exactly why a prediction was made (e.g. "inbound delayed AND wind > 25 mph AND carrier delay rate > 0.35 → 84% chance of delay")
=> Handles mixed data well — works naturally with both numeric (wind speed, historical rates) and categorical (carrier code, season) features without needing feature scaling
=> Fast inference — predictions run in milliseconds, suitable for a live hourly API
Robust to outliers — unlike linear models, decision trees are not thrown off by extreme weather values or rare routes

=== Data Sources ===
                Data	                                  Source	                                   Coverage
Historical flight operations	    Bureau of Transportation Statistics (BTS)	            2016–2025, KBOS departures
Historical weather observations	    NOAA via Iowa Environmental Mesonet (IEM ASOS)	        2016–2025, hourly, station KBOS
Live flight schedules	            Flystack API (AviationStack fallback)	                Real-time BOS departures & arrivals
Live weather	                                IEM ASOS API	                            Real-time, hourly updates

The historical flight and weather datasets are merged on date and hour to create a single training dataset where every flight row has the weather conditions at its scheduled departure time.

==== Feature Engineering ====
The following features are derived and fed into both models:

Temporal features (from scheduled departure time)
=> Month, Day of week, Day of month, Weekend flag
=> Departure hour, Time of day bucket (Morning / Afternoon / Evening / Night)
=> Season (Winter / Spring / Summer / Fall)
=> IsHoliday flag — covers all US federal holidays plus the day before and after

Weather features (from NOAA ASOS hourly observations)
=> Temperature, Dew point, Relative humidity
=> Precipitation, Visibility, Wind speed, Wind direction, Wind gust
=> Station pressure, Sea level pressure, Altimeter setting, Wet bulb temperature
=> BadWeather flag — 1 if visibility < 3 miles OR wind > 25 mph OR precipitation > 0.1 in

==== Flight features ====

Carrier code (label encoded)
Destination airport (label encoded)

==== Historical pattern features ====
computed from 10 years of past data — no data leakage

These capture how often delays occur under specific conditions based on historical records. They are computed from training data only and saved as rates.pkl for use at inference time.

Feature                     What It Captures
CarrierDelayRate            Each airline's historical delay rate at BOS
RouteDelayRate              Delay rate per carrier + destination route (e.g. AA→LAX)
TimeSlotDelayRate           Delay rate by time of day — morning flights delay less than evening
DayTypeDelayRate            Weekday vs weekend vs holiday delay patterns
MonthDelayRate              Month-by-month historical delay rates (Jan–Dec)

Live inbound tracking features (from Flystack API at prediction time)
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "bos_flights"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"

    # APIs
    FLYSTACK_API_KEY: str = ""
    AVIATIONSTACK_API_KEY: str = ""

    # Airport (fixed)
    AIRPORT_IATA: str = "BOS"
    AIRPORT_ICAO: str = "KBOS"

    # Scheduler
    WEATHER_FETCH_INTERVAL: int = 60
    FLIGHT_FETCH_INTERVAL: int = 60

    # ML models
    MODEL_DIR: str = "../ml/models"
    CLASSIFIER_PATH: str = "../ml/models/classifier.pkl"
    REGRESSOR_PATH: str = "../ml/models/regressor.pkl"

    # App
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    class Config:
        env_file = ".env"

settings = Settings()
A flight can only depart once its aircraft has arrived. If the inbound plane is running late, the outbound departure will almost certainly be delayed too. These features capture that in real time.

Feature                     What It Captures
InboundDelayMinutes         How many minutes late the incoming aircraft currently is
InboundDelayed              Binary flag — 1 if inbound delay is ≥ 15 minutes

At training time, the historical column Delay Late Aircraft Arrival (Minutes) is used as a proxy for inbound delay. At prediction time, this is replaced by a live Flystack API call using the flight's tail number.

==== Model Training & Testing ====
python train.py --data ../data/processed/flight_weather_merged_data.csv

==Training==
Trains both the classifier and regressor on an 80/20 train/test split and saves four files:

File                Purpose
classifier.pkl      Trained DecisionTreeClassifier
regressor.pkl       Trained DecisionTreeRegressor
rates.pkl           Historical delay rates per carrier, route, time slot, day type, and monthen
coders.pkl          Fitted LabelEncoders for categorical columns

===Test Tuning ===
Runs three layers of validation:

Test                            What It Does
5-Fold Cross Validation     Splits data into 5 folds, trains and validates on each.Reports,Accuracy,Precision,Recall, F1 and ROC-AUC across all folds. Flags overfitting if train/val F1 gap exceeds 0.10.
GridSearchCV Tuning         Searches 90 hyperparameter combinations (max_depth, min_samples_split, min_samples_leaf, criterion) across 3 folds. Saves the best model automatically.
Threshold Analysis          Default scikit-learn threshold is 0.50. This sweeps thresholds from 0.20 to 0.80 and finds the value that maximises F1 — useful for tuning the precision/recall tradeoff based on operational preference.

All plots are saved to ml/plots/ and result tables to ml/results/.

==== Tech Stack ====
Layer                 Technology                                Purpose
Frontend           React 18 + Vite                          Dashboard UI
Backend            FastAPI (Python)                         REST API
Database           PostgreSQL 15                            Store flights, weather, predictions
ML Models          scikit-learn Decision Tree               Delay classification + regression
Weather API        IEM ASOS (NOAA)                          Live + historical weather
Flight API         Flystack (AviationStack fallback)        Live flight schedules
Scheduler          APScheduler                              Hourly automated data pipeline
Containers         Docker + Docker Compose                  Run everything together



===== Project Structure =====

bos-flight-delay-predictor/
│
├── 📄 .env.example                  # Environment variable template
├── 📄 .gitignore                    # Git ignore rules
├── 📄 docker-compose.yml            # Run all services together
├── 📄 README.md                     # Project documentation
│
├── 📁 backend/                      # FastAPI backend
│   ├── 📄 main.py                   # App entry point
│   ├── 📄 Dockerfile                # Backend container
│   │
│   ├── 📄 requirements.txt          # ← Backend dependencies
│   │   │                            #   fastapi, uvicorn, sqlalchemy,
│   │   │                            #   psycopg2, apscheduler, joblib,
│   │   │                            #   requests, pandas, scikit-learn
│   │
│   ├── 📁 api/                      # Route handlers
│   │   ├── 📄 __init__.py
│   │   ├── 📄 routes_flights.py     # GET /api/flights
│   │   ├── 📄 routes_weather.py     # GET /api/weather
│   │   └── 📄 routes_predictions.py # GET /api/predictions
│   │
│   ├── 📁 core/                     # App configuration
│   │   ├── 📄 __init__.py
│   │   ├── 📄 config.py             # Env vars & settings
│   │   ├── 📄 database.py           # PostgreSQL connection
│   │   └── 📄 scheduler.py          # APScheduler jobs
│   │
│   ├── 📁 models/                   # Data models
│   │   ├── 📄 __init__.py
│   │   ├── 📄 db_models.py          # SQLAlchemy ORM tables
│   │   └── 📄 schemas.py            # Pydantic schemas
│   │
│   └── 📁 services/                 # Business logic
│       ├── 📄 __init__.py
│       ├── 📄 weather_service.py    # IEM ASOS weather fetcher
│       ├── 📄 flight_service.py     # Flystack + AviationStack
│       └── 📄 prediction_service.py # Run ML inference
│
├── 📁 ml/                           # ML pipeline
│   │
│   ├── 📄 preprocess.py             # Feature engineering
│   ├── 📄 train.py                  # Train classifier + regressor
│   ├── 📄 evaluate.py               # Metrics + plots after training
│   ├── 📄 test_model.py             # ★ Cross-val, tuning, threshold
│   ├── 📄 predict.py                # Standalone inference script
│   │
│   ├── 📄 requirements.txt          # ← ML dependencies
│   │   │                            #   pandas, numpy, scikit-learn,
│   │   │                            #   joblib, matplotlib, seaborn
│   │
│   ├── 📁 models/                   # Saved model files
│   │   ├── 📄 classifier.pkl        # Best tuned classifier
│   │   └── 📄 regressor.pkl         # Delay duration regressor
│   │
│   ├── 📁 plots/                    # Auto-generated charts
│   │   ├── 📄 confusion_matrix.png
│   │   ├── 📄 actual_vs_predicted.png
│   │   ├── 📄 importance_clf.png
│   │   ├── 📄 importance_reg.png
│   │   ├── 📄 cv_f1_per_fold.png    # ★ K-Fold results
│   │   ├── 📄 default_vs_tuned.png  # ★ Tuning comparison
│   │   └── 📄 threshold_analysis.png # ★ Precision-Recall-ROC
│   │
│   ├── 📁 results/                  # Auto-generated CSVs
│   │   ├── 📄 cv_results.csv        # ★ Cross-val scores
│   │   ├── 📄 tuning_comparison.csv # ★ Default vs tuned
│   │   ├── 📄 best_params.csv       # ★ Best hyperparameters
│   │   └── 📄 threshold_sweep.csv   # ★ Threshold sweep table
│   │
│   └── 📁 notebooks/                # Jupyter notebooks
│       ├── 📄 EDA.ipynb             # Exploratory data analysis
│       └── 📄 model_training.ipynb  # Training walkthrough
│
├── 📁 frontend/                     # React + Vite frontend
│   ├── 📄 index.html
│   ├── 📄 package.json
│   ├── 📄 vite.config.js
│   ├── 📄 nginx.conf                # Production web server
│   ├── 📄 Dockerfile                # Frontend container
│   │
│   └── 📁 src/
│       ├── 📄 App.jsx               # Router + nav
│       ├── 📄 main.jsx              # React entry point
│       ├── 📄 index.css             # Global styles
│       │
│       ├── 📁 pages/
│       │   ├── 📄 Dashboard.jsx     # Main dashboard page
│       │   └── 📄 FlightDetail.jsx  # Per-flight detail page
│       │
│       ├── 📁 components/
│       │   ├── 📄 FlightTable.jsx   # Flights list + predictions
│       │   ├── 📄 WeatherCard.jsx   # Current weather display
│       │   ├── 📄 StatsBar.jsx      # Summary stats (total/delayed)
│       │   └── 📄 PredictionBadge.jsx # ON-TIME / DELAYED badge
│       │
│       └── 📁 services/
│           └── 📄 api.js            # Axios API calls
│
├── 📁 database/
│   ├── 📄 init.sql                  # Create tables + indexes
│   └── 📄 seed.sql                  # Optional sample data
│
└── 📁 data/
    ├── 📁 raw/                      # Original downloaded CSVs
    └── 📁 processed/                # Cleaned + merged CSVs


===========  API Endpoints =================
Method          Endpoint                                Description
GET         /api/flights                            All upcoming BOS flights
GET         /api/flights?direction=departure        Departures only
GET         /api/flights?direction=arrival          Arrivals only
GET         /api/flights/refresh                    Manually trigger flight fetch
GET         /api/weather/current                    Latest KBOS weather observation
GET         /api/weather/history                    Last 24 hourly observations
GET         /api/predictions                        All current flight predictions
GET         /api/predictions/stats                  Delay rate summary stats
POST        /api/predictions/run                    Manually trigger predictions

"Only BOS flights are fetched to keep the model simple and conserve free API quota"

============== Environment Variables =======================

Variable                        Description
POSTGRES_HOST               PostgreSQL host
POSTGRES_DB                 Database name
POSTGRES_USER               Database user
POSTGRES_PASSWORD           Database password
FLYSTACK_API_KEY            Flystack API key
AVIATIONSTACK_API_KEY       AviationStack fallback key
CLASSIFIER_PATH             Path to classifier.pkl
REGRESSOR_PATH              Path to regressor.pkl

See .env.example for the full list.

======= License ================
MIT License — free to use, modify, and distribute.

============== Acknowledgements ==============
NOAA / Iowa Environmental Mesonet for free ASOS weather data: https://mesonet.agron.iastate.edu/
Bureau of Transportation Statistics for historical flight data: https://www.transtats.bts.gov/
Flystack (https://flystack.dev/) and AviationStack(https://aviationstack.com/) for live flight APIs
Built as part of an Applied AI course project at Northeastern University.


