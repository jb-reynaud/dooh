"""
Database configuration and session management.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import Config

# Create database engine
engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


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
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()


def init_db():
    """Initialize database by creating all tables"""
    from models import Base
    Base.metadata.create_all(bind=engine)
