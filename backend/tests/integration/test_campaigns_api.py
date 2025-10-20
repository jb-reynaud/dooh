"""
Integration tests for Campaigns API.
"""

import pytest
from tests.fixtures import create_user, create_dooh, create_campaign


def test_get_campaigns_empty(client, db):
    """Test GET /api/v1/campaigns with no campaigns"""
    response = client.get('/api/v1/campaigns')
    assert response.status_code == 200
    assert response.json == []


def test_get_campaigns_list(client, db):
    """Test GET /api/v1/campaigns returns all campaigns"""
    user = create_user(db)
    campaign1 = create_campaign(db, creator=user, asset_url='https://picsum.photos/1920/1080?random=1')
    campaign2 = create_campaign(db, creator=user, asset_url='https://picsum.photos/1920/1080?random=2')

    response = client.get('/api/v1/campaigns')
    assert response.status_code == 200
    assert len(response.json) == 2


def test_get_campaigns_filter_by_creator(client, db):
    """Test GET /api/v1/campaigns?creator_id={id} filters correctly"""
    user1 = create_user(db, pseudo='user1', email='user1@test.com')
    user2 = create_user(db, pseudo='user2', email='user2@test.com')

    campaign1 = create_campaign(db, creator=user1)
    campaign2 = create_campaign(db, creator=user2)

    response = client.get(f'/api/v1/campaigns?creator_id={user1.id}')
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]['creator_id'] == user1.id


def test_create_campaign_success(client, db, auth_headers):
    """Test POST /api/v1/campaigns creates a campaign"""
    user = create_user(db)

    data = {
        'asset_url': 'https://picsum.photos/1920/1080?random=10',
        'duration': 30,
        'creator_id': user.id
    }

    response = client.post('/api/v1/campaigns', json=data, headers=auth_headers)
    assert response.status_code == 201
    assert response.json['asset_url'] == data['asset_url']
    assert response.json['duration'] == 30
    assert response.json['creator_id'] == user.id
    assert 'id' in response.json


def test_create_campaign_without_duration(client, db, auth_headers):
    """Test POST /api/v1/campaigns with no duration (nullable)"""
    user = create_user(db)

    data = {
        'asset_url': 'https://picsum.photos/1920/1080?random=11',
        'creator_id': user.id
    }

    response = client.post('/api/v1/campaigns', json=data, headers=auth_headers)
    assert response.status_code == 201
    assert response.json['duration'] is None


def test_create_campaign_missing_field(client, db, auth_headers):
    """Test POST /api/v1/campaigns with missing required field"""
    data = {
        'asset_url': 'https://example.com/asset.jpg'
        # Missing creator_id
    }

    response = client.post('/api/v1/campaigns', json=data, headers=auth_headers)
    assert response.status_code == 400


def test_create_campaign_invalid_creator(client, db, auth_headers):
    """Test POST /api/v1/campaigns with non-existent creator"""
    data = {
        'asset_url': 'https://example.com/asset.jpg',
        'creator_id': 9999
    }

    response = client.post('/api/v1/campaigns', json=data, headers=auth_headers)
    assert response.status_code == 404


def test_get_campaign_by_id(client, db):
    """Test GET /api/v1/campaigns/{id}"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)

    response = client.get(f'/api/v1/campaigns/{campaign.id}')
    assert response.status_code == 200
    assert response.json['id'] == campaign.id


def test_get_campaign_not_found(client, db):
    """Test GET /api/v1/campaigns/{id} with non-existent ID"""
    response = client.get('/api/v1/campaigns/9999')
    assert response.status_code == 404


def test_update_campaign(client, db, auth_headers):
    """Test PUT /api/v1/campaigns/{id}"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user, duration=30)

    data = {
        'asset_url': 'https://picsum.photos/1920/1080?random=99',
        'duration': 60
    }

    response = client.put(f'/api/v1/campaigns/{campaign.id}', json=data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json['asset_url'] == data['asset_url']
    assert response.json['duration'] == 60


def test_update_campaign_not_found(client, db, auth_headers):
    """Test PUT /api/v1/campaigns/{id} with non-existent ID"""
    data = {'duration': 60}
    response = client.put('/api/v1/campaigns/9999', json=data, headers=auth_headers)
    assert response.status_code == 404


def test_delete_campaign(client, db, auth_headers):
    """Test DELETE /api/v1/campaigns/{id}"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)

    response = client.delete(f'/api/v1/campaigns/{campaign.id}', headers=auth_headers)
    assert response.status_code == 200
    assert 'message' in response.json

    # Verify campaign is deleted
    response = client.get(f'/api/v1/campaigns/{campaign.id}')
    assert response.status_code == 404


def test_delete_campaign_not_found(client, db, auth_headers):
    """Test DELETE /api/v1/campaigns/{id} with non-existent ID"""
    response = client.delete('/api/v1/campaigns/9999', headers=auth_headers)
    assert response.status_code == 404


def test_associate_dooh_to_campaign(client, db, auth_headers):
    """Test POST /api/v1/campaigns/{id}/doohs/{dooh_id}"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    data = {'order': 5}

    response = client.post(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json=data, headers=auth_headers)
    assert response.status_code == 200
    assert 'message' in response.json
    assert response.json['order'] == 5


def test_associate_dooh_default_order(client, db, auth_headers):
    """Test POST /api/v1/campaigns/{id}/doohs/{dooh_id} with default order"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    response = client.post(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json={}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json['order'] == 0


def test_associate_dooh_campaign_not_found(client, db, auth_headers):
    """Test POST /api/v1/campaigns/{id}/doohs/{dooh_id} with non-existent campaign"""
    user = create_user(db)
    dooh = create_dooh(db, creator=user)

    response = client.post(f'/api/v1/campaigns/9999/doohs/{dooh.id}', json={'order': 0}, headers=auth_headers)
    assert response.status_code == 404


def test_associate_dooh_not_found(client, db, auth_headers):
    """Test POST /api/v1/campaigns/{id}/doohs/{dooh_id} with non-existent dooh"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)

    response = client.post(f'/api/v1/campaigns/{campaign.id}/doohs/9999', json={'order': 0}, headers=auth_headers)
    assert response.status_code == 404


def test_associate_dooh_already_associated(client, db, auth_headers):
    """Test POST /api/v1/campaigns/{id}/doohs/{dooh_id} when already associated"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    # First association
    client.post(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json={'order': 0}, headers=auth_headers)

    # Try to associate again
    response = client.post(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json={'order': 1}, headers=auth_headers)
    assert response.status_code == 409


def test_update_dooh_campaign_order(client, db, auth_headers):
    """Test PUT /api/v1/campaigns/{id}/doohs/{dooh_id} to update order"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    # Associate with order 0
    client.post(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json={'order': 0}, headers=auth_headers)

    # Update order to 10
    data = {'order': 10}
    response = client.put(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json=data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json['order'] == 10


def test_update_order_not_associated(client, db, auth_headers):
    """Test PUT /api/v1/campaigns/{id}/doohs/{dooh_id} when not associated"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    data = {'order': 10}
    response = client.put(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json=data, headers=auth_headers)
    assert response.status_code == 404


def test_remove_dooh_from_campaign(client, db, auth_headers):
    """Test DELETE /api/v1/campaigns/{id}/doohs/{dooh_id}"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    # Associate first
    client.post(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', json={'order': 0}, headers=auth_headers)

    # Remove association
    response = client.delete(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', headers=auth_headers)
    assert response.status_code == 200
    assert 'message' in response.json


def test_remove_dooh_not_associated(client, db, auth_headers):
    """Test DELETE /api/v1/campaigns/{id}/doohs/{dooh_id} when not associated"""
    user = create_user(db)
    campaign = create_campaign(db, creator=user)
    dooh = create_dooh(db, creator=user)

    response = client.delete(f'/api/v1/campaigns/{campaign.id}/doohs/{dooh.id}', headers=auth_headers)
    assert response.status_code == 404
