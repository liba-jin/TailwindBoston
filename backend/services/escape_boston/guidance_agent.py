import json
import os
import uuid
from datetime import datetime
from urllib import error, parse, request

from models.escape_boston_schemas import (
    GuidanceActivity,
    GuidanceBackupPlan,
    GuidancePlanRequest,
    GuidancePlanResponse,
    GuidanceSlotPlan,
)

SLOT_METADATA = {
    "morning": {
        "label": "Morning",
        "window": "6:00 AM - 12:00 PM",
        "start_minutes": 9 * 60,
        "end_minutes": 12 * 60,
        "target_count": 3,
    },
    "afternoon": {
        "label": "Afternoon",
        "window": "12:00 PM - 6:00 PM",
        "start_minutes": 13 * 60,
        "end_minutes": 18 * 60,
        "target_count": 3,
    },
    "evening": {
        "label": "Evening",
        "window": "6:00 PM - 12:00 AM",
        "start_minutes": 18 * 60,
        "end_minutes": 24 * 60,
        "target_count": 2,
    },
}

AIRPORT_CONTEXT = {
    "MIA": {"city": "Miami", "region": "Florida", "lat": 25.7617, "lon": -80.1918},
    "LAS": {"city": "Las Vegas", "region": "Nevada", "lat": 36.1699, "lon": -115.1398},
    "ORD": {"city": "Chicago", "region": "Illinois", "lat": 41.8781, "lon": -87.6298},
    "SFO": {"city": "San Francisco", "region": "California", "lat": 37.7749, "lon": -122.4194},
    "AUS": {"city": "Austin", "region": "Texas", "lat": 30.2672, "lon": -97.7431},
}

PREFERENCE_CATEGORIES = {
    "culture": [
        "tourism.sights",
        "entertainment.museum",
        "entertainment.culture.theatre",
        "building.historic",
    ],
    "nature": [
        "leisure.park",
        "natural",
        "tourism.attraction",
        "beach",
    ],
    "food": [
        "catering.restaurant",
        "catering.cafe",
        "commercial.food_and_drink",
    ],
    "relaxation": [
        "leisure.park",
        "leisure.spa",
        "beach",
    ],
    "nightlife": [
        "adult.nightclub",
        "catering.bar",
        "entertainment",
    ],
}


def _slot_sort_key(slot: str) -> tuple[datetime, int]:
    date_part, day_part = slot.split("|", 1)
    order = {"morning": 0, "afternoon": 1, "evening": 2}
    return (datetime.fromisoformat(date_part), order[day_part])


def _format_minutes(total_minutes: int) -> str:
    hours = (total_minutes // 60) % 24
    minutes = total_minutes % 60
    suffix = "AM" if hours < 12 else "PM"
    twelve_hour = hours % 12 or 12
    return f"{twelve_hour}:{minutes:02d} {suffix}"


def _duration_label(minutes: int) -> str:
    hours = minutes // 60
    remaining = minutes % 60
    if hours and remaining:
        return f"{hours}h {remaining}m"
    if hours:
        return f"{hours}h"
    return f"{remaining}m"


def _category_label(properties: dict) -> str:
    categories = properties.get("categories", ["tourism"])
    return categories[0].split(".")[-1].replace("_", " ")


def _activity_title(place_name: str, preference: str, category_label: str) -> str:
    if preference == "food":
        return f"Eat at {place_name}"
    if preference == "nature":
        return f"Explore {place_name}"
    if preference == "nightlife":
        return f"Spend the evening at {place_name}"
    if preference == "relaxation":
        return f"Slow down at {place_name}"
    if "museum" in category_label or "historic" in category_label or "theatre" in category_label:
        return f"Visit {place_name}"
    return f"Explore {place_name}"


def _estimate_duration_minutes(properties: dict, preference: str, day_part: str) -> int:
    categories = properties.get("categories", [])
    joined = " ".join(categories)
    if "nightclub" in joined:
        return 120
    if "museum" in joined or "historic" in joined or "theatre" in joined:
        return 90
    if "restaurant" in joined or "cafe" in joined or "bar" in joined:
        return 75 if day_part == "evening" else 60
    if "spa" in joined:
        return 90
    if "park" in joined or "beach" in joined or "natural" in joined or "attraction" in joined:
        return 75
    if preference == "nightlife":
        return 105
    return 60


def _geoapify_places(destination: str, preference: str) -> list[dict]:
    api_key = os.getenv("GEOAPIFY_API_KEY", "").strip()
    context = AIRPORT_CONTEXT.get(destination)
    if not api_key or not context:
        return []

    params = {
        "categories": ",".join(PREFERENCE_CATEGORIES[preference]),
        "filter": f"circle:{context['lon']},{context['lat']},12000",
        "bias": f"proximity:{context['lon']},{context['lat']}",
        "limit": "40",
        "conditions": "named",
        "apiKey": api_key,
    }
    url = f"https://api.geoapify.com/v2/places?{parse.urlencode(params)}"

    try:
        with request.urlopen(url, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (error.URLError, error.HTTPError, TimeoutError, json.JSONDecodeError):
        return []

    features: list[dict] = []
    seen: set[str] = set()
    for feature in payload.get("features", []):
        properties = feature.get("properties", {})
        name = properties.get("name")
        if not name or name in seen:
            continue
        seen.add(name)
        features.append(feature)
    return features


def _build_address(properties: dict) -> str:
    parts = [
        properties.get("address_line1"),
        properties.get("city"),
        properties.get("state"),
    ]
    compact = ", ".join(part for part in parts if part)
    return compact or properties.get("formatted") or "Local area"


def _build_reason(place_name: str, city: str, preference: str, day_part: str, category_label: str) -> str:
    return (
        f"Chosen because {place_name} is a real {category_label} stop in {city} and fits a {preference}-leaning "
        f"{day_part} block with a realistic visit window."
    )


def _build_activity(feature: dict, destination: str, preference: str, slot: str, day_part: str, start_minutes: int) -> tuple[GuidanceActivity, int]:
    properties = feature.get("properties", {})
    place_name = properties.get("name") or "Local recommendation"
    category_label = _category_label(properties)
    duration = _estimate_duration_minutes(properties, preference, day_part)
    end_minutes = start_minutes + duration
    city = AIRPORT_CONTEXT.get(destination, {}).get("city", destination)

    activity = GuidanceActivity(
        title=_activity_title(place_name, preference, category_label),
        place_name=place_name,
        address=_build_address(properties),
        reason=_build_reason(place_name, city, preference, day_part, category_label),
        start_time=_format_minutes(start_minutes),
        end_time=_format_minutes(end_minutes),
        estimated_duration_minutes=duration,
        estimated_duration_label=_duration_label(duration),
    )
    return activity, end_minutes


def _fallback_activity(destination: str, preference: str, day_part: str, start_minutes: int, duration: int) -> GuidanceActivity:
    city = AIRPORT_CONTEXT.get(destination, {}).get("city", destination)
    place_name = f"{city} local {preference} stop"
    end_minutes = start_minutes + duration
    return GuidanceActivity(
        title=f"Explore {place_name}",
        place_name=place_name,
        address=f"{city}, {AIRPORT_CONTEXT.get(destination, {}).get('region', '')}".strip(", "),
        reason=f"Fallback suggestion for a {preference}-leaning {day_part} slot when live venue data is limited.",
        start_time=_format_minutes(start_minutes),
        end_time=_format_minutes(end_minutes),
        estimated_duration_minutes=duration,
        estimated_duration_label=_duration_label(duration),
    )


def _fallback_backup(destination: str, preference: str, day_part: str) -> GuidanceBackupPlan:
    city = AIRPORT_CONTEXT.get(destination, {}).get("city", destination)
    return GuidanceBackupPlan(
        title=f"Backup {day_part} option in {city}",
        place_name=f"Flexible {preference} backup in {city}",
        address=f"{city}, {AIRPORT_CONTEXT.get(destination, {}).get('region', '')}".strip(", "),
        reason=f"Use this backup if the main {day_part} plan feels too packed or a venue is unexpectedly unavailable.",
    )


def _backup_from_feature(feature: dict, destination: str, preference: str, day_part: str) -> GuidanceBackupPlan:
    properties = feature.get("properties", {})
    place_name = properties.get("name") or "Alternate stop"
    category_label = _category_label(properties)
    city = AIRPORT_CONTEXT.get(destination, {}).get("city", destination)
    return GuidanceBackupPlan(
        title=f"Backup stop: {place_name}",
        place_name=place_name,
        address=_build_address(properties),
        reason=(
            f"Keep {place_name} in reserve if you want a lighter {day_part} alternative. "
            f"It is a real {category_label} option in {city} that still matches your {preference} preference."
        ),
    )


def _build_slot_plan(features: list[dict], feature_index: int, destination: str, preference: str, slot: str) -> tuple[GuidanceSlotPlan, int]:
    _, day_part = slot.split("|", 1)
    slot_meta = SLOT_METADATA[day_part]
    current_minutes = slot_meta["start_minutes"]
    end_limit = slot_meta["end_minutes"]
    transit_gap = 15
    activities: list[GuidanceActivity] = []
    count = 0

    while feature_index < len(features) and count < 4:
        feature = features[feature_index]
        candidate_duration = _estimate_duration_minutes(feature.get("properties", {}), preference, day_part)
        if activities and current_minutes + candidate_duration > end_limit:
            break
        if not activities and current_minutes + candidate_duration > end_limit:
            candidate_duration = max(45, end_limit - current_minutes)

        activity, end_minutes = _build_activity(feature, destination, preference, slot, day_part, current_minutes)
        if not activities and end_minutes > end_limit:
            activity = _fallback_activity(destination, preference, day_part, slot_meta["start_minutes"], 60)
            current_minutes = slot_meta["start_minutes"] + 75
            feature_index += 1
        else:
            current_minutes = end_minutes + transit_gap
            feature_index += 1
        activities.append(activity)
        count += 1

        if count >= slot_meta["target_count"] and current_minutes + 60 > end_limit:
            break

    if not activities:
        activities.append(_fallback_activity(destination, preference, day_part, slot_meta["start_minutes"], 60))

    if feature_index < len(features):
        backup_plan = _backup_from_feature(features[feature_index], destination, preference, day_part)
        feature_index += 1
    else:
        backup_plan = _fallback_backup(destination, preference, day_part)

    return GuidanceSlotPlan(
        slot=slot,
        slot_label=slot_meta["label"],
        slot_window=slot_meta["window"],
        activities=activities,
        backup_plan=backup_plan,
    ), feature_index


def _local_guidance_plan(payload: GuidancePlanRequest) -> GuidancePlanResponse:
    ordered_slots = sorted(payload.selected_slots, key=_slot_sort_key)
    features = _geoapify_places(payload.destination, payload.preference)
    feature_index = 0
    plan: list[GuidanceSlotPlan] = []

    for slot in ordered_slots:
        slot_plan, feature_index = _build_slot_plan(features, feature_index, payload.destination, payload.preference, slot)
        plan.append(slot_plan)

    return GuidancePlanResponse(
        message=f"I built a real-world {payload.preference}-leaning plan for your next week in {payload.destination}.",
        destination=payload.destination,
        preference=payload.preference,
        plan=plan,
    )


def run_guidance_plan(payload: GuidancePlanRequest) -> GuidancePlanResponse:
    service_url = os.getenv("ITINERARY_AGENT_URL", "").strip() or os.getenv("GUIDANCE_AGENT_URL", "").strip()
    if service_url:
        body = json.dumps(
            {
                "role": "user",
                "content": {
                    "type": "text",
                    "text": f"Build a {payload.preference}-leaning itinerary for {payload.destination}.",
                },
                "conversation_id": f"guidance-{payload.chosen_flight.flight_id}-{uuid.uuid4().hex[:8]}",
                "itinerary_request": {
                    "selected_flight": payload.chosen_flight.model_dump(mode="json"),
                    "destination": payload.destination,
                    "selected_slots": payload.selected_slots,
                    "preference": payload.preference,
                },
            }
        ).encode("utf-8")
        http_request = request.Request(
            url=f"{service_url.rstrip('/')}/a2a",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(http_request, timeout=25) as response:
                response_json = json.loads(response.read().decode("utf-8"))
            itinerary_payload = response_json.get("itinerary_plan", response_json)
            return GuidancePlanResponse.model_validate(itinerary_payload)
        except (error.URLError, error.HTTPError, json.JSONDecodeError, ValueError):
            pass

    return _local_guidance_plan(payload)
