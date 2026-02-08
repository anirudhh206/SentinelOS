"""
API dependencies.
Common dependencies used across endpoints.
"""
from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get database session dependency.
    This is an alias for get_db for clearer naming in endpoints.
    """
    async for session in get_db():
        yield session


__all__ = ["get_db_session"]