from datetime import datetime, time, timedelta

from agents.shared.schemas import FlightOption, FlightRecommendationRequest, FlightRecommendationResponse, RankedFlight


TRY_LUCK_DESTINATIONS = ["MIA", "LAS", "ORD", "SFO", "AUS"]

DESTINATION_PROFILES = {
    "MIA": {"duration": 195, "price": 179, "airlines": ["JetBlue", "Delta"], "stops": [0, 0]},
    "LAS": {"duration": 365, "price": 249, "airlines": ["JetBlue", "American Airlines"], "stops": [0, 1]},
    "ORD": {"duration": 165, "price": 159, "airlines": ["United", "American Airlines"], "stops": [0, 0]},
    "SFO": {"duration": 390, "price": 289, "airlines": ["United", "JetBlue"], "stops": [0, 1]},
    "AUS": {"duration": 260, "price": 219, "airlines": ["Delta", "Southwest"], "stops": [0, 1]},
}


def _build_datetime(day, hour: int, minute: int = 0) -> datetime:
    return datetime.combine(day, time(hour=hour, minute=minute))


def _destinations_for_request(payload: FlightRecommendationRequest) -> list[str]:
    if payload.trip_draft.mode == "try_luck":
        if not payload.trip_draft.departure_date:
            return TRY_LUCK_DESTINATIONS
        shift = payload.trip_draft.departure_date.day % len(TRY_LUCK_DESTINATIONS)
        return TRY_LUCK_DESTINATIONS[shift:] + TRY_LUCK_DESTINATIONS[:shift]
    return [payload.trip_draft.destination or "MIA"]


def _build_options_for_destination(
    payload: FlightRecommendationRequest,
    destination: str,
    offset: int,
) -> list[FlightOption]:
    if not payload.trip_draft.departure_date:
        return []

    profile = DESTINATION_PROFILES.get(destination, DESTINATION_PROFILES["MIA"])
    flights: list[FlightOption] = []
    base_day = payload.trip_draft.departure_date + timedelta(days=offset * 2 if payload.trip_draft.mode == "try_luck" else 0)
    base_hour = 6 + ((base_day.day + offset) % 5)

    for variant in range(2):
        departure_day = base_day + timedelta(days=variant if payload.trip_draft.mode == "try_luck" else 0)
        departure = _build_datetime(departure_day, base_hour + variant * 3, 15 if variant else 0)
        duration = profile["duration"] + variant * 18
        arrival = departure + timedelta(minutes=duration)
        price = profile["price"] + variant * 42
        stops = profile["stops"][variant]
        airline = profile["airlines"][variant]

        flights.append(
            FlightOption(
                flight_id=f"{destination}{departure_day.strftime('%Y%m%d')}{variant + 1}",
                airline=airline,
                flight_number=f"TB{offset + 1}{variant + 1}0",
                origin=payload.trip_draft.origin,
                destination=destination,
                departure_time=departure,
                arrival_time=arrival,
                duration_minutes=duration,
                stops=stops,
                price_usd=price,
                booking_url=f"https://example.com/flights/{destination.lower()}/{variant + 1}",
            )
        )

    return flights


def _search_flights(payload: FlightRecommendationRequest) -> list[FlightOption]:
    flights: list[FlightOption] = []
    for offset, destination in enumerate(_destinations_for_request(payload)):
        flights.extend(_build_options_for_destination(payload, destination, offset))

    if payload.trip_draft.budget is not None:
        flights = [flight for flight in flights if flight.price_usd <= payload.trip_draft.budget]

    return flights


def _score_flight(flight: FlightOption) -> dict:
    hour_penalty = max(flight.departure_time.hour - 12, 0) * 0.015
    stop_penalty = flight.stops * 0.12
    route_penalty = 0.05 if flight.destination in {"ORD", "SFO"} else 0.02

    delay_probability = min(0.12 + hour_penalty + stop_penalty + route_penalty, 0.88)
    predicted_delay_minutes = int(round(delay_probability * 45))
    punctuality_score = max(0, min(100, int(round(100 - delay_probability * 100))))

    return {
        "delay_probability": round(delay_probability, 2),
        "predicted_delay_minutes": predicted_delay_minutes,
        "punctuality_score": punctuality_score,
        "reliability_label": "Low Risk" if punctuality_score >= 85 else "Moderate Risk" if punctuality_score >= 65 else "High Risk",
    }


def _normalize_lower_better(value: float, minimum: float, maximum: float) -> int:
    if maximum == minimum:
        return 100
    ratio = (value - minimum) / (maximum - minimum)
    return max(0, min(100, int(round(100 - ratio * 100))))


def _rank_flights(flights: list[FlightOption], preference: str) -> list[RankedFlight]:
    if not flights:
        return []

    prices = [flight.price_usd for flight in flights]
    durations = [flight.duration_minutes for flight in flights]

    weight_sets = {
        "balanced": {"price": 0.30, "duration": 0.20, "stops": 0.15, "punctuality": 0.35},
        "cheapest": {"price": 0.45, "duration": 0.15, "stops": 0.10, "punctuality": 0.30},
        "fastest": {"price": 0.20, "duration": 0.40, "stops": 0.10, "punctuality": 0.30},
        "most_reliable": {"price": 0.15, "duration": 0.15, "stops": 0.10, "punctuality": 0.60},
    }
    weights = weight_sets.get(preference, weight_sets["balanced"])

    ranked: list[RankedFlight] = []
    for flight in flights:
        punctuality = _score_flight(flight)
        price_score = _normalize_lower_better(flight.price_usd, min(prices), max(prices))
        duration_score = _normalize_lower_better(flight.duration_minutes, min(durations), max(durations))
        stops_score = 100 if flight.stops == 0 else max(40, 100 - flight.stops * 35)
        overall_score = int(
            round(
                price_score * weights["price"]
                + duration_score * weights["duration"]
                + stops_score * weights["stops"]
                + punctuality["punctuality_score"] * weights["punctuality"]
            )
        )

        ranked.append(
            RankedFlight(
                rank=0,
                overall_score=overall_score,
                explanation=(
                    f"Strong option because it costs ${flight.price_usd:.0f}, "
                    f"takes {flight.duration_minutes} minutes, and has a "
                    f"{punctuality['reliability_label'].lower()} punctuality profile."
                ),
                delay_probability=punctuality["delay_probability"],
                predicted_delay_minutes=punctuality["predicted_delay_minutes"],
                punctuality_score=punctuality["punctuality_score"],
                **flight.model_dump(),
            )
        )

    ranked.sort(key=lambda item: item.overall_score, reverse=True)
    for index, flight in enumerate(ranked, start=1):
        flight.rank = index
    return ranked[:5]


def recommend_flights(payload: FlightRecommendationRequest) -> FlightRecommendationResponse:
    flights = _search_flights(payload)
    ranked = _rank_flights(flights, payload.trip_draft.preference)
    message = (
        "Top flight options from Boston based on price, convenience, and punctuality."
        if ranked
        else "No flights matched the current request. Try a different budget or destination."
    )
    return FlightRecommendationResponse(message=message, recommendations=ranked)
