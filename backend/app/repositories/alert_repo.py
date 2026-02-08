"""
Alert repository - data access layer for alerts.
"""
from typing import Optional, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert, AlertSuppression
from app.schemas.alert import AlertCreate, AlertUpdate, AlertSuppressionCreate


class AlertRepository:
    """Repository for Alert operations."""
    
    @staticmethod
    async def create(db: AsyncSession, alert: AlertCreate) -> Alert:
        """Create a new alert."""
        db_alert = Alert(**alert.model_dump())
        db.add(db_alert)
        await db.flush()
        await db.refresh(db_alert)
        return db_alert
    
    @staticmethod
    async def get_by_id(db: AsyncSession, alert_id: int) -> Optional[Alert]:
        """Get alert by ID."""
        result = await db.execute(select(Alert).where(Alert.id == alert_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[Alert]:
        """Get all alerts with pagination."""
        result = await db.execute(
            select(Alert)
            .order_by(Alert.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_by_prediction(db: AsyncSession, prediction_id: int) -> List[Alert]:
        """Get all alerts for a prediction."""
        result = await db.execute(
            select(Alert)
            .where(Alert.prediction_id == prediction_id)
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_by_location(db: AsyncSession, location_id: str) -> List[Alert]:
        """Get all alerts for a location."""
        result = await db.execute(
            select(Alert)
            .where(Alert.location_id == location_id)
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_recent_by_location(
        db: AsyncSession,
        location_id: str,
        hours: int = 24
    ) -> List[Alert]:
        """Get recent alerts for a location."""
        from datetime import datetime, timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        result = await db.execute(
            select(Alert)
            .where(Alert.location_id == location_id)
            .where(Alert.created_at >= cutoff)
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def update(
        db: AsyncSession,
        alert_id: int,
        update_data: AlertUpdate
    ) -> Optional[Alert]:
        """Update an alert."""
        alert = await AlertRepository.get_by_id(db, alert_id)
        if not alert:
            return None
        
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(alert, field, value)
        
        await db.flush()
        await db.refresh(alert)
        return alert
    
    @staticmethod
    async def count(db: AsyncSession) -> int:
        """Count total alerts."""
        result = await db.execute(select(func.count(Alert.id)))
        return result.scalar_one()
    
    @staticmethod
    async def get_delivery_stats(db: AsyncSession) -> dict:
        """Get alert delivery statistics."""
        total = await AlertRepository.count(db)
        
        sent_result = await db.execute(
            select(func.count(Alert.id)).where(Alert.status == "sent")
        )
        sent = sent_result.scalar_one()
        
        delivered_result = await db.execute(
            select(func.count(Alert.id)).where(Alert.status == "delivered")
        )
        delivered = delivered_result.scalar_one()
        
        failed_result = await db.execute(
            select(func.count(Alert.id)).where(Alert.status == "failed")
        )
        failed = failed_result.scalar_one()
        
        return {
            "total": total,
            "sent": sent,
            "delivered": delivered,
            "failed": failed,
            "success_rate": (delivered / total * 100) if total > 0 else 0
        }


class AlertSuppressionRepository:
    """Repository for AlertSuppression operations."""
    
    @staticmethod
    async def create(
        db: AsyncSession,
        suppression: AlertSuppressionCreate
    ) -> AlertSuppression:
        """Create a new suppression log."""
        db_suppression = AlertSuppression(**suppression.model_dump())
        db.add(db_suppression)
        await db.flush()
        await db.refresh(db_suppression)
        return db_suppression
    
    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        suppression_id: int
    ) -> Optional[AlertSuppression]:
        """Get suppression by ID."""
        result = await db.execute(
            select(AlertSuppression).where(AlertSuppression.id == suppression_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[AlertSuppression]:
        """Get all suppressions with pagination."""
        result = await db.execute(
            select(AlertSuppression)
            .order_by(AlertSuppression.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_by_location(
        db: AsyncSession,
        location_id: str
    ) -> List[AlertSuppression]:
        """Get suppressions for a location."""
        result = await db.execute(
            select(AlertSuppression)
            .where(AlertSuppression.location_id == location_id)
            .order_by(AlertSuppression.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_by_reason(
        db: AsyncSession,
        reason: str
    ) -> List[AlertSuppression]:
        """Get suppressions by reason."""
        result = await db.execute(
            select(AlertSuppression)
            .where(AlertSuppression.suppression_reason == reason)
            .order_by(AlertSuppression.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def count(db: AsyncSession) -> int:
        """Count total suppressions."""
        result = await db.execute(select(func.count(AlertSuppression.id)))
        return result.scalar_one()


__all__ = ["AlertRepository", "AlertSuppressionRepository"]