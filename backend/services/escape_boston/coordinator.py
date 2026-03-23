from models.escape_boston_schemas import EscapeBostonRequest, EscapeBostonResponse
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
