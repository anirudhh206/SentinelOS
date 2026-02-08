"""
Prediction repository - data access layer.
"""
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.prediction import Prediction
from app.schemas.prediction import PredictionCreate, PredictionUpdate


class PredictionRepository:
    """Repository for Prediction model operations."""
    
    @staticmethod
    async def create(db: AsyncSession, prediction: PredictionCreate) -> Prediction:
        """Create a new prediction."""
        db_prediction = Prediction(**prediction.model_dump())
        db.add(db_prediction)
        await db.flush()
        await db.refresh(db_prediction)
        return db_prediction
    
    @staticmethod
    async def get_by_id(db: AsyncSession, prediction_id: int) -> Optional[Prediction]:
        """Get prediction by ID."""
        result = await db.execute(
            select(Prediction).where(Prediction.id == prediction_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all(
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 100
    ) -> list[Prediction]:
        """Get all predictions with pagination."""
        result = await db.execute(
            select(Prediction)
            .order_by(Prediction.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_active(db: AsyncSession) -> list[Prediction]:
        """Get all active predictions."""
        result = await db.execute(
            select(Prediction)
            .where(Prediction.is_active == True)
            .order_by(Prediction.risk_score.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def count(db: AsyncSession) -> int:
        """Count total predictions."""
        result = await db.execute(select(func.count(Prediction.id)))
        return result.scalar_one()
    
    @staticmethod
    async def update(
        db: AsyncSession, 
        prediction_id: int, 
        update_data: PredictionUpdate
    ) -> Optional[Prediction]:
        """Update a prediction."""
        prediction = await PredictionRepository.get_by_id(db, prediction_id)
        if not prediction:
            return None
        
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(prediction, field, value)
        
        await db.flush()
        await db.refresh(prediction)
        return prediction
    
    @staticmethod
    async def delete(db: AsyncSession, prediction_id: int) -> bool:
        """Delete a prediction."""
        prediction = await PredictionRepository.get_by_id(db, prediction_id)
        if not prediction:
            return False
        
        await db.delete(prediction)
        await db.flush()
        return True


__all__ = ["PredictionRepository"]