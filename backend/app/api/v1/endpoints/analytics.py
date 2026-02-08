"""
Analytics API endpoints.
Dashboard metrics and statistics.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.models.prediction import Prediction
from app.models.alert import Alert
from app.models.community import Community
from app.repositories.alert_repo import AlertRepository

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Get comprehensive dashboard statistics.
    
    Returns key metrics for the dashboard:
    - Total predictions
    - Active predictions
    - Alerts sent
    - Communities monitored
    - Success rates
    """
    
    # Count predictions
    total_predictions = await db.scalar(select(func.count(Prediction.id)))
    active_predictions = await db.scalar(
        select(func.count(Prediction.id)).where(Prediction.is_active == True)
    )
    high_risk = await db.scalar(
        select(func.count(Prediction.id)).where(Prediction.risk_score >= 70)
    )
    
    # Count alerts
    total_alerts = await db.scalar(select(func.count(Alert.id)))
    
    # Alert delivery stats
    alert_stats = await AlertRepository.get_delivery_stats(db)
    
    # Count communities
    total_communities = await db.scalar(select(func.count(Community.id)))
    active_communities = await db.scalar(
        select(func.count(Community.id)).where(Community.is_active == True)
    )
    
    # Calculate estimated impact
    estimated_people_protected = active_communities * 5000  # Rough estimate
    
    return {
        "predictions": {
            "total": total_predictions or 0,
            "active": active_predictions or 0,
            "high_risk": high_risk or 0
        },
        "alerts": {
            "total": total_alerts or 0,
            "sent": alert_stats.get("sent", 0),
            "delivered": alert_stats.get("delivered", 0),
            "failed": alert_stats.get("failed", 0),
            "success_rate": alert_stats.get("success_rate", 0)
        },
        "communities": {
            "total": total_communities or 0,
            "active": active_communities or 0
        },
        "impact": {
            "estimated_people_protected": estimated_people_protected,
            "estimated_lives_saved": int(high_risk * 0.1) if high_risk else 0,
            "estimated_damage_prevented_usd": (high_risk or 0) * 50000
        }
    }


@router.get("/system-health")
async def get_system_health(db: AsyncSession = Depends(get_db)):
    """Get system health metrics."""
    
    from app.services.scheduler_service import scheduler
    
    # Check scheduler status
    scheduler_running = scheduler.running if scheduler else False
    scheduled_jobs = len(scheduler.get_jobs()) if scheduler else 0
    
    # Database health
    try:
        await db.execute(select(1))
        db_healthy = True
    except:
        db_healthy = False
    
    return {
        "status": "healthy" if db_healthy and scheduler_running else "degraded",
        "database": "connected" if db_healthy else "disconnected",
        "scheduler": {
            "running": scheduler_running,
            "jobs": scheduled_jobs
        }
    }


__all__ = ["router"]