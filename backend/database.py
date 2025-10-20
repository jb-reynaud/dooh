"""
Database configuration and session management.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import Config

# Global variables for engine and session factory
_engine = None
_SessionLocal = None


def configure_db(database_uri=None):
    """
    Configure database engine and session factory.

    Args:
        database_uri: Optional database URI. If not provided, uses Config.SQLALCHEMY_DATABASE_URI
    """
    global _engine, _SessionLocal

    uri = database_uri or Config.SQLALCHEMY_DATABASE_URI
    _engine = create_engine(uri)
    _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)

    return _engine


def get_engine():
    """Get the database engine, initializing if necessary."""
    global _engine
    if _engine is None:
        configure_db()
    return _engine


def get_session_factory():
    """Get the session factory, initializing if necessary."""
    global _SessionLocal
    if _SessionLocal is None:
        configure_db()
    return _SessionLocal


# Backward compatibility wrapper class that delays initialization
class _SessionLocalProxy:
    """Proxy class that acts like SessionLocal but gets the actual factory lazily."""
    def __call__(self, *args, **kwargs):
        factory = get_session_factory()
        return factory(*args, **kwargs)


# Create proxy instances for backward compatibility
engine = None  # Will be set on initialization
SessionLocal = _SessionLocalProxy()  # Proxy that always works


def get_db():
    """
    Get database session.

    Usage in routes:
        db = get_db()
        try:
            # use db
        finally:
            db.close()
    """
    session_factory = get_session_factory()
    db = session_factory()
    try:
        return db
    finally:
        db.close()


def init_db():
    """Initialize database by creating all tables"""
    from models import Base
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


# Initialize database on import (unless in testing mode)
if not os.getenv('TESTING'):
    engine = configure_db()
    SessionLocal = get_session_factory()
