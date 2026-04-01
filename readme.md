# Tailwind Boston

Tailwind Boston is a Boston-based flight-planning agent that helps users explore and rank outbound flight options from Boston. The project combines a minimal conversational frontend, a deployed FastAPI backend, and a NEST/NANDA bridge so the system can function both as a public web application and as a registered agent.

## Current MVP

The current MVP includes:

- a public frontend deployed on Vercel
- a public backend deployed on Render
- a public NEST bridge deployed on Render
- a working registered agent on NANDA
- a conversation flow for guided search
- a one-click `Lucky Landing` discovery mode

Important current limitations:

- current flight options are still mock/demo data rather than live airline inventory
- the punctuality modeling stage is still pending and has not been finalized yet

## Public URLs

- Frontend: `https://tailwind-boston.vercel.app`
- Backend: `https://tailwindboston.onrender.com`
- Backend docs: `https://tailwindboston.onrender.com/docs`
- NEST bridge: `https://tailwindboston-nanda.onrender.com`
- Agent facts: `https://tailwindboston-nanda.onrender.com/agent_facts.json`
- A2A endpoint: `https://tailwindboston-nanda.onrender.com/a2a`

## System Architecture

Tailwind Boston has three practical layers:

1. **Frontend**
2. **Backend**
3. **NEST bridge**

### Frontend

The frontend is a minimal React + Vite interface where users can:

- type a travel request
- answer follow-up questions
- click `Lucky Landing` for one-click discovery
- view ranked recommendations

### Backend

The backend is a FastAPI application that handles:

- the conversational coordinator flow
- trip draft collection
- candidate flight generation
- provisional reliability scoring
- ranking and recommendation output

### NEST Bridge

The NEST bridge is a thin wrapper service that exposes:

- `/health`
- `/agent_facts.json`
- `/a2a`

It forwards NEST-style requests to the deployed Tailwind Boston backend and makes the project registrable in NANDA.

## Current Internal Structure

The current implementation is best described as an **agent-led workflow** rather than a collection of separately deployed microservices.

The main orchestrator is:

- **Coordinator Agent**

The rest of the pipeline currently includes:

- flight search / flight retrieval stage
- provisional punctuality scoring stage
- ranking stage

These stages are inside the same deployed backend service.

## Long-Run Target Pipeline

In the longer-term version of the system, the architecture should be:

```mermaid
flowchart LR
    C["Coordinator Agent"] --> F["Flight Info API"]
    F --> W["Weather Data API"]
    W --> P["Punctuality Model"]
    P --> R["Ranking Algorithm"]
```

This means:

- the **Coordinator Agent** handles conversation and planning orchestration
- the **Flight Info API** provides flight candidates
- the **Weather Data API** provides operational weather context
- the **Punctuality Model** is a planned future component for reliability estimation
- the **Ranking Algorithm** produces the final ranked itineraries

Important wording:

- **Coordinator** is the main agent
- **Punctuality** is a model
- **Ranking** is an algorithm

## User Flow

### Guided Search

1. user opens Tailwind Boston
2. user enters a destination or travel intent
3. Coordinator collects or validates the trip draft
4. the system generates candidate one-way flights
5. the system scores and ranks options
6. the UI returns recommendation cards

### Lucky Landing

1. user opens Tailwind Boston
2. user clicks `Lucky Landing`
3. the system skips guided questioning
4. the backend generates a flexible discovery set
5. options are ranked and returned directly

## Deployment Model

### Frontend deployment

- Platform: Vercel
- Purpose: user-facing UI

### Backend deployment

- Platform: Render
- Purpose: main application logic

### NEST deployment

- Platform: Render
- Purpose: NEST/NANDA-compatible bridge

## NANDA / NEST Integration

Tailwind Boston is registered as a NANDA agent through the bridge service.

The bridge enables:

- public health checks
- public agent metadata
- A2A-style requests
- discovery in the NANDA registry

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

### LLM / AI

- Gemini API for coordinator-side language understanding

### NEST layer

- FastAPI bridge service
- Render

## Example A2A Input

```json
{
  "role": "user",
  "content": {
    "type": "text",
    "text": "MIA on 2026-05-08 under 350"
  },
  "conversation_id": "test-1"
}
```

## Current Status

The project currently has:

- public deployment
- working frontend
- working backend
- working NEST bridge
- successful NANDA registration

## Next Improvements

The strongest next improvements are:

- replace mock flight retrieval with a real flight information API
- add weather data API integration into the long-run pipeline
- finalize and integrate the punctuality modeling stage
- make the ranking pipeline use richer real-world signals

## License

MIT License
