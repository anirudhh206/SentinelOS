"""
Pydantic schemas for Prediction API.
These define the shape of data in API requests/responses.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class PredictionBase(BaseModel):
    """Base prediction schema with common fields."""
    
    location_id: str = Field(..., max_length=100)
    location_name: str = Field(..., max_length=200)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    disaster_type: str = Field(..., max_length=50)


class PredictionCreate(PredictionBase):
    """Schema for creating a new prediction."""
    
    risk_score: float = Field(..., ge=0, le=100)
    confidence: float = Field(..., ge=0, le=1)
    risk_level: str = Field(..., pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    prediction_time: datetime
    event_time_estimate: Optional[datetime] = None
    lead_time_hours: Optional[float] = None
    explanation: Optional[str] = None
    data_sources: Optional[str] = None
    data_quality_score: Optional[float] = Field(None, ge=0, le=1)
    missing_data_fields: Optional[str] = None


class PredictionUpdate(BaseModel):
    """Schema for updating a prediction."""
    
    is_active: Optional[bool] = None
    alert_sent: Optional[bool] = None
    validated: Optional[bool] = None
    actual_outcome: Optional[str] = None


class PredictionResponse(PredictionBase):
    """Schema for prediction responses."""
    
    id: int
    risk_score: float
    confidence: float
    risk_level: str
    prediction_time: datetime
    event_time_estimate: Optional[datetime] = None
    lead_time_hours: Optional[float] = None
    explanation: Optional[str] = None
    data_quality_score: Optional[float] = None
    is_active: bool
    alert_sent: bool
    validated: Optional[bool] = None
    actual_outcome: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class PredictionList(BaseModel):
    """Schema for paginated prediction list."""
    
    predictions: list[PredictionResponse]
    total: int
    page: int
    page_size: int


__all__ = [
    "PredictionBase",
    "PredictionCreate",
    "PredictionUpdate",
    "PredictionResponse",
    "PredictionList",
]