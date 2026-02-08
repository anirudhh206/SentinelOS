"""
Pydantic schemas for Community API.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CommunityBase(BaseModel):
    """Base community schema."""
    location_id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=200)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    district: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)


class CommunityCreate(CommunityBase):
    """Schema for creating a community."""
    population: Optional[int] = None
    alert_threshold: float = Field(default=70.0, ge=0, le=100)


class CommunityUpdate(BaseModel):
    """Schema for updating a community."""
    name: Optional[str] = None
    population: Optional[int] = None
    is_active: Optional[bool] = None
    alert_threshold: Optional[float] = None


class CommunityResponse(CommunityBase):
    """Schema for community responses."""
    id: int
    population: Optional[int]
    alert_threshold: float
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


__all__ = ["CommunityCreate", "CommunityResponse", "CommunityUpdate"]