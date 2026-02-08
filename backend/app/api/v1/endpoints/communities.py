"""
Community API endpoints.
Manage locations we monitor for disasters.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.community_repo import CommunityRepository
from app.schemas.community import (
    CommunityCreate,
    CommunityResponse,
    CommunityUpdate,
)
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/", response_model=CommunityResponse, status_code=201)
async def create_community(
    community: CommunityCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new community for monitoring.
    
    Example:
```json
    {
      "location_id": "PATNA_001",
      "name": "Patna District",
      "latitude": 25.5941,
      "longitude": 85.1376,
      "district": "Patna",
      "state": "Bihar",
      "population": 5838465,
      "alert_threshold": 70.0
    }
```
    """
    # Check if location_id already exists
    existing = await CommunityRepository.get_by_location_id(db, community.location_id)
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Community with location_id '{community.location_id}' already exists"
        )
    
    db_community = await CommunityRepository.create(db, community)
    
    logger.info(
        "community_registered",
        community_id=db_community.id,
        location=db_community.name
    )
    
    return db_community


@router.get("/", response_model=List[CommunityResponse])
async def get_communities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    active_only: bool = Query(False, description="Only return active communities"),
    db: AsyncSession = Depends(get_db)
):
    """Get all communities with pagination."""
    if active_only:
        communities = await CommunityRepository.get_active(db)
    else:
        communities = await CommunityRepository.get_all(db, skip=skip, limit=limit)
    
    return communities


@router.get("/{community_id}", response_model=CommunityResponse)
async def get_community(
    community_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific community by ID."""
    community = await CommunityRepository.get_by_id(db, community_id)
    if not community:
        raise HTTPException(status_code=404, detail="Community not found")
    return community


@router.get("/location/{location_id}", response_model=CommunityResponse)
async def get_community_by_location(
    location_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get a community by location_id."""
    community = await CommunityRepository.get_by_location_id(db, location_id)
    if not community:
        raise HTTPException(status_code=404, detail="Community not found")
    return community


@router.patch("/{community_id}", response_model=CommunityResponse)
async def update_community(
    community_id: int,
    update_data: CommunityUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a community."""
    community = await CommunityRepository.update(db, community_id, update_data)
    if not community:
        raise HTTPException(status_code=404, detail="Community not found")
    
    logger.info("community_updated", community_id=community_id)
    return community


@router.delete("/{community_id}", status_code=204)
async def delete_community(
    community_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a community."""
    deleted = await CommunityRepository.delete(db, community_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Community not found")
    
    logger.info("community_deleted", community_id=community_id)
    return None


__all__ = ["router"]