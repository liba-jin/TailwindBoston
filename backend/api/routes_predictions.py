from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from models.schemas import PredictionSchema
from models.db_models import Prediction
from services.prediction_service import run_predictions

router_predictions = APIRouter(prefix="/api/predictions", tags=["Predictions"])

@router_predictions.get("/", response_model=list[PredictionSchema])
def get_predictions(limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Prediction).order_by(
        Prediction.scheduled_time
    ).limit(limit).all()

@router_predictions.post("/run")
def trigger_predictions(db: Session = Depends(get_db)):
    run_predictions(db)
    return {"status": "predictions updated"}

@router_predictions.get("/stats")
def prediction_stats(db: Session = Depends(get_db)):
    total   = db.query(Prediction).count()
    delayed = db.query(Prediction).filter(Prediction.is_delayed == True).count()
    return {
        "total":      total,
        "delayed":    delayed,
        "on_time":    total - delayed,
        "delay_rate": round(delayed / total * 100, 1) if total > 0 else 0}