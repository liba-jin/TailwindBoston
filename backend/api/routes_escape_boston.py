from fastapi import APIRouter

from models.escape_boston_schemas import (
    CoordinatorChatRequest,
    CoordinatorChatResponse,
    EscapeBostonRequest,
    EscapeBostonResponse,
)
from services.escape_boston.coordinator import run_escape_boston, run_escape_boston_chat

router_escape_boston = APIRouter(prefix="/api/escape-boston", tags=["Escape Boston"])


@router_escape_boston.post("/plan", response_model=EscapeBostonResponse)
def plan_escape_boston(request: EscapeBostonRequest):
    return run_escape_boston(request)


@router_escape_boston.post("/chat", response_model=CoordinatorChatResponse)
def chat_escape_boston(request: CoordinatorChatRequest):
    return run_escape_boston_chat(request.message, request.trip_draft)
