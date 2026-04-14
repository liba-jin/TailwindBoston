from fastapi import FastAPI

from agents.itinerary_agent.service import generate_itinerary
from agents.shared.schemas import ItineraryRequest, ItineraryResponse

app = FastAPI(title="Tailwind Boston Itinerary Agent", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "itinerary_agent"}


@app.post("/plan", response_model=ItineraryResponse)
def plan_itinerary(payload: ItineraryRequest):
    return generate_itinerary(payload)
