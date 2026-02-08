"""
Alert API endpoints.
Send alerts, view history, and track delivery status.
"""
from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.alert_repo import AlertRepository, AlertSuppressionRepository
from app.repositories.prediction_repo import PredictionRepository
from app.services.sms_service import sms_service
from app.services.ai_service import ai_service
from app.models.alert import Alert as AlertModel
from app.schemas.alert import (
    AlertCreate,
    AlertResponse,
    AlertUpdate,
    AlertSuppressionCreate,
    AlertSuppressionResponse,
)
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


class SendAlertRequest(BaseModel):
    """Request to send an alert."""
    
    prediction_id: Optional[int] = Field(None, description="Related prediction ID")
    location_id: str = Field(..., max_length=100)
    location_name: str = Field(..., max_length=200)
    recipient_phone: str = Field(..., description="Phone number with country code")
    recipient_type: str = Field(
        default="citizen",
        pattern="^(citizen|official|ngo)$"
    )
    message: Optional[str] = Field(None, description="Custom message (optional)")
    language: str = Field(default="en", max_length=10)


class BulkAlertRequest(BaseModel):
    """Request to send bulk alerts."""
    
    prediction_id: Optional[int] = None
    location_id: str
    location_name: str
    recipients: List[dict] = Field(..., description="List of {phone, type}")
    message: str
    language: str = "en"


@router.post("/send", response_model=AlertResponse, status_code=201)
async def send_alert(
    request: SendAlertRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Send a single SMS alert.
    
    Example request:
```json
    {
      "prediction_id": 1,
      "location_id": "PATNA_001",
      "location_name": "Patna District",
      "recipient_phone": "+919876543210",
      "recipient_type": "citizen",
      "language": "en"
    }
```
    """
    try:
        # Generate message if not provided
        if request.message:
            message = request.message
        elif request.prediction_id:
            # Get prediction details
            prediction = await PredictionRepository.get_by_id(db, request.prediction_id)
            if not prediction:
                raise HTTPException(status_code=404, detail="Prediction not found")
            
            # Generate appropriate message
            message = _generate_alert_message(
                prediction=prediction,
                recipient_type=request.recipient_type,
                language=request.language
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="Either message or prediction_id must be provided"
            )
        
        # Send SMS
        success = await sms_service.send_alert(
            phone_number=request.recipient_phone,
            message=message
        )
        
        # Create alert record in database
        alert = AlertModel(
            prediction_id=request.prediction_id,
            location_id=request.location_id,
            location_name=request.location_name,
            recipient_type=request.recipient_type,
            message=message,
            language=request.language,
            channel="sms",
            recipient_phone=request.recipient_phone,
            status="sent" if success else "failed",
            sent_at=datetime.utcnow() if success else None,
            error_message=None if success else "SMS delivery failed"
        )
        
        db.add(alert)
        await db.flush()
        await db.refresh(alert)

        logger.info(
            "alert_sent",
            alert_id=alert.id,
            location=request.location_name,
            status=alert.status
        )
        
        return alert
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("alert_send_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to send alert: {str(e)}")


@router.post("/send/bulk", response_model=dict, status_code=201)
async def send_bulk_alerts(
    request: BulkAlertRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Send alerts to multiple recipients.
    
    Example:
```json
    {
      "location_id": "PATNA_001",
      "location_name": "Patna District",
      "recipients": [
        {"phone": "+919876543210", "type": "citizen"},
        {"phone": "+919876543211", "type": "official"}
      ],
      "message": "Flood alert! Move to safe location."
    }
```
    """
    try:
        phone_numbers = [r["phone"] for r in request.recipients]
        
        # Send bulk SMS
        results = await sms_service.send_bulk_alerts(
            phone_numbers=phone_numbers,
            message=request.message
        )
        
        # Create alert records for each recipient
        alerts_created = []
        for recipient in request.recipients:
            phone = recipient["phone"]
            success = results.get(phone, False)
            
            alert = AlertModel(
                prediction_id=request.prediction_id,
                location_id=request.location_id,
                location_name=request.location_name,
                recipient_type=recipient.get("type", "citizen"),
                message=request.message,
                language=request.language,
                channel="sms",
                recipient_phone=phone,
                status="sent" if success else "failed",
                sent_at=datetime.utcnow() if success else None,
                error_message="SMS failed" if not success else None
            )
            
            db.add(alert)
            await db.flush()
            await db.refresh(alert)
            alerts_created.append(alert.id)
        
        success_count = sum(1 for v in results.values() if v)
        
        logger.info(
            "bulk_alerts_sent",
            total=len(phone_numbers),
            success=success_count,
            location=request.location_name
        )
        
        return {
            "total": len(phone_numbers),
            "sent": success_count,
            "failed": len(phone_numbers) - success_count,
            "alert_ids": alerts_created
        }
        
    except Exception as e:
        logger.error("bulk_alert_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Bulk alert failed: {str(e)}")


@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    location_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all alerts with optional filtering."""
    if location_id:
        alerts = await AlertRepository.get_by_location(db, location_id)
    else:
        alerts = await AlertRepository.get_all(db, skip=skip, limit=limit)
    
    return alerts


@router.get("/prediction/{prediction_id}", response_model=List[AlertResponse])
async def get_alerts_by_prediction(
    prediction_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get all alerts for a specific prediction."""
    alerts = await AlertRepository.get_by_prediction(db, prediction_id)
    return alerts


@router.get("/stats", response_model=dict)
async def get_alert_stats(db: AsyncSession = Depends(get_db)):
    """Get alert delivery statistics."""
    stats = await AlertRepository.get_delivery_stats(db)
    return stats


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific alert by ID."""
    alert = await AlertRepository.get_by_id(db, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: int,
    update_data: AlertUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an alert (e.g., mark as delivered, add response)."""
    alert = await AlertRepository.update(db, alert_id, update_data)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    logger.info("alert_updated", alert_id=alert_id)
    return alert


# ========== ALERT SUPPRESSION ENDPOINTS ("WHY NOT ALERT?" FEATURE) ==========

@router.post("/suppressions/auto", response_model=AlertSuppressionResponse, status_code=201)
async def auto_create_suppression(
    prediction_id: int = Query(..., description="Prediction ID to analyze"),
    db: AsyncSession = Depends(get_db)
):
    """
    🔍 WHY NOT ALERT? - Simple transparency feature
    """
    try:
        # Get the prediction
        prediction = await PredictionRepository.get_by_id(db, prediction_id)
        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")
        
        # Check if alert was already sent
        alerts = await AlertRepository.get_by_prediction(db, prediction_id)
        if len(alerts) > 0 and any(a.status == "sent" for a in alerts):
            raise HTTPException(
                status_code=400,
                detail="Alert was already sent for this prediction"
            )
        
        # Simple decision logic
        if prediction.risk_score < 40:
            reason = "risk_subsiding"
            explanation = f"Risk is LOW ({prediction.risk_score}/100). We only send alerts for HIGH (70+) or CRITICAL (90+) risks to prevent alert fatigue. Your safety is being monitored."
        elif prediction.risk_score < 70:
            reason = "alert_fatigue_prevention"
            explanation = f"Risk is MEDIUM ({prediction.risk_score}/100). To maintain public trust, we reserve SMS alerts for HIGH and CRITICAL situations only. We're monitoring closely and will alert if conditions worsen."
        else:
            reason = "below_threshold"
            explanation = f"Risk level is {prediction.risk_level}. Monitoring continues."
        
        # Create suppression log using repository
        suppression_data = AlertSuppressionCreate(
            prediction_id=prediction_id,
            location_id=prediction.location_id,
            location_name=prediction.location_name,
            risk_score_at_suppression=prediction.risk_score,
            confidence_at_suppression=prediction.confidence,
            suppression_reason=reason,
            explanation=explanation,
            decision_factors=f'{{"risk_score": {prediction.risk_score}, "risk_level": "{prediction.risk_level}"}}'
        )
        
        suppression = await AlertSuppressionRepository.create(db, suppression_data)
        
        logger.info("suppression_analyzed", prediction_id=prediction_id, reason=reason)
        
        return suppression
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("suppression_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/suppressions", response_model=AlertSuppressionResponse, status_code=201)
async def create_suppression(
    suppression: AlertSuppressionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Log a case where we decided NOT to send an alert."""
    db_suppression = await AlertSuppressionRepository.create(db, suppression)
    
    logger.info(
        "alert_suppression_logged",
        suppression_id=db_suppression.id,
        location=suppression.location_name,
        reason=suppression.suppression_reason
    )
    
    return db_suppression


@router.get("/suppressions", response_model=List[AlertSuppressionResponse])
async def get_suppressions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    location_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all alert suppressions (cases where we didn't alert)."""
    if location_id:
        suppressions = await AlertSuppressionRepository.get_by_location(db, location_id)
    else:
        suppressions = await AlertSuppressionRepository.get_all(db, skip=skip, limit=limit)
    
    return suppressions


# ========== HELPER FUNCTIONS ==========

def _generate_alert_message(prediction, recipient_type: str, language: str) -> str:
    """Generate alert message based on prediction and recipient type."""
    
    risk_level = prediction.risk_level
    location = prediction.location_name
    disaster_type = prediction.disaster_type
    lead_time = int(prediction.lead_time_hours) if prediction.lead_time_hours else 24
    
    if recipient_type == "citizen":
        if language == "hi":  # Hindi
            return (
                f"⚠️ {location} में {disaster_type} का खतरा!\n"
                f"जोखिम स्तर: {risk_level}\n"
                f"समय: {lead_time} घंटे\n"
                f"सुरक्षित स्थान पर जाएं।\n"
                f"- ClimateOS"
            )
        else:  # English
            return (
                f"⚠️ {risk_level} risk of {disaster_type} in {location}!\n"
                f"Estimated time: {lead_time} hours\n"
                f"Move to safe location immediately.\n"
                f"Stay safe - ClimateOS"
            )
    
    elif recipient_type == "official":
        return (
            f"DISASTER ALERT: {risk_level}\n"
            f"Location: {location}\n"
            f"Type: {disaster_type}\n"
            f"Lead time: {lead_time}h\n"
            f"Coordinate evacuation.\n"
            f"Dashboard: climateox.org"
        )
    
    elif recipient_type == "ngo":
        return (
            f"Response Needed: {location}\n"
            f"Risk: {risk_level} {disaster_type}\n"
            f"Time: {lead_time}h\n"
            f"Coordinate with officials.\n"
            f"ClimateOS Alert System"
        )
    
    return f"Alert: {risk_level} risk of {disaster_type} in {location}"


def _analyze_suppression_reason(prediction) -> tuple:
    """
    Determine why alert was not sent.
    
    Returns: (reason, explanation, decision_factors)
    """
    factors = {
        "risk_score": prediction.risk_score,
        "confidence": prediction.confidence,
        "risk_level": prediction.risk_level
    }
    
    # Reason 1: Very low risk
    if prediction.risk_score < 40:
        return (
            "risk_subsiding",
            f"Risk score of {prediction.risk_score}/100 is LOW. No immediate danger detected. We only alert for MEDIUM (40+), HIGH (70+), or CRITICAL (90+) risks to prevent alert fatigue.",
            factors
        )
    
    # Reason 2: Medium risk but below threshold
    if 40 <= prediction.risk_score < 70:
        return (
            "alert_fatigue_prevention",
            f"Risk score is {prediction.risk_score}/100 (MEDIUM). To prevent alert fatigue and maintain public trust, we reserve SMS alerts for HIGH (70+) and CRITICAL (90+) situations only. The situation is being monitored closely.",
            factors
        )
    
    # Reason 3: Low confidence
    if prediction.confidence < 0.6:
        return (
            "insufficient_confidence",
            f"Model confidence is only {prediction.confidence*100:.0f}%. We require 60%+ certainty before sending public alerts to avoid false alarms and maintain community trust.",
            factors
        )
    
    # Default
    return (
        "below_threshold",
        f"Risk assessment ({prediction.risk_score}/100, {prediction.risk_level}) does not meet alert criteria. Continuous monitoring is active.",
        factors
    )


__all__ = ["router"]