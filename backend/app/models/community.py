"""
Community model - locations we monitor for disasters.
"""
from typing import Optional
from sqlalchemy import Float, String, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import BaseModel


class Community(BaseModel):
    """
    Community/Location model.
    Represents a location we actively monitor for disasters.
    """
    
    __tablename__ = "communities"
    
    # Identification
    location_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    
    # Geographic details
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Population info
    population: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Monitoring settings
    alert_threshold: Mapped[float] = mapped_column(Float, default=70.0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # BaseModel already provides: id, created_at, updated_at
    
    def __repr__(self) -> str:
        return f"<Community(id={self.id}, name={self.name})>"


__all__ = ["Community"]