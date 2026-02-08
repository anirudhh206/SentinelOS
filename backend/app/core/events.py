"""
Application startup and shutdown event handlers.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.logging import configure_logging, get_logger
from app.db.session import engine
from app.db.init_db import init_db
from app.services.scheduler_service import start_scheduler, stop_scheduler

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("application_starting", version=app.version)
    
    configure_logging()
    logger.info("logging_configured")
    
    # Initialize database
    try:
        await init_db()
        logger.info("database_initialized")
    except Exception as e:
        logger.error("database_initialization_failed", error=str(e))
        raise
    
    # Start background scheduler
    try:
        start_scheduler()
        logger.info("background_scheduler_started")
    except Exception as e:
        logger.error("scheduler_start_failed", error=str(e))
    
    logger.info("application_started")
    
    yield
    
    # Shutdown
    logger.info("application_shutting_down")
    
    # Stop scheduler
    try:
        stop_scheduler()
        logger.info("scheduler_stopped")
    except Exception as e:
        logger.error("scheduler_stop_failed", error=str(e))
    
    # Close database connections
    await engine.dispose()
    logger.info("database_connections_closed")
    
    logger.info("application_shutdown_complete")


__all__ = ["lifespan"]