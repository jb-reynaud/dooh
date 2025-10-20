"""
Test fixtures and factory functions for creating test data.
"""

from datetime import datetime
from models import User, UserRole, Dooh, Campaign
from auth import hash_password


def create_user(db, **kwargs):
    """Create a test user with default or custom values."""
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    defaults = {
        'pseudo': f'testuser_{unique_id}',
        'email': f'test_{unique_id}@example.com',
        'password_hash': hash_password('password123'),
        'role': UserRole.USER,
        'last_connexion_date': None
    }
    defaults.update(kwargs)

    user = User(**defaults)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_admin(db, **kwargs):
    """Create a test admin user."""
    kwargs['role'] = UserRole.ADMIN
    return create_user(db, **kwargs)


def create_dooh(db, creator=None, **kwargs):
    """Create a test DOOH display."""
    import uuid
    if creator is None:
        creator = create_user(db)

    defaults = {
        'name': f'Test DOOH {str(uuid.uuid4())[:8]}',
        'creator_id': creator.id
    }
    defaults.update(kwargs)

    dooh = Dooh(**defaults)
    db.add(dooh)
    db.commit()
    db.refresh(dooh)
    return dooh


def create_campaign(db, creator=None, **kwargs):
    """Create a test campaign."""
    import uuid
    if creator is None:
        creator = create_user(db)

    defaults = {
        'asset_url': f'https://picsum.photos/1920/1080?random={str(uuid.uuid4())[:8]}',
        'duration': 30,
        'creator_id': creator.id
    }
    defaults.update(kwargs)

    campaign = Campaign(**defaults)
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign
