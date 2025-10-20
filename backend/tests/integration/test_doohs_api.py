"""
Integration tests for Doohs API.
"""

import pytest
from tests.fixtures import create_user, create_dooh


def test_get_doohs_empty(client, db):
    """Test GET /api/v1/doohs with no doohs"""
    response = client.get('/api/v1/doohs')
    assert response.status_code == 200
    assert response.json == []


def test_get_doohs_list(client, db):
    """Test GET /api/v1/doohs returns all doohs"""
    user = create_user(db)
    dooh1 = create_dooh(db, creator=user, name='DOOH 1')
    dooh2 = create_dooh(db, creator=user, name='DOOH 2')

    response = client.get('/api/v1/doohs')
    assert response.status_code == 200
    assert len(response.json) == 2

    names = [d['name'] for d in response.json]
    assert 'DOOH 1' in names
    assert 'DOOH 2' in names


def test_get_doohs_filter_by_creator(client, db):
    """Test GET /api/v1/doohs?creator_id={id} filters correctly"""
    user1 = create_user(db, pseudo='user1', email='user1@test.com')
    user2 = create_user(db, pseudo='user2', email='user2@test.com')

    dooh1 = create_dooh(db, creator=user1, name='User1 DOOH')
    dooh2 = create_dooh(db, creator=user2, name='User2 DOOH')

    response = client.get(f'/api/v1/doohs?creator_id={user1.id}')
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]['name'] == 'User1 DOOH'
    assert response.json[0]['creator_id'] == user1.id


def test_create_dooh_success(client, db, auth_headers):
    """Test POST /api/v1/doohs creates a dooh"""
    user = create_user(db)

    data = {
        'name': 'New DOOH Display',
        'creator_id': user.id
    }

    response = client.post('/api/v1/doohs', json=data, headers=auth_headers)
    assert response.status_code == 201
    assert response.json['name'] == 'New DOOH Display'
    assert response.json['creator_id'] == user.id
    assert 'id' in response.json
    assert 'created_at' in response.json


def test_create_dooh_missing_field(client, db, auth_headers):
    """Test POST /api/v1/doohs with missing required field"""
    data = {
        'name': 'New DOOH'
        # Missing creator_id
    }

    response = client.post('/api/v1/doohs', json=data, headers=auth_headers)
    assert response.status_code == 400


def test_create_dooh_invalid_creator(client, db, auth_headers):
    """Test POST /api/v1/doohs with non-existent creator"""
    data = {
        'name': 'New DOOH',
        'creator_id': 9999
    }

    response = client.post('/api/v1/doohs', json=data, headers=auth_headers)
    assert response.status_code == 404


def test_get_dooh_by_id(client, db):
    """Test GET /api/v1/doohs/{id}"""
    user = create_user(db)
    dooh = create_dooh(db, creator=user, name='Test DOOH')

    response = client.get(f'/api/v1/doohs/{dooh.id}')
    assert response.status_code == 200
    assert response.json['id'] == dooh.id
    assert response.json['name'] == 'Test DOOH'


def test_get_dooh_not_found(client, db):
    """Test GET /api/v1/doohs/{id} with non-existent ID"""
    response = client.get('/api/v1/doohs/9999')
    assert response.status_code == 404


def test_update_dooh(client, db, auth_headers):
    """Test PUT /api/v1/doohs/{id}"""
    user = create_user(db)
    dooh = create_dooh(db, creator=user, name='Old Name')

    data = {
        'name': 'Updated Name'
    }

    response = client.put(f'/api/v1/doohs/{dooh.id}', json=data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json['name'] == 'Updated Name'


def test_update_dooh_not_found(client, db, auth_headers):
    """Test PUT /api/v1/doohs/{id} with non-existent ID"""
    data = {'name': 'newname'}
    response = client.put('/api/v1/doohs/9999', json=data, headers=auth_headers)
    assert response.status_code == 404


def test_delete_dooh(client, db, auth_headers):
    """Test DELETE /api/v1/doohs/{id}"""
    user = create_user(db)
    dooh = create_dooh(db, creator=user, name='To Delete')

    response = client.delete(f'/api/v1/doohs/{dooh.id}', headers=auth_headers)
    assert response.status_code == 200
    assert 'message' in response.json

    # Verify dooh is deleted
    response = client.get(f'/api/v1/doohs/{dooh.id}')
    assert response.status_code == 404


def test_delete_dooh_not_found(client, db, auth_headers):
    """Test DELETE /api/v1/doohs/{id} with non-existent ID"""
    response = client.delete('/api/v1/doohs/9999', headers=auth_headers)
    assert response.status_code == 404
