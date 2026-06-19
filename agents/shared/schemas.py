from datetime import date, datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator


Preference = Literal["balanced", "cheapest", "fastest", "most_reliable"]
GuidancePreference = Literal["culture", "nature", "food", "relaxation", "nightlife"]


class TripDraft(BaseModel):
    origin: str = "BOS"
    destination: Optional[str] = None
    departure_date: Optional[date] = None
    budget: Optional[float] = None
    mode: Literal["search", "try_luck"] = "search"
    preference: Preference = "balanced"


class CoordinatorChatRequest(BaseModel):
    message: str
    trip_draft: TripDraft = Field(default_factory=TripDraft)


class FlightRecommendationRequest(BaseModel):
    trip_draft: TripDraft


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


class RankedFlight(FlightOption):
    rank: int
    delay_probability: float
    predicted_delay_minutes: int
    punctuality_score: int
    overall_score: int
    explanation: str


class FlightRecommendationResponse(BaseModel):
    message: str
    recommendations: list[RankedFlight]


class BookingRequest(BaseModel):
    selected_flight: RankedFlight
    traveler_name: Optional[str] = None
    email: Optional[str] = None


class BookingResponse(BaseModel):
    status: Literal["ready", "pending", "confirmed"]
    message: str
    booking_reference: Optional[str] = None
    next_step: Optional[str] = None


class ItineraryRequest(BaseModel):
    selected_flight: RankedFlight
    destination: str
    selected_slots: list[str] = Field(default_factory=list)
    preference: GuidancePreference = "culture"

    @field_validator("destination")
    @classmethod
    def normalize_destination(cls, value: str) -> str:
        return value.upper().strip()

    @field_validator("selected_slots")
    @classmethod
    def validate_selected_slots(cls, value: list[str]) -> list[str]:
        allowed = {"morning", "afternoon", "evening"}
        validated: list[str] = []
        for item in value:
            try:
                date_part, slot_part = item.split("|", 1)
            except ValueError as exc:
                raise ValueError("Each selected slot must look like YYYY-MM-DD|morning/afternoon/evening.") from exc
            date.fromisoformat(date_part)
            if slot_part not in allowed:
                raise ValueError("Slot part must be one of morning, afternoon, or evening.")
            validated.append(item)
        return validated


class ItineraryActivity(BaseModel):
    title: str
    place_name: str
    address: str
    reason: str
    start_time: str
    end_time: str
    estimated_duration_minutes: int
    estimated_duration_label: str


class ItineraryBackupPlan(BaseModel):
    title: str
    place_name: str
    address: str
    reason: str


class ItinerarySlotPlan(BaseModel):
    slot: str
    slot_label: Literal["Morning", "Afternoon", "Evening"]
    slot_window: str
    activities: list[ItineraryActivity]
    backup_plan: ItineraryBackupPlan


class ItineraryResponse(BaseModel):
    message: str
    destination: str
    preference: GuidancePreference
    plan: list[ItinerarySlotPlan]


class AgentMessageContent(BaseModel):
    type: str = "text"
    text: str
    data: Optional[dict[str, Any]] = None


class ItineraryA2ARequest(BaseModel):
    role: str = "user"
    content: AgentMessageContent
    conversation_id: str
    itinerary_request: Optional[ItineraryRequest] = None


class PurchaseRequest(BaseModel):
    destination: str
    travel_context: Optional[str] = None
    weather_context: Optional[str] = None
    trip_length_days: Optional[int] = None
    budget_level: Optional[Literal["low", "medium", "high"]] = None

    @field_validator("destination")
    @classmethod
    def normalize_destination(cls, value: str) -> str:
        return value.upper().strip()


class PurchaseSuggestion(BaseModel):
    name: str
    category: Literal["essentials", "electronics", "weather", "clothing", "travel", "personal"]
    reason: str
    priority: Literal["high", "medium", "low"]


class PurchaseResponse(BaseModel):
    message: str
    destination: str
    suggested_items: list[PurchaseSuggestion]


class CoordinatorChatResponse(BaseModel):
    type: Literal["followup", "results", "handoff", "error"]
    message: str
    trip_draft: TripDraft
    recommendations: Optional[list[RankedFlight]] = None
    handoff_agent: Optional[Literal["flight_agent", "booking_agent", "itinerary_agent", "purchase_agent"]] = None
