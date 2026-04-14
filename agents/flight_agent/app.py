from fastapi import FastAPI

from agents.flight_agent.service import recommend_flights
from agents.shared.schemas import FlightRecommendationRequest, FlightRecommendationResponse

app = FastAPI(title="Tailwind Boston Flight Recommendation Agent", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "flight_agent"}


@app.post("/recommend", response_model=FlightRecommendationResponse)
def recommend(payload: FlightRecommendationRequest):
    return recommend_flights(payload)
