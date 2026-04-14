from fastapi import FastAPI

from agents.shared.schemas import CoordinatorChatRequest, CoordinatorChatResponse, RankedFlight, TripDraft
from backend.models.escape_boston_schemas import CoordinatorDraft, EscapeBostonRequest
from backend.services.escape_boston.coordinator import run_escape_boston
from backend.services.escape_boston.gemini_coordinator import merge_trip_draft, parse_trip_intent

app = FastAPI(title="Tailwind Boston Coordinator Agent", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "coordinator"}


@app.post("/chat", response_model=CoordinatorChatResponse)
def chat(payload: CoordinatorChatRequest):
    try:
        current_draft = CoordinatorDraft.model_validate(payload.trip_draft.model_dump())
        llm_result = parse_trip_intent(payload.message, current_draft)
        merged = merge_trip_draft(current_draft, llm_result)
        trip_draft = TripDraft.model_validate(merged.model_dump(mode="json"))

        if llm_result.get("needs_followup", True):
            return CoordinatorChatResponse(
                type="followup",
                message=llm_result.get("followup_question") or "Could you clarify that a bit more?",
                trip_draft=trip_draft,
            )

        if trip_draft.mode != "try_luck" and not trip_draft.destination:
            return CoordinatorChatResponse(
                type="followup",
                message="Which destination airport code would you like to fly to from Boston?",
                trip_draft=trip_draft,
            )

        if not trip_draft.departure_date:
            return CoordinatorChatResponse(
                type="followup",
                message="What date would you like to leave Boston? Please use YYYY-MM-DD.",
                trip_draft=trip_draft,
            )

        request = EscapeBostonRequest(
            origin=trip_draft.origin,
            destination=trip_draft.destination,
            departure_date=trip_draft.departure_date,
            budget=trip_draft.budget,
            mode=trip_draft.mode,
            preference=trip_draft.preference,
        )
        results = run_escape_boston(request)
        return CoordinatorChatResponse(
            type="results",
            message=results.message,
            trip_draft=trip_draft,
            recommendations=[RankedFlight.model_validate(item.model_dump(mode="json")) for item in results.recommendations],
            handoff_agent="flight_agent",
        )
    except Exception as exc:
        return CoordinatorChatResponse(
            type="error",
            message=f"I could not complete that coordinator step yet: {exc}",
            trip_draft=payload.trip_draft,
        )
