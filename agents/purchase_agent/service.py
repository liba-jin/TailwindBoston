from agents.shared.schemas import PurchaseRequest, PurchaseResponse, PurchaseSuggestion


def generate_purchase_suggestions(payload: PurchaseRequest) -> PurchaseResponse:
    destination = payload.destination.upper().strip()
    travel_context = (payload.travel_context or "").lower().strip()
    weather_context = (payload.weather_context or "").lower().strip()
    trip_length_days = payload.trip_length_days

    suggestions: list[PurchaseSuggestion] = []
    seen_names: set[str] = set()

    def add_item(name: str, category: str, reason: str, priority: str) -> None:
        if name in seen_names:
            return
        seen_names.add(name)
        suggestions.append(
            PurchaseSuggestion(
                name=name,
                category=category,
                reason=reason,
                priority=priority,
            )
        )

    # Base essentials
    add_item(
        name="Carry-on organizer",
        category="essentials",
        reason="Helps keep small travel items organized and easy to access during the trip.",
        priority="high",
    )
    add_item(
        name="Portable charger",
        category="electronics",
        reason="Useful for navigation, boarding passes, and staying connected during travel.",
        priority="high",
    )
    add_item(
        name="Travel document holder",
        category="travel",
        reason="Keeps your passport, ID, and boarding materials together in one place.",
        priority="medium",
    )

    # Weather-based suggestions
    if weather_context == "hot":
        add_item(
            name="Sunscreen",
            category="weather",
            reason="Recommended because hot weather can lead to strong sun exposure during the trip.",
            priority="high",
        )
        add_item(
            name="Sunglasses",
            category="weather",
            reason="Helpful for comfort and eye protection in bright conditions.",
            priority="medium",
        )
    elif weather_context == "cold":
        add_item(
            name="Warm jacket",
            category="clothing",
            reason="Recommended for staying comfortable in cold weather.",
            priority="high",
        )
        add_item(
            name="Thermal layer",
            category="clothing",
            reason="Useful as an extra layer when temperatures are low.",
            priority="medium",
        )
    elif weather_context == "rainy":
        add_item(
            name="Compact umbrella",
            category="weather",
            reason="Helpful for unexpected rain during local travel and sightseeing.",
            priority="high",
        )
        add_item(
            name="Water-resistant shoes",
            category="clothing",
            reason="Useful for staying comfortable when walking in wet conditions.",
            priority="medium",
        )
    elif weather_context == "mixed":
        add_item(
            name="Foldable umbrella",
            category="weather",
            reason="Good to carry when weather conditions may change during the day.",
            priority="medium",
        )
        add_item(
            name="Light outer layer",
            category="clothing",
            reason="Useful for adjusting to changing temperatures.",
            priority="medium",
        )

    # Travel-context suggestions
    if travel_context == "business":
        add_item(
            name="Laptop sleeve",
            category="electronics",
            reason="Protects your laptop and makes business travel more convenient.",
            priority="high",
        )
        add_item(
            name="Professional outfit bag",
            category="travel",
            reason="Helps keep formal clothing neat during travel.",
            priority="medium",
        )
    elif travel_context == "vacation":
        add_item(
            name="Day bag",
            category="travel",
            reason="Useful for carrying daily essentials during sightseeing and activities.",
            priority="medium",
        )
        add_item(
            name="Comfortable walking shoes",
            category="clothing",
            reason="Recommended for longer periods of walking during vacation activities.",
            priority="high",
        )
    elif travel_context == "short_trip":
        add_item(
            name="Compact toiletry kit",
            category="personal",
            reason="A small toiletry set is convenient for short travel.",
            priority="medium",
        )
    elif travel_context == "city_exploration":
        add_item(
            name="Crossbody bag",
            category="travel",
            reason="Useful for carrying essentials securely while moving around the city.",
            priority="medium",
        )
        add_item(
            name="Comfortable walking shoes",
            category="clothing",
            reason="Recommended for city walking and longer daily movement.",
            priority="high",
        )
    elif travel_context == "outdoor":
        add_item(
            name="Reusable water bottle",
            category="essentials",
            reason="Helpful for staying hydrated during outdoor activities.",
            priority="medium",
        )
        add_item(
            name="Sun hat",
            category="clothing",
            reason="Useful for outdoor sun protection.",
            priority="medium",
        )

    # Trip-length suggestions
    if trip_length_days is not None:
        if trip_length_days <= 2:
            add_item(
                name="Mini laundry kit",
                category="personal",
                reason="Useful for keeping a short trip light and organized.",
                priority="low",
            )
        elif 3 <= trip_length_days <= 5:
            add_item(
                name="Extra casual outfit",
                category="clothing",
                reason="Recommended for a medium-length trip with multiple daily activities.",
                priority="medium",
            )
        elif trip_length_days >= 6:
            add_item(
                name="Medication organizer",
                category="personal",
                reason="Helpful for longer trips when keeping daily essentials organized matters more.",
                priority="medium",
            )
            add_item(
                name="Laundry bag",
                category="travel",
                reason="Useful for separating clean and used clothing during a longer stay.",
                priority="medium",
            )

    return PurchaseResponse(
        message=f"Purchase suggestions prepared for your {destination} trip.",
        destination=destination,
        suggested_items=suggestions,
    )