from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.prediction_service import PredictionService

router = APIRouter()

@router.post("/generate")
async def generate_predictions(db: AsyncSession = Depends(get_db)):
    predictions = await PredictionService.create_predictions_for_all_communities(db)
    return {"count": len(predictions), "status": "generated"}
