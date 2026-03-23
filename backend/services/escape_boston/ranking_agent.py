from models.escape_boston_schemas import FlightOption, PunctualityScore, RankedFlight


def _normalize_lower_better(value: float, minimum: float, maximum: float) -> int:
    if maximum == minimum:
        return 100
    ratio = (value - minimum) / (maximum - minimum)
    return max(0, min(100, int(round(100 - ratio * 100))))


def rank_flights(
    flights: list[FlightOption],
    punctuality_scores: list[PunctualityScore],
    preference: str = "balanced",
) -> list[RankedFlight]:
    if not flights:
        return []

    scores_by_id = {score.flight_id: score for score in punctuality_scores}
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
        punctuality = scores_by_id[flight.flight_id]
        price_score = _normalize_lower_better(flight.price_usd, min(prices), max(prices))
        duration_score = _normalize_lower_better(flight.duration_minutes, min(durations), max(durations))
        stops_score = 100 if flight.stops == 0 else max(40, 100 - flight.stops * 35)

        overall_score = int(
            round(
                price_score * weights["price"]
                + duration_score * weights["duration"]
                + stops_score * weights["stops"]
                + punctuality.punctuality_score * weights["punctuality"]
            )
        )

        ranked.append(
            RankedFlight(
                rank=0,
                overall_score=overall_score,
                explanation=(
                    f"Strong option because it costs ${flight.price_usd:.0f}, "
                    f"takes {flight.duration_minutes} minutes, and has a "
                    f"{punctuality.reliability_label.lower()} punctuality profile."
                ),
                delay_probability=punctuality.delay_probability,
                predicted_delay_minutes=punctuality.predicted_delay_minutes,
                punctuality_score=punctuality.punctuality_score,
                **flight.model_dump(),
            )
        )

    ranked.sort(key=lambda item: item.overall_score, reverse=True)
    for index, flight in enumerate(ranked, start=1):
        flight.rank = index
    return ranked[:5]
