"""
Integration tests for Users API.
"""

import pytest
from tests.fixtures import create_user, create_admin


def test_get_users_empty(client, db):
    """Test GET /api/v1/users with no users"""
    response = client.get('/api/v1/users')
    assert response.status_code == 200
    assert response.json == []


def test_get_users_list(client, db):
    """Test GET /api/v1/users returns all users"""
    user1 = create_user(db, pseudo='user1', email='user1@test.com')
    user2 = create_user(db, pseudo='user2', email='user2@test.com')
    admin = create_admin(db, pseudo='admin1', email='admin@test.com')

    response = client.get('/api/v1/users')
    assert response.status_code == 200
    assert len(response.json) == 3

    pseudos = [u['pseudo'] for u in response.json]
    assert 'user1' in pseudos
    assert 'user2' in pseudos
    assert 'admin1' in pseudos


def test_get_users_filter_by_role(client, db):
    """Test GET /api/v1/users?role=admin filters correctly"""
    create_user(db, pseudo='user1', email='user1@test.com')
    admin = create_admin(db, pseudo='admin1', email='admin@test.com')

    response = client.get('/api/v1/users?role=admin')
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]['pseudo'] == 'admin1'
    assert response.json[0]['role'] == 'admin'


def test_create_user_success(client, db, auth_headers):
    """Test POST /api/v1/users creates a user"""
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    data = {
        'pseudo': f'newuser_{unique_id}',
        'email': f'newuser_{unique_id}@test.com',
        'role': 'user'
    }

    response = client.post('/api/v1/users', json=data, headers=auth_headers)
    assert response.status_code == 201
    assert response.json['pseudo'] == f'newuser_{unique_id}'
    assert response.json['email'] == f'newuser_{unique_id}@test.com'
    assert response.json['role'] == 'user'
    assert 'id' in response.json
    assert 'created_at' in response.json


def test_create_user_missing_field(client, db, auth_headers):
    """Test POST /api/v1/users with missing required field"""
    data = {
        'pseudo': 'newuser'
        # Missing email and role
    }

    response = client.post('/api/v1/users', json=data, headers=auth_headers)
    assert response.status_code == 400


def test_create_user_duplicate_email(client, db, auth_headers):
    """Test POST /api/v1/users with duplicate email"""
    create_user(db, pseudo='existing', email='test@test.com')

    data = {
        'pseudo': 'newuser',
        'email': 'test@test.com',
        'role': 'user'
    }

    response = client.post('/api/v1/users', json=data, headers=auth_headers)
    assert response.status_code == 409


def test_get_user_by_id(client, db):
    """Test GET /api/v1/users/{id}"""
    user = create_user(db, pseudo='testuser', email='test@test.com')

    response = client.get(f'/api/v1/users/{user.id}')
    assert response.status_code == 200
    assert response.json['id'] == user.id
    assert response.json['pseudo'] == 'testuser'


def test_get_user_not_found(client, db):
    """Test GET /api/v1/users/{id} with non-existent ID"""
    response = client.get('/api/v1/users/9999')
    assert response.status_code == 404


def test_update_user(client, db, auth_headers):
    """Test PUT /api/v1/users/{id}"""
    user = create_user(db, pseudo='oldname', email='old@test.com')

    data = {
        'pseudo': 'newname',
        'email': 'new@test.com'
    }

    response = client.put(f'/api/v1/users/{user.id}', json=data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json['pseudo'] == 'newname'
    assert response.json['email'] == 'new@test.com'


def test_update_user_not_found(client, db, auth_headers):
    """Test PUT /api/v1/users/{id} with non-existent ID"""
    data = {'pseudo': 'newname'}
    response = client.put('/api/v1/users/9999', json=data, headers=auth_headers)
    assert response.status_code == 404


def test_delete_user(client, db, auth_headers):
    """Test DELETE /api/v1/users/{id}"""
    user = create_user(db, pseudo='todelete', email='delete@test.com')

    response = client.delete(f'/api/v1/users/{user.id}', headers=auth_headers)
    assert response.status_code == 200
    assert 'message' in response.json

    # Verify user is deleted
    response = client.get(f'/api/v1/users/{user.id}')
    assert response.status_code == 404


def test_delete_user_not_found(client, db, auth_headers):
    """Test DELETE /api/v1/users/{id} with non-existent ID"""
    response = client.delete('/api/v1/users/9999', headers=auth_headers)
    assert response.status_code == 404


def test_update_last_connexion(client, db, auth_headers):
    """Test POST /api/v1/users/{id}/connexion"""
    user = create_user(db, pseudo='testuser', email='test@test.com')
    assert user.last_connexion_date is None

    response = client.post(f'/api/v1/users/{user.id}/connexion', headers=auth_headers)
    assert response.status_code == 200
    assert response.json['last_connexion_date'] is not None


def test_update_last_connexion_not_found(client, db, auth_headers):
    """Test POST /api/v1/users/{id}/connexion with non-existent ID"""
    response = client.post('/api/v1/users/9999/connexion', headers=auth_headers)
    assert response.status_code == 404
