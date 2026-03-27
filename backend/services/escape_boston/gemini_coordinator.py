import json
import os
from urllib import error, request

from models.escape_boston_schemas import CoordinatorDraft

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

SUPPORTED_DESTINATIONS = sorted([
    'ACK', 'ACY', 'ATL', 'AUS', 'AVL', 'BNA', 'BUF', 'BUR', 'BWI', 'BZN',
    'CHS', 'CLE', 'CLT', 'CMH', 'CVG', 'DAL', 'DCA', 'DEN', 'DFW', 'DTW',
    'EWR', 'EYW', 'FLL', 'GRB', 'GSP', 'HDN', 'HNL', 'HOU', 'IAD', 'IAH',
    'ILM', 'IND', 'ISP', 'JAC', 'JAX', 'JFK', 'LAS', 'LAX', 'LGA', 'LGB',
    'MCI', 'MCO', 'MDW', 'MIA', 'MKE', 'MSN', 'MSP', 'MSY', 'MTJ', 'MVY',
    'MYR', 'OAK', 'OMA', 'ORD', 'ORF', 'PBI', 'PDX', 'PHL', 'PHX', 'PIT',
    'PNS', 'PQI', 'PSP', 'RDU', 'RIC', 'ROC', 'RSW', 'SAN', 'SAT', 'SAV',
    'SBN', 'SDF', 'SEA', 'SFO', 'SJC', 'SJU', 'SLC', 'SMF', 'SRQ', 'STL',
    'STT', 'SYR', 'TPA', 'TVC'
])

SYSTEM_PROMPT = f"""
You are the Coordinator Agent for Tailwind Boston, a flight recommendation assistant focused on one-way outbound flights from Boston.

Your job is to read the user's latest message and the current trip draft, then return JSON only.

Rules:
- Only extract these fields:
  destination, departure_date, budget, mode, preference
- origin is always BOS
- destination must be one of the supported airport codes if confidently known
- supported destinations are: {", ".join(SUPPORTED_DESTINATIONS)}
- if the user wants flexible discovery, set mode to \"try_luck\"
- preference must be one of:
  balanced, cheapest, fastest, most_reliable
- departure_date must be in YYYY-MM-DD format if known
- do not invent missing values
- if something is unclear, leave it null and ask one short follow-up question
- output valid JSON only
"""


def _extract_text(response_json: dict) -> str:
    candidates = response_json.get("candidates") or []
    if not candidates:
        raise ValueError("Gemini returned no candidates.")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts if "text" in part).strip()
    if not text:
        raise ValueError("Gemini returned an empty response.")
    return text


def _parse_json_from_text(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Gemini did not return JSON.")
    return json.loads(cleaned[start:end + 1])


def parse_trip_intent(message: str, trip_draft: CoordinatorDraft) -> dict:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    user_prompt = f"""
Current trip draft:
{json.dumps(trip_draft.model_dump(mode="json"), indent=2)}

User message:
{message}

Return JSON in this shape:
{{
  "destination": null,
  "departure_date": null,
  "budget": null,
  "mode": null,
  "preference": null,
  "needs_followup": true,
  "followup_question": "",
  "reasoning_note": ""
}}
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": SYSTEM_PROMPT},
                    {"text": user_prompt},
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "responseMimeType": "application/json",
        },
    }

    body = json.dumps(payload).encode("utf-8")
    http_request = request.Request(
        url=f"{GEMINI_URL}?key={api_key}",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(http_request, timeout=30) as response:
            response_json = json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Gemini request failed: {detail or exc.reason}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Gemini request could not be completed: {exc.reason}") from exc

    data = _parse_json_from_text(_extract_text(response_json))

    destination = data.get("destination")
    if destination:
        destination = str(destination).upper().strip()
        if destination not in SUPPORTED_DESTINATIONS:
            data["destination"] = None
            data["needs_followup"] = True
            data["followup_question"] = (
                "I couldn't match that destination to a supported airport code. "
                "Which airport code would you like to fly to?"
            )
        else:
            data["destination"] = destination

    if data.get("departure_date"):
        data["departure_date"] = str(data["departure_date"]).strip()
    if data.get("budget") is not None:
        try:
            data["budget"] = float(data["budget"])
        except (TypeError, ValueError):
            data["budget"] = None
            data["needs_followup"] = True
            data["followup_question"] = "What budget would you like me to use?"

    return data


def merge_trip_draft(trip_draft: CoordinatorDraft, llm_result: dict) -> CoordinatorDraft:
    merged = trip_draft.model_dump(mode="json")
    for field in ["destination", "departure_date", "budget", "mode", "preference"]:
        value = llm_result.get(field)
        if value is not None and value != "":
            merged[field] = value
    return CoordinatorDraft.model_validate(merged)
