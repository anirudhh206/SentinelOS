"""
Prediction model - stores AI risk predictions.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Float, Integer, String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class Prediction(BaseModel):
    """
    Risk prediction model.
    
    Stores AI-generated disaster risk predictions with metadata.
    """
    
    __tablename__ = "predictions"
    
    # Location information
    location_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Risk assessment
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    confidence: Mapped[float] = mapped_column(Float, nullable=False)  # 0-1
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    
    # Prediction details
    disaster_type: Mapped[str] = mapped_column(String(50), nullable=False)  # flood, heatwave, etc.
    prediction_time: Mapped[datetime] = mapped_column(nullable=False)
    event_time_estimate: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    lead_time_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # AI explanation
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    data_sources: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string
    
    # Data quality indicators
    data_quality_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    missing_data_fields: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    alert_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Validation (post-event)
    validated: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    actual_outcome: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    def __repr__(self) -> str:
        return f"<Prediction(id={self.id}, location={self.location_name}, risk={self.risk_score})>"


__all__ = ["Prediction"]