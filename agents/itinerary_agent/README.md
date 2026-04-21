# Tailwind Boston Itinerary Agent

This service is the individually deployable itinerary specialist in the Tailwind Boston agent network.

It accepts a chosen flight, destination, selected time slots, and a trip preference, then returns a structured destination plan with:

- time-slot-based schedules
- real activity names when Geoapify returns usable data
- addresses
- reasons for each activity
- one backup plan per slot

## Endpoints

- `GET /health`
- `GET /agent_facts.json`
- `POST /plan`
- `POST /a2a`

## Environment Variables

- `GEOAPIFY_API_KEY=your_geoapify_key`
- `ITINERARY_AGENT_ID=tailwind-boston-itinerary-agent`
- `ITINERARY_AGENT_NAME=Tailwind Boston Itinerary Agent`
- `ITINERARY_AGENT_PUBLIC_URL=https://your-itinerary-agent.onrender.com`
- `ITINERARY_AGENT_DESCRIPTION=Short description of the itinerary agent`

## A2A Input

The `/a2a` endpoint accepts:

1. `itinerary_request` as a structured object, or
2. `content.data` with the itinerary payload, or
3. JSON text in `content.text`

### Example

```json
{
  "role": "user",
  "content": {
    "type": "text",
    "text": "Build an itinerary for my selected flight."
  },
  "conversation_id": "trip-123",
  "itinerary_request": {
    "selected_flight": {
      "rank": 1,
      "flight_id": "MIA202605081",
      "airline": "JetBlue",
      "flight_number": "TB110",
      "origin": "BOS",
      "destination": "MIA",
      "departure_time": "2026-05-08T09:00:00",
      "arrival_time": "2026-05-08T12:15:00",
      "duration_minutes": 195,
      "stops": 0,
      "price_usd": 179.0,
      "booking_url": "https://example.com/flights/mia/1",
      "delay_probability": 0.14,
      "predicted_delay_minutes": 6,
      "punctuality_score": 86,
      "overall_score": 95,
      "explanation": "Example ranked flight"
    },
    "destination": "MIA",
    "selected_slots": ["2026-05-09|morning", "2026-05-09|evening"],
    "preference": "culture"
  }
}
```

## Local Run

```bash
uvicorn agents.itinerary_agent.app:app --host 0.0.0.0 --port 7100
```

## Render Deployment

- Root Directory: `agents/itinerary_agent`
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app:app --host 0.0.0.0 --port $PORT`

If the main Tailwind Boston backend should hand off itinerary planning to this deployed agent, set:

- `ITINERARY_AGENT_URL=https://your-itinerary-agent.onrender.com`

in the backend service environment.
