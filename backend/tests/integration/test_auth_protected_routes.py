"""
Tests for authentication on protected routes - Refactored version.
"""

import pytest
import json
from models import User, UserRole, Dooh, Campaign
from auth import hash_password


@pytest.fixture
def test_user(db):
    """Create a test user."""
    user = User(
        pseudo='testuser',
        email='test@example.com',
        password_hash=hash_password('password123'),
        role=UserRole.USER
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_token(client, test_user):
    """Get authentication token for test user."""
    response = client.post('/api/v1/auth/login',
                           data=json.dumps({
                               'email': 'test@example.com',
                               'password': 'password123'
                           }),
                           content_type='application/json')
    return json.loads(response.data)['token']


@pytest.fixture
def test_dooh(db, test_user):
    """Create a test DOOH."""
    dooh = Dooh(
        name='Test Display',
        creator_id=test_user.id
    )
    db.add(dooh)
    db.commit()
    db.refresh(dooh)
    return dooh


@pytest.fixture
def test_campaign(db, test_user):
    """Create a test campaign."""
    campaign = Campaign(
        asset_url='https://example.com/test.jpg',
        duration=10,
        creator_id=test_user.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@pytest.mark.parametrize("method,endpoint,data", [
    ('POST', '/api/v1/users', {'pseudo': 'newuser', 'email': 'new@example.com', 'role': 'user'}),
    ('POST', '/api/v1/doohs', {'name': 'New Display', 'creator_id': 1}),
    ('POST', '/api/v1/campaigns', {'asset_url': 'https://test.jpg', 'duration': 10, 'creator_id': 1}),
])
def test_create_without_auth_returns_401(client, method, endpoint, data):
    """Test that POST requests without auth return 401."""
    response = client.open(endpoint, method=method, data=json.dumps(data), content_type='application/json')
    assert response.status_code == 401


@pytest.mark.parametrize("method,endpoint_factory,data", [
    ('PUT', lambda user_id: f'/api/v1/users/{user_id}', {'pseudo': 'updated'}),
    ('DELETE', lambda user_id: f'/api/v1/users/{user_id}', None),
])
def test_modify_user_without_auth_returns_401(client, test_user, method, endpoint_factory, data):
    """Test that PUT/DELETE user requests without auth return 401."""
    endpoint = endpoint_factory(test_user.id)
    kwargs = {'data': json.dumps(data), 'content_type': 'application/json'} if data else {}
    response = client.open(endpoint, method=method, **kwargs)
    assert response.status_code == 401


@pytest.mark.parametrize("method,endpoint_factory,data", [
    ('PUT', lambda dooh_id: f'/api/v1/doohs/{dooh_id}', {'name': 'Updated'}),
    ('DELETE', lambda dooh_id: f'/api/v1/doohs/{dooh_id}', None),
])
def test_modify_dooh_without_auth_returns_401(client, test_dooh, method, endpoint_factory, data):
    """Test that PUT/DELETE dooh requests without auth return 401."""
    endpoint = endpoint_factory(test_dooh.id)
    kwargs = {'data': json.dumps(data), 'content_type': 'application/json'} if data else {}
    response = client.open(endpoint, method=method, **kwargs)
    assert response.status_code == 401


@pytest.mark.parametrize("method,endpoint_factory,data", [
    ('PUT', lambda c_id: f'/api/v1/campaigns/{c_id}', {'duration': 20}),
    ('DELETE', lambda c_id: f'/api/v1/campaigns/{c_id}', None),
])
def test_modify_campaign_without_auth_returns_401(client, test_campaign, method, endpoint_factory, data):
    """Test that PUT/DELETE campaign requests without auth return 401."""
    endpoint = endpoint_factory(test_campaign.id)
    kwargs = {'data': json.dumps(data), 'content_type': 'application/json'} if data else {}
    response = client.open(endpoint, method=method, **kwargs)
    assert response.status_code == 401


def test_create_user_with_auth_succeeds(client, auth_token):
    """Test creating user with authentication."""
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    response = client.post('/api/v1/users',
                           data=json.dumps({
                               'pseudo': f'user_{unique_id}',
                               'email': f'user_{unique_id}@example.com',
                               'role': 'user'
                           }),
                           content_type='application/json',
                           headers={'Authorization': f'Bearer {auth_token}'})

    assert response.status_code == 201
    assert json.loads(response.data)['email'] == f'user_{unique_id}@example.com'


def test_create_dooh_with_auth_succeeds(client, auth_token, test_user):
    """Test creating DOOH with authentication."""
    response = client.post('/api/v1/doohs',
                           data=json.dumps({
                               'name': 'New Display',
                               'creator_id': test_user.id
                           }),
                           content_type='application/json',
                           headers={'Authorization': f'Bearer {auth_token}'})

    assert response.status_code == 201
    assert json.loads(response.data)['name'] == 'New Display'


def test_create_campaign_with_auth_succeeds(client, auth_token, test_user):
    """Test creating campaign with authentication."""
    response = client.post('/api/v1/campaigns',
                           data=json.dumps({
                               'asset_url': 'https://example.com/image.jpg',
                               'duration': 15,
                               'creator_id': test_user.id
                           }),
                           content_type='application/json',
                           headers={'Authorization': f'Bearer {auth_token}'})

    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['asset_url'] == 'https://example.com/image.jpg'
    assert data['duration'] == 15


@pytest.mark.parametrize("endpoint", [
    '/api/v1/users',
    '/api/v1/doohs',
    '/api/v1/campaigns',
])
def test_get_routes_are_public(client, endpoint, test_user, test_dooh, test_campaign):
    """Test that GET routes don't require authentication."""
    response = client.get(endpoint)
    assert response.status_code == 200


def test_get_dooh_campaigns_is_public(client, test_dooh):
    """Test that getting DOOH campaigns doesn't require auth."""
    response = client.get(f'/api/v1/doohs/{test_dooh.id}/campaigns')
    assert response.status_code == 200
