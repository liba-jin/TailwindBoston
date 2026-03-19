
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "bos_flights"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"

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
            f"postgresql://{self.POSTGRES_USER}:{quote_plus(self.POSTGRES_PASSWORD)}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    class Config:
        env_file = ".env"

settings = Settings()