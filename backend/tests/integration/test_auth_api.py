"""
Tests for authentication API endpoints.
"""

import pytest
import json
from models import User, UserRole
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
def admin_user(db):
    """Create an admin user."""
    admin = User(
        pseudo='admin',
        email='admin@dooh.com',
        password_hash=hash_password('admin123'),
        role=UserRole.ADMIN
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


class TestLogin:
    """Test login endpoint."""

    def test_login_success(self, client, test_user):
        """Test successful login."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({
                                   'email': 'test@example.com',
                                   'password': 'password123'
                               }),
                               content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'token' in data
        assert 'user' in data
        assert data['user']['email'] == 'test@example.com'
        assert data['user']['pseudo'] == 'testuser'
        assert data['user']['role'] == 'user'

    def test_login_admin(self, client, admin_user):
        """Test admin login."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({
                                   'email': 'admin@dooh.com',
                                   'password': 'admin123'
                               }),
                               content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['role'] == 'admin'

    def test_login_invalid_email(self, client):
        """Test login with invalid email."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({
                                   'email': 'nonexistent@example.com',
                                   'password': 'password123'
                               }),
                               content_type='application/json')

        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid email or password' in data['message']

    def test_login_invalid_password(self, client, test_user):
        """Test login with wrong password."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({
                                   'email': 'test@example.com',
                                   'password': 'wrongpassword'
                               }),
                               content_type='application/json')

        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid email or password' in data['message']

    def test_login_missing_email(self, client):
        """Test login without email."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({
                                   'password': 'password123'
                               }),
                               content_type='application/json')

        assert response.status_code == 400

    def test_login_missing_password(self, client):
        """Test login without password."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({
                                   'email': 'test@example.com'
                               }),
                               content_type='application/json')

        assert response.status_code == 400

    def test_login_empty_body(self, client):
        """Test login with empty body."""
        response = client.post('/api/v1/auth/login',
                               data=json.dumps({}),
                               content_type='application/json')

        assert response.status_code == 400


class TestMe:
    """Test /me endpoint."""

    def test_me_with_valid_token(self, client, test_user):
        """Test getting current user with valid token."""
        # Login first
        login_response = client.post('/api/v1/auth/login',
                                     data=json.dumps({
                                         'email': 'test@example.com',
                                         'password': 'password123'
                                     }),
                                     content_type='application/json')
        token = json.loads(login_response.data)['token']

        # Get current user
        response = client.get('/api/v1/auth/me',
                              headers={'Authorization': f'Bearer {token}'})

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['email'] == 'test@example.com'
        assert data['pseudo'] == 'testuser'
        assert data['role'] == 'user'

    def test_me_without_token(self, client):
        """Test /me endpoint without token."""
        response = client.get('/api/v1/auth/me')

        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Missing authorization token' in data['error']

    def test_me_with_invalid_token(self, client):
        """Test /me endpoint with invalid token."""
        response = client.get('/api/v1/auth/me',
                              headers={'Authorization': 'Bearer invalid_token'})

        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid or expired token' in data['error']

    def test_me_with_malformed_header(self, client):
        """Test /me endpoint with malformed Authorization header."""
        response = client.get('/api/v1/auth/me',
                              headers={'Authorization': 'InvalidFormat'})

        assert response.status_code == 401


class TestLogout:
    """Test logout endpoint."""

    def test_logout(self, client):
        """Test logout endpoint."""
        response = client.post('/api/v1/auth/logout')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'Logged out successfully' in data['message']
