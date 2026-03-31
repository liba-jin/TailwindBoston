# Tailwind Boston NEST Bridge

This small service exposes NEST-friendly endpoints and forwards requests to the deployed Tailwind Boston backend.

## Endpoints
- GET /health
- GET /agent_facts.json
- POST /a2a

## Environment variables
- TAILWIND_BACKEND_URL=https://tailwindboston.onrender.com
- NEST_PUBLIC_URL=https://your-public-nest-service-url
- AGENT_ID=tailwind-boston-agent
- AGENT_NAME=Tailwind Boston
- AGENT_DESCRIPTION=Short agent description

## Run locally
uvicorn app:app --host 0.0.0.0 --port 7000
