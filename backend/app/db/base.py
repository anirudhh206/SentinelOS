"""
SQLAlchemy declarative base and imports.
All models import from here to ensure they're registered.
"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


# Import all models here for Alembic to detect them
from app.models.prediction import Prediction  # noqa: E402, F401
from app.models.alert import Alert, AlertSuppression  # noqa: E402, F401
from app.models.community import Community  # noqa: E402, F401

__all__ = ["Base"]