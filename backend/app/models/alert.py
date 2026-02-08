"""
Alert model - stores sent alerts and their delivery status.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Float, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Alert(BaseModel):
    """
    Alert model - tracks all alerts sent to communities.
    """
    
    __tablename__ = "alerts"
    
    # Link to prediction
    prediction_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("predictions.id"),
        nullable=True
    )
    
    # Recipient information
    location_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    recipient_type: Mapped[str] = mapped_column(String(50), nullable=False)  # citizen, official, ngo
    
    # Alert content
    message: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    
    # Channel information
    channel: Mapped[str] = mapped_column(String(20), nullable=False)  # sms, email, whatsapp
    recipient_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    recipient_email: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # Delivery status
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False
    )  # pending, sent, delivered, failed
    sent_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    
    # Response tracking
    user_responded: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    response_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    response_time: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    
    # Metadata
    provider_message_id: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    def __repr__(self) -> str:
        return f"<Alert(id={self.id}, location={self.location_name}, status={self.status})>"


class AlertSuppression(BaseModel):
    """
    Alert Suppression model - logs when we decided NOT to send an alert.
    This is the "Why NOT an alert" feature.
    """
    
    __tablename__ = "alert_suppressions"
    
    # Location and prediction info
    location_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    prediction_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("predictions.id"),
        nullable=True
    )
    
    # Risk metrics at time of suppression
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Suppression reason
    suppression_reason: Mapped[str] = mapped_column(String(100), nullable=False)
    # Reasons: risk_subsiding, false_positive_pattern, alert_fatigue_prevention,
    #          stabilization_event, insufficient_confidence
    
    # Detailed explanation
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Decision factors (JSON string)
    decision_factors: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Actions taken instead of alerting
    actions_taken: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # e.g., "elevated_monitoring", "officials_notified_low_priority"
    
    # Post-validation
    was_correct_decision: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    actual_outcome: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    def __repr__(self) -> str:
        return f"<AlertSuppression(id={self.id}, location={self.location_name}, reason={self.suppression_reason})>"


__all__ = ["Alert", "AlertSuppression"]