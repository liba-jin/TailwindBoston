from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from agents.itinerary_agent.service import generate_itinerary
from agents.shared.schemas import (
    ItineraryA2ARequest,
    ItineraryRequest,
    ItineraryResponse,
)

load_dotenv()

AGENT_ID = os.getenv("ITINERARY_AGENT_ID", "tailwind-boston-itinerary-agent")
AGENT_NAME = os.getenv("ITINERARY_AGENT_NAME", "Tailwind Boston Itinerary Agent")
PUBLIC_URL = os.getenv("ITINERARY_AGENT_PUBLIC_URL", "http://localhost:7100").rstrip("/")
DESCRIPTION = os.getenv(
    "ITINERARY_AGENT_DESCRIPTION",
    "A destination itinerary-planning agent that turns chosen flights, time slots, and travel preferences into structured activity plans.",
)

app = FastAPI(title=AGENT_NAME, version="0.1.0")


def _coerce_itinerary_request(payload: ItineraryA2ARequest) -> ItineraryRequest:
    if payload.itinerary_request is not None:
        return payload.itinerary_request

    if payload.content.data:
        return ItineraryRequest.model_validate(payload.content.data)

    try:
        parsed = json.loads(payload.content.text)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="Provide itinerary_request, content.data, or JSON text matching the itinerary request schema.",
        ) from exc

    try:
        return ItineraryRequest.model_validate(parsed)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc


@app.get("/")
def root() -> dict[str, str]:
    return {"agent": AGENT_NAME, "status": "running"}


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "agent_id": AGENT_ID,
        "agent": "itinerary_agent",
        "public_url": PUBLIC_URL,
    }


@app.get("/agent_facts.json")
def agent_facts() -> dict[str, Any]:
    return {
        "agent_id": AGENT_ID,
        "name": AGENT_NAME,
        "description": DESCRIPTION,
        "endpoint": f"{PUBLIC_URL}/a2a",
        "health_url": f"{PUBLIC_URL}/health",
        "facts_url": f"{PUBLIC_URL}/agent_facts.json",
        "capabilities": [
            "destination-itinerary-planning",
            "time-slot-scheduling",
            "activity-recommendation",
        ],
        "agent_type": "skill",
        "input": {
            "role": "user",
            "content": {
                "type": "text",
                "text": "Build an itinerary for my selected flight.",
            },
            "conversation_id": "example-itinerary-conversation",
            "itinerary_request": {
                "selected_flight": {
                    "rank": 1,
                    "flight_id": "MIA202605081",
                    "airline": "JetBlue",
                    "flight_number": "TB110",
                    "origin": "BOS",
                    "destination": "MIA",
                    "departure_time": "2026-05-08T09:00:00",
                    "arrival_time": "2026-05-08T12:15:00",
                    "duration_minutes": 195,
                    "stops": 0,
                    "price_usd": 179.0,
                    "booking_url": "https://example.com/flights/mia/1",
                    "delay_probability": 0.14,
                    "predicted_delay_minutes": 6,
                    "punctuality_score": 86,
                    "overall_score": 95,
                    "explanation": "Example ranked flight",
                },
                "destination": "MIA",
                "selected_slots": ["2026-05-09|morning", "2026-05-09|evening"],
                "preference": "culture",
            },
        },
    }


@app.post("/plan", response_model=ItineraryResponse)
def plan_itinerary(payload: ItineraryRequest):
    return generate_itinerary(payload)


@app.post("/a2a")
def a2a(payload: ItineraryA2ARequest):
    itinerary_request = _coerce_itinerary_request(payload)
    result = generate_itinerary(itinerary_request)
    return JSONResponse(
        content={
            "role": "assistant",
            "content": {
                "type": "text",
                "text": result.message,
            },
            "conversation_id": payload.conversation_id,
            "itinerary_plan": result.model_dump(mode="json"),
        }
    )
