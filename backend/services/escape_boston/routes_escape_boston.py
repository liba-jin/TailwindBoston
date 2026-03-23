from fastapi import APIRouter

from models.escape_boston_schemas import EscapeBostonRequest, EscapeBostonResponse
from services.escape_boston.coordinator import run_escape_boston

router_escape_boston = APIRouter(prefix="/api/escape-boston", tags=["Escape Boston"])


@router_escape_boston.post("/plan", response_model=EscapeBostonResponse)
def plan_escape_boston(request: EscapeBostonRequest):
    return run_escape_boston(request)
