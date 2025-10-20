"""
Tests for authentication on protected routes.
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


class TestProtectedUserRoutes:
    """Test authentication on user routes."""

    def test_create_user_without_auth(self, client):
        """Test creating user without authentication."""
        response = client.post('/api/v1/users',
                               data=json.dumps({
                                   'pseudo': 'newuser',
                                   'email': 'new@example.com',
                                   'role': 'user'
                               }),
                               content_type='application/json')

        assert response.status_code == 401

    def test_create_user_with_auth(self, client, auth_token):
        """Test creating user with authentication."""
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        unique_email = f'newuser_{unique_id}@example.com'
        response = client.post('/api/v1/users',
                               data=json.dumps({
                                   'pseudo': f'newuser_{unique_id}',
                                   'email': unique_email,
                                   'role': 'user'
                               }),
                               content_type='application/json',
                               headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['email'] == unique_email

    def test_update_user_without_auth(self, client, test_user):
        """Test updating user without authentication."""
        response = client.put(f'/api/v1/users/{test_user.id}',
                              data=json.dumps({
                                  'pseudo': 'updateduser'
                              }),
                              content_type='application/json')

        assert response.status_code == 401

    def test_update_user_with_auth(self, client, auth_token, test_user):
        """Test updating user with authentication."""
        response = client.put(f'/api/v1/users/{test_user.id}',
                              data=json.dumps({
                                  'pseudo': 'updateduser'
                              }),
                              content_type='application/json',
                              headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['pseudo'] == 'updateduser'

    def test_delete_user_without_auth(self, client, test_user):
        """Test deleting user without authentication."""
        response = client.delete(f'/api/v1/users/{test_user.id}')

        assert response.status_code == 401

    def test_delete_user_with_auth(self, client, auth_token, db):
        """Test deleting user with authentication."""
        # Create a user to delete
        user_to_delete = User(
            pseudo='deleteme',
            email='delete@example.com',
            password_hash=hash_password('password'),
            role=UserRole.USER
        )
        db.add(user_to_delete)
        db.commit()
        db.refresh(user_to_delete)

        response = client.delete(f'/api/v1/users/{user_to_delete.id}',
                                 headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'deleted successfully' in data['message']


class TestProtectedDoohRoutes:
    """Test authentication on DOOH routes."""

    def test_create_dooh_without_auth(self, client, test_user):
        """Test creating DOOH without authentication."""
        response = client.post('/api/v1/doohs',
                               data=json.dumps({
                                   'name': 'New Display',
                                   'creator_id': test_user.id
                               }),
                               content_type='application/json')

        assert response.status_code == 401

    def test_create_dooh_with_auth(self, client, auth_token, test_user):
        """Test creating DOOH with authentication."""
        response = client.post('/api/v1/doohs',
                               data=json.dumps({
                                   'name': 'New Display',
                                   'creator_id': test_user.id
                               }),
                               content_type='application/json',
                               headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['name'] == 'New Display'

    def test_update_dooh_without_auth(self, client, test_dooh):
        """Test updating DOOH without authentication."""
        response = client.put(f'/api/v1/doohs/{test_dooh.id}',
                              data=json.dumps({
                                  'name': 'Updated Display'
                              }),
                              content_type='application/json')

        assert response.status_code == 401

    def test_update_dooh_with_auth(self, client, auth_token, test_dooh):
        """Test updating DOOH with authentication."""
        response = client.put(f'/api/v1/doohs/{test_dooh.id}',
                              data=json.dumps({
                                  'name': 'Updated Display'
                              }),
                              content_type='application/json',
                              headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == 'Updated Display'

    def test_delete_dooh_without_auth(self, client, test_dooh):
        """Test deleting DOOH without authentication."""
        response = client.delete(f'/api/v1/doohs/{test_dooh.id}')

        assert response.status_code == 401

    def test_delete_dooh_with_auth(self, client, auth_token, test_dooh):
        """Test deleting DOOH with authentication."""
        response = client.delete(f'/api/v1/doohs/{test_dooh.id}',
                                 headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200


class TestProtectedCampaignRoutes:
    """Test authentication on campaign routes."""

    def test_create_campaign_without_auth(self, client, test_user):
        """Test creating campaign without authentication."""
        response = client.post('/api/v1/campaigns',
                               data=json.dumps({
                                   'asset_url': 'https://example.com/image.jpg',
                                   'duration': 15,
                                   'creator_id': test_user.id
                               }),
                               content_type='application/json')

        assert response.status_code == 401

    def test_create_campaign_with_auth(self, client, auth_token, test_user):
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

    def test_update_campaign_without_auth(self, client, test_campaign):
        """Test updating campaign without authentication."""
        response = client.put(f'/api/v1/campaigns/{test_campaign.id}',
                              data=json.dumps({
                                  'duration': 20
                              }),
                              content_type='application/json')

        assert response.status_code == 401

    def test_update_campaign_with_auth(self, client, auth_token, test_campaign):
        """Test updating campaign with authentication."""
        response = client.put(f'/api/v1/campaigns/{test_campaign.id}',
                              data=json.dumps({
                                  'duration': 20
                              }),
                              content_type='application/json',
                              headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['duration'] == 20

    def test_delete_campaign_without_auth(self, client, test_campaign):
        """Test deleting campaign without authentication."""
        response = client.delete(f'/api/v1/campaigns/{test_campaign.id}')

        assert response.status_code == 401

    def test_delete_campaign_with_auth(self, client, auth_token, test_campaign):
        """Test deleting campaign with authentication."""
        response = client.delete(f'/api/v1/campaigns/{test_campaign.id}',
                                 headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200


class TestProtectedCampaignDoohAssociations:
    """Test authentication on campaign-dooh association routes."""

    def test_add_dooh_to_campaign_without_auth(self, client, test_campaign, test_dooh):
        """Test adding DOOH to campaign without authentication."""
        response = client.post(f'/api/v1/campaigns/{test_campaign.id}/doohs/{test_dooh.id}',
                               data=json.dumps({'order': 0}),
                               content_type='application/json')

        assert response.status_code == 401

    def test_add_dooh_to_campaign_with_auth(self, client, auth_token, test_campaign, test_dooh):
        """Test adding DOOH to campaign with authentication."""
        response = client.post(f'/api/v1/campaigns/{test_campaign.id}/doohs/{test_dooh.id}',
                               data=json.dumps({'order': 0}),
                               content_type='application/json',
                               headers={'Authorization': f'Bearer {auth_token}'})

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'associated' in data['message']

    def test_update_campaign_dooh_order_without_auth(self, client, test_campaign, test_dooh, db):
        """Test updating order without authentication."""
        # First associate them
        test_campaign.doohs.append(test_dooh)
        db.commit()

        response = client.put(f'/api/v1/campaigns/{test_campaign.id}/doohs/{test_dooh.id}',
                              data=json.dumps({'order': 5}),
                              content_type='application/json')

        assert response.status_code == 401

    def test_remove_dooh_from_campaign_without_auth(self, client, test_campaign, test_dooh, db):
        """Test removing DOOH from campaign without authentication."""
        # First associate them
        test_campaign.doohs.append(test_dooh)
        db.commit()

        response = client.delete(f'/api/v1/campaigns/{test_campaign.id}/doohs/{test_dooh.id}')

        assert response.status_code == 401


class TestPublicRoutes:
    """Test that GET routes remain public."""

    def test_get_users_without_auth(self, client, test_user):
        """Test getting users list without authentication."""
        response = client.get('/api/v1/users')

        assert response.status_code == 200

    def test_get_doohs_without_auth(self, client, test_dooh):
        """Test getting DOOHs list without authentication."""
        response = client.get('/api/v1/doohs')

        assert response.status_code == 200

    def test_get_campaigns_without_auth(self, client, test_campaign):
        """Test getting campaigns list without authentication."""
        response = client.get('/api/v1/campaigns')

        assert response.status_code == 200

    def test_get_dooh_campaigns_without_auth(self, client, test_dooh):
        """Test getting DOOH campaigns without authentication."""
        response = client.get(f'/api/v1/doohs/{test_dooh.id}/campaigns')

        assert response.status_code == 200
