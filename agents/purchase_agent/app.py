from fastapi import FastAPI

from agents.shared.schemas import PurchaseRequest, PurchaseResponse

app = FastAPI(title="Tailwind Boston Purchase Agent", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "purchase_agent"}


@app.post("/suggest", response_model=PurchaseResponse)
def suggest_products(payload: PurchaseRequest):
    destination = payload.destination.upper()
    suggestions = [
        "Carry-on organizer",
        "Portable charger",
        f"Destination-ready essentials for {destination}",
    ]
    return PurchaseResponse(
        message=f"Purchase suggestions prepared for the {destination} trip context.",
        suggested_items=suggestions,
    )
