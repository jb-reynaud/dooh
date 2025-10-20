"""
Pytest configuration and fixtures for testing.
"""

import os
import pytest

# Set TESTING environment variable before any imports
os.environ['TESTING'] = '1'

from app import app as flask_app
from database import configure_db, get_session_factory
from models import Base


@pytest.fixture(scope='function')
def app():
    """Create and configure a new app instance for each test."""
    # Configure test database (SQLite in-memory)
    test_engine = configure_db("sqlite:///:memory:")

    # Configure Flask app
    flask_app.config.update({
        "TESTING": True,
    })

    # Create tables
    Base.metadata.create_all(bind=test_engine)

    yield flask_app

    # Cleanup - drop all tables
    Base.metadata.drop_all(bind=test_engine)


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
    """Database session for tests with transaction rollback."""
    from database import get_engine

    engine = get_engine()
    connection = engine.connect()
    transaction = connection.begin()

    # Create session bound to this connection
    SessionFactory = get_session_factory()
    session = SessionFactory(bind=connection)

    yield session

    # Rollback transaction and close connection
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def auth_headers(client, db):
    """Get authentication headers for testing protected routes."""
    import json
    import uuid
    from models import User, UserRole
    from auth import hash_password

    # Create test user with password using unique ID
    unique_id = str(uuid.uuid4())[:8]
    email = f'testauth_{unique_id}@example.com'
    user = User(
        pseudo=f'testauth_{unique_id}',
        email=email,
        password_hash=hash_password('password123'),
        role=UserRole.USER
    )
    db.add(user)
    db.commit()

    # Login to get token
    response = client.post('/api/v1/auth/login',
                           data=json.dumps({
                               'email': email,
                               'password': 'password123'
                           }),
                           content_type='application/json')
    token = json.loads(response.data)['token']

    return {'Authorization': f'Bearer {token}'}
