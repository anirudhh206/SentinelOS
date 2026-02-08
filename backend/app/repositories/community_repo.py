"""
Community repository - data access layer.
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.community import Community
from app.schemas.community import CommunityCreate, CommunityUpdate


class CommunityRepository:
    
    @staticmethod
    async def get_by_id(db: AsyncSession, community_id: int) -> Optional[Community]:
        result = await db.execute(select(Community).where(Community.id == community_id))
        return result.scalars().first()

    @staticmethod
    async def get_by_location_id(db: AsyncSession, location_id: str) -> Optional[Community]:
        result = await db.execute(select(Community).where(Community.location_id == location_id))
        return result.scalars().first()

    @staticmethod
    async def get_all(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Community]:
        result = await db.execute(select(Community).offset(skip).limit(limit))
        return list(result.scalars().all())

    @staticmethod
    async def get_active(db: AsyncSession) -> List[Community]:
        result = await db.execute(select(Community).where(Community.is_active == True))
        return list(result.scalars().all())

    @staticmethod
    async def create(db: AsyncSession, community_in: CommunityCreate) -> Community:
        db_community = Community(**community_in.model_dump())
        db.add(db_community)
        await db.flush()  # Changed from commit to flush
        await db.refresh(db_community)
        return db_community

    @staticmethod
    async def update(db: AsyncSession, community_id: int, update_data: CommunityUpdate) -> Optional[Community]:
        community = await CommunityRepository.get_by_id(db, community_id)
        if not community:
            return None
        
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(community, field, value)
        
        await db.flush()  # Changed from commit to flush
        await db.refresh(community)
        return community

    @staticmethod
    async def delete(db: AsyncSession, community_id: int) -> bool:
        community = await CommunityRepository.get_by_id(db, community_id)
        if not community:
            return False
        
        await db.delete(community)
        await db.flush()  # Changed from commit to flush
        return True


__all__ = ["CommunityRepository"]