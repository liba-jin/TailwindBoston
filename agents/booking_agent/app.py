from fastapi import FastAPI

from agents.shared.schemas import BookingRequest, BookingResponse

app = FastAPI(title="Tailwind Boston Ticket Booking Agent", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "booking_agent"}


@app.post("/book", response_model=BookingResponse)
def book_ticket(payload: BookingRequest):
    flight_label = f"{payload.selected_flight.airline} {payload.selected_flight.flight_number}"
    return BookingResponse(
        status="pending",
        message=f"Booking flow initialized for {flight_label}. Real OTA integration is the next step.",
        booking_reference=None,
        next_step="Collect traveler details and connect a booking provider API.",
    )
