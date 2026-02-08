"""
Prediction API endpoints.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.prediction_repo import PredictionRepository
from app.schemas.prediction import (
    PredictionCreate,
    PredictionResponse,
    PredictionUpdate,
    PredictionList,
)
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/", response_model=PredictionResponse, status_code=201)
async def create_prediction(
    prediction: PredictionCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new risk prediction.
    
    Args:
        prediction: Prediction data
        db: Database session
        
    Returns:
        Created prediction
    """
    try:
        db_prediction = await PredictionRepository.create(db, prediction)
        logger.info(
            "prediction_created",
            prediction_id=db_prediction.id,
            location=db_prediction.location_name,
            risk_score=db_prediction.risk_score
        )
        return db_prediction
    except Exception as e:
        logger.error("prediction_creation_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create prediction")


@router.get("/", response_model=PredictionList)
async def get_predictions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all predictions with pagination.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        
    Returns:
        Paginated list of predictions
    """
    predictions = await PredictionRepository.get_all(db, skip=skip, limit=limit)
    total = await PredictionRepository.count(db)
    
    return PredictionList(
        predictions=predictions,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/active", response_model=List[PredictionResponse])
async def get_active_predictions(db: AsyncSession = Depends(get_db)):
    """
    Get all active predictions.
    
    Returns:
        List of active predictions ordered by risk score
    """
    predictions = await PredictionRepository.get_active(db)
    return predictions


@router.get("/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific prediction by ID.
    
    Args:
        prediction_id: Prediction ID
        db: Database session
        
    Returns:
        Prediction details
    """
    prediction = await PredictionRepository.get_by_id(db, prediction_id)
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return prediction


@router.patch("/{prediction_id}", response_model=PredictionResponse)
async def update_prediction(
    prediction_id: int,
    update_data: PredictionUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a prediction.
    
    Args:
        prediction_id: Prediction ID
        update_data: Fields to update
        db: Database session
        
    Returns:
        Updated prediction
    """
    prediction = await PredictionRepository.update(db, prediction_id, update_data)
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    logger.info("prediction_updated", prediction_id=prediction_id)
    return prediction


@router.delete("/{prediction_id}", status_code=204)
async def delete_prediction(
    prediction_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a prediction.
    
    Args:
        prediction_id: Prediction ID
        db: Database session
    """
    deleted = await PredictionRepository.delete(db, prediction_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    logger.info("prediction_deleted", prediction_id=prediction_id)
    return None



__all__ = ["router"]