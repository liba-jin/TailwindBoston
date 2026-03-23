from api.routes_escape_boston import router_escape_boston

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.database import create_tables
from core.scheduler import start_scheduler
from api.routes_flights import router_flights
from api.routes_weather import router_weather
from api.routes_predictions import router_predictions

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_tables()
    start_scheduler()
    yield
    # Shutdown (nothing needed)

app = FastAPI(
    title="BOS Flight Delay Predictor API",
    description="Real-time flight delay predictions for Boston Logan Airport",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router_escape_boston)
app.include_router(router_flights)
app.include_router(router_weather)
app.include_router(router_predictions)

@app.get("/")
def root():
    return {"message": "BOS Flight Delay Predictor API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "ok"}