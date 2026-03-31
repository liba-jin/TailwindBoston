from __future__ import annotations

import os
from typing import Any, Optional

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()

BACKEND_URL = os.getenv("TAILWIND_BACKEND_URL", "https://tailwindboston.onrender.com").rstrip("/")
AGENT_ID = os.getenv("AGENT_ID", "tailwind-boston-agent")
AGENT_NAME = os.getenv("AGENT_NAME", "Tailwind Boston")
PUBLIC_URL = os.getenv("NEST_PUBLIC_URL", "http://localhost:7000").rstrip("/")
DESCRIPTION = os.getenv(
    "AGENT_DESCRIPTION",
    "A Boston flight-planning agent that ranks one-way itineraries using price, convenience, and punctuality.",
)

app = FastAPI(title="Tailwind Boston NEST Bridge", version="0.1.0")
conversation_state: dict[str, dict[str, Any]] = {}


class MessageContent(BaseModel):
    type: str = "text"
    text: str


class A2ARequest(BaseModel):
    role: str = "user"
    content: MessageContent
    conversation_id: str


class A2AResponse(BaseModel):
    role: str = "assistant"
    content: MessageContent
    conversation_id: str
    trip_draft: Optional[dict[str, Any]] = None
    recommendations: Optional[list[dict[str, Any]]] = None


def _backend_chat(message: str, trip_draft: dict[str, Any]) -> dict[str, Any]:
    response = requests.post(
        f"{BACKEND_URL}/api/escape-boston/chat",
        json={"message": message, "trip_draft": trip_draft},
        timeout=45,
    )
    response.raise_for_status()
    return response.json()


@app.get("/")
def root() -> dict[str, str]:
    return {"agent": AGENT_NAME, "status": "running"}


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "agent_id": AGENT_ID,
        "backend_url": BACKEND_URL,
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
            "flight-planning",
            "itinerary-ranking",
            "punctuality-aware-recommendation",
        ],
        "agent_type": "skill",
        "input": {
            "role": "user",
            "content": {"type": "text", "text": "MIA on 2026-05-08 under 350"},
            "conversation_id": "example-conversation",
        },
    }


@app.post("/a2a", response_model=A2AResponse)
def a2a(request: A2ARequest) -> A2AResponse:
    if request.content.type != "text":
        raise HTTPException(status_code=400, detail="Only text content is supported.")

    trip_draft = conversation_state.get(request.conversation_id, {
        "origin": "BOS",
        "destination": None,
        "departure_date": None,
        "budget": None,
        "mode": "search",
        "preference": "balanced",
    })

    try:
        result = _backend_chat(request.content.text, trip_draft)
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Backend request failed: {exc}") from exc

    updated_draft = result.get("trip_draft") or trip_draft
    conversation_state[request.conversation_id] = updated_draft

    return A2AResponse(
        role="assistant",
        content=MessageContent(type="text", text=result.get("message", "No response from backend.")),
        conversation_id=request.conversation_id,
        trip_draft=updated_draft,
        recommendations=result.get("recommendations"),
    )
