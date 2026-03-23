from models.escape_boston_schemas import FlightOption, PunctualityInput, PunctualityScore


def _label_from_score(score: int) -> str:
    if score >= 85:
        return "Low Risk"
    if score >= 65:
        return "Moderate Risk"
    return "High Risk"


def score_flight_punctuality(flight: FlightOption) -> PunctualityScore:
    payload = PunctualityInput(**flight.model_dump())

    hour_penalty = max(payload.departure_time.hour - 12, 0) * 0.015
    stop_penalty = payload.stops * 0.12
    route_penalty = 0.05 if payload.destination in {"ORD", "SFO"} else 0.02

    delay_probability = min(0.12 + hour_penalty + stop_penalty + route_penalty, 0.88)
    predicted_delay_minutes = int(round(delay_probability * 45))
    punctuality_score = max(0, min(100, int(round(100 - delay_probability * 100))))

    reason_parts = []
    reason_parts.append("nonstop itinerary" if payload.stops == 0 else "connection increases risk")
    reason_parts.append(
        "earlier departure helps reliability"
        if payload.departure_time.hour < 12
        else "later departure increases delay risk"
    )

    return PunctualityScore(
        flight_id=payload.flight_id,
        delay_probability=round(delay_probability, 2),
        predicted_delay_minutes=predicted_delay_minutes,
        punctuality_score=punctuality_score,
        reliability_label=_label_from_score(punctuality_score),
        reason=", ".join(reason_parts).capitalize() + ".",
    )
