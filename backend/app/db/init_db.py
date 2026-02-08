"""
Database initialization utilities.
Creates tables and seeds initial data if needed.
"""
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.base import Base
from app.db.session import engine

logger = get_logger(__name__)


async def init_db() -> None:
    """
    Initialize database.
    Creates all tables defined in models.
    
    Note: In production, use Alembic migrations instead.
    This is mainly for development and testing.
    """
    try:
        async with engine.begin() as conn:
            # Create all tables
            await conn.run_sync(Base.metadata.create_all)
            logger.info("database_tables_created")
            
    except Exception as e:
        logger.error("database_initialization_failed", error=str(e))
        raise


async def seed_initial_data(db: AsyncSession) -> None:
    """
    Seed database with initial data.
    
    Args:
        db: Database session
    """
    # TODO: Add initial data seeding logic here
    # Example: Create default admin user, test communities, etc.
    pass


__all__ = ["init_db", "seed_initial_data"]