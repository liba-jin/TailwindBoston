# Tailwind Boston Agent Network

This folder starts the transition from one backend application to a network of separately deployable agents.

## Planned agent set

1. `coordinator_agent`
2. `flight_agent`
3. `booking_agent`
4. `itinerary_agent`
5. `purchase_agent`

## Supporting non-agent components

- Flight Info API
- Weather Data API
- Punctuality model
- Ranking algorithm

## Current scaffold status

- `coordinator_agent`: wired to current Tailwind Boston conversation and planning flow
- `flight_agent`: wired to current recommendation flow
- `booking_agent`: stubbed
- `itinerary_agent`: stubbed
- `purchase_agent`: stubbed
- `shared/schemas.py`: shared API contracts for cross-agent communication

## Next implementation steps

1. move shared schemas into a reusable package
2. replace in-process imports with HTTP calls between agents
3. give each agent its own requirements and deployment config
4. move the punctuality model behind a dedicated service if needed
5. connect real external APIs for booking, itinerary, and purchase flows
