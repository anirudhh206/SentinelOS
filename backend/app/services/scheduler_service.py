"""
Background Scheduler Service.
Automatically generates predictions for all monitored communities.
"""
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.logging import get_logger
from app.db.session import AsyncSessionLocal
from app.repositories.community_repo import CommunityRepository
from app.services.prediction_service import prediction_service

logger = get_logger(__name__)

scheduler = AsyncIOScheduler()


async def generate_predictions_for_all_communities():
    """
    Background job: Generate predictions for all active communities.
    Runs every hour.
    """
    logger.info("background_job_started", job="generate_predictions")
    
    async with AsyncSessionLocal() as db:
        try:
            # Get all active communities
            communities = await CommunityRepository.get_active(db)
            
            logger.info(
                "processing_communities",
                count=len(communities)
            )
            
            predictions_created = 0
            
            for community in communities:
                try:
                    # Generate intelligent prediction
                    prediction = await prediction_service.create_intelligent_prediction(
                        db=db,
                        location_id=community.location_id,
                        location_name=community.name,
                        latitude=community.latitude,
                        longitude=community.longitude,
                        disaster_type="flood"  # Can be made dynamic
                    )
                    
                    predictions_created += 1
                    
                    # Check if alert should be sent
                    if prediction.risk_score >= community.alert_threshold:
                        logger.info(
                            "high_risk_detected",
                            location=community.name,
                            risk_score=prediction.risk_score,
                            threshold=community.alert_threshold
                        )
                        # Alert sending logic would go here
                        # (We already have the alert endpoints for manual triggering)
                    
                except Exception as e:
                    logger.error(
                        "prediction_generation_failed",
                        location=community.name,
                        error=str(e)
                    )
                    continue
            
            await db.commit()
            
            logger.info(
                "background_job_completed",
                job="generate_predictions",
                predictions_created=predictions_created
            )
            
        except Exception as e:
            logger.error("background_job_failed", error=str(e))
            await db.rollback()


async def check_prediction_accuracy():
    """
    Background job: Check accuracy of past predictions.
    Runs daily.
    """
    logger.info("background_job_started", job="check_accuracy")
    
    async with AsyncSessionLocal() as db:
        try:
            # Logic to validate past predictions
            # Compare predictions vs actual outcomes
            # Update accuracy metrics
            
            logger.info("accuracy_check_completed")
            
        except Exception as e:
            logger.error("accuracy_check_failed", error=str(e))


def start_scheduler():
    """Start the background scheduler."""
    
    # Job 1: Generate predictions every hour
    scheduler.add_job(
        generate_predictions_for_all_communities,
        trigger=IntervalTrigger(hours=1),
        id="generate_predictions",
        name="Generate predictions for all communities",
        replace_existing=True
    )
    
    # Job 2: Check accuracy daily at midnight
    scheduler.add_job(
        check_prediction_accuracy,
        trigger=IntervalTrigger(hours=24),
        id="check_accuracy",
        name="Validate prediction accuracy",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("scheduler_started", jobs=len(scheduler.get_jobs()))


def stop_scheduler():
    """Stop the background scheduler."""
    scheduler.shutdown()
    logger.info("scheduler_stopped")


__all__ = ["start_scheduler", "stop_scheduler", "scheduler"]