from datetime import timedelta

from models.escape_boston_schemas import (
    EscapeBostonRequest,
    FlightOption,
    FlightSearchResponse,
    build_datetime,
)


TRY_LUCK_DESTINATIONS = ["MIA", "LAS", "ORD", "SFO", "AUS"]

DESTINATION_PROFILES = {
    "MIA": {"duration": 195, "price": 179, "airlines": ["JetBlue", "Delta"], "stops": [0, 0]},
    "LAS": {"duration": 365, "price": 249, "airlines": ["JetBlue", "American Airlines"], "stops": [0, 1]},
    "ORD": {"duration": 165, "price": 159, "airlines": ["United", "American Airlines"], "stops": [0, 0]},
    "SFO": {"duration": 390, "price": 289, "airlines": ["United", "JetBlue"], "stops": [0, 1]},
    "AUS": {"duration": 260, "price": 219, "airlines": ["Delta", "Southwest"], "stops": [0, 1]},
}


def _destinations_for_request(request: EscapeBostonRequest) -> list[str]:
    if request.mode == "try_luck":
        shift = request.departure_date.day % len(TRY_LUCK_DESTINATIONS)
        return TRY_LUCK_DESTINATIONS[shift:] + TRY_LUCK_DESTINATIONS[:shift]
    return [request.destination or "MIA"]


def _build_options_for_destination(
    request: EscapeBostonRequest,
    destination: str,
    offset: int,
) -> list[FlightOption]:
    profile = DESTINATION_PROFILES.get(destination, DESTINATION_PROFILES["MIA"])
    flights: list[FlightOption] = []
    base_day = request.departure_date + timedelta(days=offset * 2 if request.mode == "try_luck" else 0)
    base_hour = 6 + ((base_day.day + offset) % 5)

    for variant in range(2):
        departure_day = base_day + timedelta(days=variant if request.mode == "try_luck" else 0)
        dep = build_datetime(departure_day, base_hour + variant * 3, 15 if variant else 0)
        duration = profile["duration"] + variant * 18
        arr = dep + timedelta(minutes=duration)
        price = profile["price"] + variant * 42
        stops = profile["stops"][variant]
        airline = profile["airlines"][variant]

        flights.append(
            FlightOption(
                flight_id=f"{destination}{departure_day.strftime('%Y%m%d')}{variant + 1}",
                airline=airline,
                flight_number=f"TB{offset + 1}{variant + 1}0",
                origin=request.origin,
                destination=destination,
                departure_time=dep,
                arrival_time=arr,
                duration_minutes=duration,
                stops=stops,
                price_usd=price,
                booking_url=f"https://example.com/flights/{destination.lower()}/{variant + 1}",
            )
        )

    return flights


def search_flights(request: EscapeBostonRequest) -> FlightSearchResponse:
    flights: list[FlightOption] = []
    for offset, destination in enumerate(_destinations_for_request(request)):
        flights.extend(_build_options_for_destination(request, destination, offset))

    if request.budget is not None:
        flights = [flight for flight in flights if flight.price_usd <= request.budget]

    return FlightSearchResponse(flights=flights)
