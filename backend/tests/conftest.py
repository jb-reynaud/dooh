"""
Pytest configuration and fixtures for testing.
"""

import pytest
from app import app as flask_app
from database import SessionLocal, engine
from models import Base


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    flask_app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",  # Use in-memory database for tests
    })

    # Create tables
    with flask_app.app_context():
        Base.metadata.create_all(bind=engine)

    yield flask_app

    # Cleanup
    with flask_app.app_context():
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()


@pytest.fixture
def db(app):
    """Database session for tests."""
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()
