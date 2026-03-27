from models.escape_boston_schemas import (
    CoordinatorChatResponse,
    CoordinatorDraft,
    EscapeBostonRequest,
    EscapeBostonResponse,
)
from services.escape_boston.gemini_coordinator import merge_trip_draft, parse_trip_intent
from services.escape_boston.flight_search_agent import search_flights
from services.escape_boston.punctuality_agent import score_flight_punctuality
from services.escape_boston.ranking_agent import rank_flights


def run_escape_boston(request: EscapeBostonRequest) -> EscapeBostonResponse:
    flight_response = search_flights(request)
    punctuality_scores = [score_flight_punctuality(flight) for flight in flight_response.flights]
    ranked_flights = rank_flights(
        flights=flight_response.flights,
        punctuality_scores=punctuality_scores,
        preference=request.preference,
    )

    message = (
        "Top flight options from Boston based on price, convenience, and punctuality."
        if ranked_flights
        else "No flights matched the current request. Try a different budget or destination."
    )
    return EscapeBostonResponse(
        query_summary=request,
        recommendations=ranked_flights,
        message=message,
    )


def run_escape_boston_chat(message: str, trip_draft: CoordinatorDraft) -> CoordinatorChatResponse:
    try:
        llm_result = parse_trip_intent(message, trip_draft)
        merged_draft = merge_trip_draft(trip_draft, llm_result)

        if llm_result.get("needs_followup", True):
            return CoordinatorChatResponse(
                type="followup",
                message=llm_result.get("followup_question") or "Could you clarify that a bit more?",
                trip_draft=merged_draft,
                recommendations=None,
            )

        if (merged_draft.mode or "search") != "try_luck" and not merged_draft.destination:
            return CoordinatorChatResponse(
                type="followup",
                message="Which destination airport code would you like to fly to from Boston?",
                trip_draft=merged_draft,
                recommendations=None,
            )

        if not merged_draft.departure_date:
            return CoordinatorChatResponse(
                type="followup",
                message="What date would you like to leave Boston? Please use YYYY-MM-DD.",
                trip_draft=merged_draft,
                recommendations=None,
            )

        request = EscapeBostonRequest(
            origin=merged_draft.origin,
            destination=merged_draft.destination,
            departure_date=merged_draft.departure_date,
            budget=merged_draft.budget,
            mode=merged_draft.mode or "search",
            preference=merged_draft.preference or "balanced",
        )
        results = run_escape_boston(request)
        return CoordinatorChatResponse(
            type="results",
            message=results.message,
            trip_draft=merged_draft,
            recommendations=results.recommendations,
        )
    except Exception as exc:
        return CoordinatorChatResponse(
            type="error",
            message=f"I could not complete that coordinator step yet: {exc}",
            trip_draft=trip_draft,
            recommendations=None,
        )
