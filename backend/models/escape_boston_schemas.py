from datetime import date, datetime, timedelta
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class EscapeBostonRequest(BaseModel):
    origin: str = "BOS"
    destination: Optional[str] = None
    departure_date: date
    budget: Optional[float] = None
    mode: Literal["search", "try_luck"] = "search"
    preference: Literal["balanced", "cheapest", "fastest", "most_reliable"] = "balanced"

    @field_validator("origin")
    @classmethod
    def normalize_origin(cls, value: str) -> str:
        return (value or "BOS").upper()

    @field_validator("destination")
    @classmethod
    def normalize_destination(cls, value: Optional[str]) -> Optional[str]:
        return value.upper() if value else value


class CoordinatorDraft(BaseModel):
    origin: str = "BOS"
    destination: Optional[str] = None
    departure_date: Optional[date] = None
    budget: Optional[float] = None
    mode: Optional[Literal["search", "try_luck"]] = None
    preference: Optional[Literal["balanced", "cheapest", "fastest", "most_reliable"]] = None

    @field_validator("origin")
    @classmethod
    def normalize_draft_origin(cls, value: str) -> str:
        return (value or "BOS").upper()

    @field_validator("destination")
    @classmethod
    def normalize_draft_destination(cls, value: Optional[str]) -> Optional[str]:
        return value.upper() if value else value


class CoordinatorChatRequest(BaseModel):
    message: str
    trip_draft: CoordinatorDraft = Field(default_factory=CoordinatorDraft)


class CoordinatorChatResponse(BaseModel):
    type: Literal["followup", "results", "error"]
    message: str
    trip_draft: CoordinatorDraft
    recommendations: Optional[list["RankedFlight"]] = None


class FlightOption(BaseModel):
    flight_id: str
    airline: str
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    duration_minutes: int
    stops: int = 0
    price_usd: float
    booking_url: Optional[str] = None


class FlightSearchResponse(BaseModel):
    flights: list[FlightOption]


class PunctualityInput(BaseModel):
    flight_id: str
    airline: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    duration_minutes: int
    stops: int
    price_usd: float


class PunctualityScore(BaseModel):
    flight_id: str
    delay_probability: float = Field(ge=0.0, le=1.0)
    predicted_delay_minutes: int = Field(ge=0)
    punctuality_score: int = Field(ge=0, le=100)
    reliability_label: str
    reason: str


class RankedFlight(BaseModel):
    rank: int
    flight_id: str
    airline: str
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    duration_minutes: int
    stops: int
    price_usd: float
    booking_url: Optional[str] = None
    delay_probability: float = Field(ge=0.0, le=1.0)
    predicted_delay_minutes: int = Field(ge=0)
    punctuality_score: int = Field(ge=0, le=100)
    overall_score: int = Field(ge=0, le=100)
    explanation: str


class EscapeBostonResponse(BaseModel):
    query_summary: EscapeBostonRequest
    recommendations: list[RankedFlight]
    message: str


CoordinatorChatResponse.model_rebuild()


def build_datetime(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime.combine(day, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
