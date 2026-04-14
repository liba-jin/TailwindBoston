from fastapi import APIRouter

from models.escape_boston_schemas import (
    CoordinatorChatRequest,
    CoordinatorChatResponse,
    EscapeBostonRequest,
    EscapeBostonResponse,
    GuidancePlanRequest,
    GuidancePlanResponse,
)
from services.escape_boston.coordinator import run_escape_boston, run_escape_boston_chat
from services.escape_boston.guidance_agent import run_guidance_plan

router_escape_boston = APIRouter(prefix="/api/escape-boston", tags=["Escape Boston"])


@router_escape_boston.post("/plan", response_model=EscapeBostonResponse)
def plan_escape_boston(request: EscapeBostonRequest):
    return run_escape_boston(request)


@router_escape_boston.post("/chat", response_model=CoordinatorChatResponse)
def chat_escape_boston(request: CoordinatorChatRequest):
    return run_escape_boston_chat(request.message, request.trip_draft)


@router_escape_boston.post("/guidance-plan", response_model=GuidancePlanResponse)
def guidance_plan_escape_boston(request: GuidancePlanRequest):
    return run_guidance_plan(request)
