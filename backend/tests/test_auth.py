"""Tests for authentication endpoints."""
import pytest
import uuid


class TestAuthRegister:
    """Tests for user registration."""

    def test_register_user(self, client):
        """Test successful user registration."""
        resp = client.post('/auth/register', json={
            'email': 'newuser@example.com',
            'password': 'SecurePass123!',
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert 'access_token' in data
        assert 'refresh_token' in data
        assert 'user_id' in data
        assert data['message'] == 'User registered successfully'

    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email returns 409."""
        # First registration
        client.post('/auth/register', json={
            'email': 'dup@example.com',
            'password': 'SecurePass123!',
        })
        # Second registration with same email
        resp = client.post('/auth/register', json={
            'email': 'dup@example.com',
            'password': 'AnotherPass123!',
        })
        assert resp.status_code == 409
        assert 'already' in resp.get_json()['error'].lower()

    def test_register_invalid_email(self, client):
        """Test registration with invalid email format."""
        resp = client.post('/auth/register', json={
            'email': 'not-an-email',
            'password': 'SecurePass123!',
        })
        assert resp.status_code == 400

    def test_register_weak_password(self, client):
        """Test registration with weak password."""
        resp = client.post('/auth/register', json={
            'email': 'weak@example.com',
            'password': '123',
        })
        assert resp.status_code == 400


class TestAuthLogin:
    """Tests for user login."""

    def test_login_valid_credentials(self, client, auth_headers):
        """Test login with valid credentials."""
        # User already created in auth_headers fixture
        resp = client.post('/auth/login', json={
            'email': 'test@example.com',
            'password': 'SecurePass123!',
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'access_token' in data
        assert 'refresh_token' in data

    def test_login_invalid_password(self, client):
        """Test login with invalid password."""
        resp = client.post('/auth/login', json={
            'email': 'test@example.com',
            'password': 'WrongPass123!',
        })
        assert resp.status_code == 401
        assert 'invalid' in resp.get_json()['error'].lower()

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent user."""
        resp = client.post('/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'AnyPass123!',
        })
        assert resp.status_code == 401

    def test_login_missing_fields(self, client):
        """Test login with missing fields."""
        resp = client.post('/auth/login', json={})
        assert resp.status_code == 400


class TestAuthProfile:
    """Tests for profile endpoints."""

    def test_get_profile(self, client, auth_headers):
        """Test getting user profile."""
        resp = client.get('/auth/profile', headers=auth_headers)
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'email' in data
        assert data['email'] == 'test@example.com'
        assert 'password_hash' not in data
        assert 'refresh_token' not in data

    def test_get_me_alias(self, client, auth_headers):
        """Test /auth/me alias endpoint."""
        resp = client.get('/auth/me', headers=auth_headers)
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'email' in data
        assert data['email'] == 'test@example.com'

    def test_get_profile_unauthorized(self, client):
        """Test getting profile without auth."""
        resp = client.get('/auth/profile')
        assert resp.status_code == 401


class TestAuthRefresh:
    """Tests for token refresh."""

    def test_refresh_token(self, client, auth_headers):
        """Test refreshing access token."""
        # First login to get refresh token
        resp = client.post('/auth/login', json={
            'email': 'test@example.com',
            'password': 'SecurePass123!',
        })
        data = resp.get_json()
        refresh_token = data['refresh_token']

        # Use refresh token
        resp = client.post('/auth/refresh', headers={'Authorization': f'Bearer {refresh_token}'})
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'access_token' in data


class TestAuthPasswordReset:
    """Tests for password reset."""

    def test_forgot_password(self, client):
        """Test forgot password request."""
        resp = client.post('/auth/forgot-password', json={
            'email': 'test@example.com',
        })
        # Should not reveal if email exists
        assert resp.status_code == 200

    def test_forgot_password_nonexistent(self, client):
        """Test forgot password for non-existent email."""
        resp = client.post('/auth/forgot-password', json={
            'email': 'nonexistent@example.com',
        })
        # Should not reveal if email exists
        assert resp.status_code == 200


class TestAuthLogout:
    """Tests for logout."""

    def test_logout(self, client, auth_headers):
        """Test user logout."""
        resp = client.post('/auth/logout', headers=auth_headers)
        assert resp.status_code == 200
        assert 'message' in resp.get_json()