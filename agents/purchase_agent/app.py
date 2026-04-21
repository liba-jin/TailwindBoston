from fastapi import FastAPI

from agents.purchase_agent.service import generate_purchase_suggestions
from agents.shared.schemas import PurchaseRequest, PurchaseResponse

app = FastAPI(title="Tailwind Boston Purchase Agent", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "purchase_agent"}


@app.post("/suggest", response_model=PurchaseResponse)
def suggest_products(payload: PurchaseRequest):
    return generate_purchase_suggestions(payload)