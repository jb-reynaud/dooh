"""
Test fixtures and factory functions for creating test data.
"""

from datetime import datetime
from models import User, UserRole, Dooh, Campaign


def create_user(db, **kwargs):
    """Create a test user with default or custom values."""
    defaults = {
        'pseudo': f'testuser_{datetime.now().timestamp()}',
        'email': f'test_{datetime.now().timestamp()}@example.com',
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
    if creator is None:
        creator = create_user(db)

    defaults = {
        'name': f'Test DOOH {datetime.now().timestamp()}',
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
    if creator is None:
        creator = create_user(db)

    defaults = {
        'asset_url': f'https://picsum.photos/1920/1080?random={int(datetime.now().timestamp())}',
        'duration': 30,
        'creator_id': creator.id
    }
    defaults.update(kwargs)

    campaign = Campaign(**defaults)
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign
