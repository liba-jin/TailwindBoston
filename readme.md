# Tailwind Boston

Tailwind Boston is a Boston-based travel planning system built around a **network of agents**. The project starts with flight discovery from Boston and is evolving into a multi-agent experience where the user can move from flight recommendation to booking, trip planning, and purchase support.

## Core Plan

The target system is organized around **five agents**:

1. **Coordinator Agent**
2. **Flight Rating and Recommendation Agent**
3. **Ticket Booking Agent**
4. **Itinerary Agent**
5. **Purchase Agent**

This is the main architecture direction for the project.

## Agent Responsibilities

### 1. Coordinator Agent

The Coordinator Agent is the main entry point for the user.

It is responsible for:
- receiving user requests
- collecting travel intent and missing details
- routing the user to the right specialist agent
- managing the conversation flow across the system

### 2. Flight Rating and Recommendation Agent

This agent is responsible for:
- retrieving candidate outbound flights from Boston
- filtering results
- comparing options
- ranking and recommending flights to the user

This agent can use supporting tools such as:
- flight information APIs
- weather data APIs
- future punctuality modeling
- ranking logic

### 3. Ticket Booking Agent

This agent is responsible for:
- handling flight selection after recommendation
- preparing booking actions
- connecting to a future OTA or booking provider
- returning booking status or next-step information

### 4. Itinerary Agent

This agent is responsible for:
- generating destination-side travel plans after flight selection
- building activity schedules for the user’s available time slots
- using real location data where possible
- recommending what to do during the trip

The current Guidance Agent flow is the first implemented version of this itinerary behavior.

### 5. Purchase Agent

This agent is responsible for:
- recommending trip-related purchases
- surfacing useful travel items or destination-specific needs
- supporting the user beyond transportation alone

## What Is and Is Not an Agent

In this architecture:
- the **five items above are agents**
- APIs, models, and algorithms are **supporting tools**, not agents

Examples of supporting tools:
- flight information API
- weather data API
- Geoapify Places API
- punctuality model
- ranking algorithm
- booking / shopping platform APIs

## Current Project Status

The project currently includes:
- a public frontend deployed on Vercel
- a public backend deployed on Render
- a public NEST bridge deployed on Render
- successful NANDA registration
- a working guided flight recommendation flow
- a working `Lucky Landing` shortcut
- an implemented Guidance / Itinerary flow that starts after a flight is selected
- monorepo scaffolding for the five-agent architecture

## Current Implemented Specialist Flow

The first real post-flight specialist flow is the **Guidance Agent / Itinerary Agent** flow.

Current behavior:
- user gets flight results
- user selects one specific flight
- user is asked: `Need a plan for your trip?`
- user selects availability in the next 7 days
- availability is limited to:
  - `Morning`
  - `Afternoon`
  - `Evening`
- user chooses a travel preference:
  - `culture`
  - `nature`
  - `food`
  - `relaxation`
  - `nightlife`
- the system generates a destination plan

Current itinerary output includes:
- exact time ranges for activities
- estimated duration
- real place names when live location data is available
- addresses
- a reason for each recommendation
- one backup plan for each time slot

## Time Slot Definitions

The itinerary flow uses these slot definitions:
- **Morning**: `6:00 AM - 12:00 PM`
- **Afternoon**: `12:00 PM - 6:00 PM`
- **Evening**: `6:00 PM - 12:00 AM`

## Current Architecture Layers

Tailwind Boston currently operates through these practical layers:

1. **Frontend**
2. **Backend**
3. **NEST bridge**
4. **Emerging multi-agent service structure**

### Frontend

The frontend is a React + Vite interface where users can:
- enter a trip request
- answer follow-up questions
- trigger `Lucky Landing`
- review ranked flight options
- choose a flight for itinerary generation
- generate a trip plan

### Backend

The backend is a FastAPI application that currently handles:
- the conversational coordinator flow
- flight recommendation logic
- guidance / itinerary generation
- supporting routing for the current MVP

### NEST Bridge

The NEST bridge exposes:
- `/health`
- `/agent_facts.json`
- `/a2a`

It allows the project to appear and operate as a registered NANDA/NEST-compatible agent.

## Agent Network Direction

The intended service-level structure is:

```mermaid
flowchart LR
    U["User"] --> C["Coordinator Agent"]
    C --> F["Flight Rating and Recommendation Agent"]
    C --> B["Ticket Booking Agent"]
    C --> I["Itinerary Agent"]
    C --> P["Purchase Agent"]

    F --> FA["Flight Info API"]
    F --> WA["Weather Data API"]
    F --> PM["Punctuality Model"]
    F --> RA["Ranking Algorithm"]

    B --> OTA["Booking / OTA API"]
    I --> GA["Geoapify Places API"]
    P --> SA["Shopping / Product API"]
```

This means:
- the **Coordinator Agent** orchestrates the system
- the **Flight Agent** handles flight recommendation
- the **Booking Agent** handles booking flow
- the **Itinerary Agent** handles activity planning
- the **Purchase Agent** handles trip-related purchases
- APIs and models are used underneath as tools

## Monorepo Structure

The repository is moving toward a monorepo-based multi-agent structure.

Current agent scaffolding exists under:
- `agents/coordinator_agent/`
- `agents/flight_agent/`
- `agents/booking_agent/`
- `agents/itinerary_agent/`
- `agents/purchase_agent/`
- `agents/shared/`

This allows the agents to be developed and eventually deployed separately while still sharing schemas and project context.

## Public URLs

- Frontend: `https://tailwind-boston.vercel.app`
- Backend: `https://tailwindboston.onrender.com`
- Backend docs: `https://tailwindboston.onrender.com/docs`
- NEST bridge: `https://tailwindboston-nanda.onrender.com`
- Agent facts: `https://tailwindboston-nanda.onrender.com/agent_facts.json`
- A2A endpoint: `https://tailwindboston-nanda.onrender.com/a2a`

## Tech Stack

### Frontend
- React
- Vite
- JavaScript / JSX
- Vercel

### Backend
- FastAPI
- Python
- Uvicorn
- Render

### Current External Services
- Gemini API
- Geoapify Places API

### NEST / NANDA Layer
- FastAPI bridge service
- Render

## Current Limitations

Important current limitations:
- flight inventory is still not fully backed by a real end-to-end airline booking pipeline
- booking, purchase, and itinerary specialist agents are still being expanded from scaffold to full behavior
- some destinations depend on curated airport-to-city context in the current itinerary MVP
- the five-agent architecture is partially implemented and still under active buildout

## Development Direction

The next major steps are:
- continue separating the five agents into clearer standalone services
- deepen the Flight Recommendation Agent with real data sources
- expand the Ticket Booking Agent beyond placeholder flow
- expand the Itinerary Agent with richer real destination activities
- build out the Purchase Agent with meaningful product recommendations

## License

MIT License
