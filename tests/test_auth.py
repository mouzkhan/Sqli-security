"""Tests for authentication functionality."""

import sys
sys.path.insert(0, '.')

from secure_app import db
from secure_app.models import User


def test_home_page(client):
    """Test home page loads correctly."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'SQL Injection Security Training' in response.data


def test_about_page(client):
    """Test about page loads correctly."""
    response = client.get('/about')
    assert response.status_code == 200
    assert b'Mission' in response.data


def test_register(client):
    """Test user registration."""
    response = client.post('/auth/register', data={
        'username': 'newuser',
        'email': 'new@example.com',
        'password': 'password123',
        'password_confirm': 'password123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Registration successful' in response.data
    
    # Verify user was created
    user = User.query.filter_by(username='newuser').first()
    assert user is not None
    assert user.verify_password('password123')


def test_login(client, auth):
    """Test user login."""
    # Register user first
    client.post('/auth/register', data={
        'username': 'loginuser',
        'email': 'login@example.com',
        'password': 'password123',
        'password_confirm': 'password123'
    })
    
    # Test login
    response = auth('loginuser', 'password123')
    assert response.status_code == 200
    assert b'Welcome back' in response.data


def test_invalid_login(client):
    """Test login with invalid credentials."""
    response = client.post('/auth/login', data={
        'username': 'nonexistent',
        'password': 'wrongpassword'
    })
    
    assert response.status_code == 200
    assert b'Invalid username or password' in response.data


def test_logout(client, auth):
    """Test user logout."""
    # Login first
    client.post('/auth/register', data={
        'username': 'logoutuser',
        'email': 'logout@example.com',
        'password': 'password123',
        'password_confirm': 'password123'
    })
    auth('logoutuser', 'password123')
    
    # Test logout
    response = client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'You have been logged out' in response.data


def test_password_hashing():
    """Test that passwords are properly hashed."""
    user = User(
        username='hashuser',
        email='hash@example.com',
        is_active=True
    )
    user.password = 'testpassword123'
    
    # Verify password is hashed
    assert user.password_hash != 'testpassword123'
    assert user.password_hash.startswith('pbkdf2:sha256:')
    
    # Verify password verification works
    assert user.verify_password('testpassword123')
    assert not user.verify_password('wrongpassword')


def test_duplicate_registration(client):
    """Test that duplicate registration is prevented."""
    # Register first user
    client.post('/auth/register', data={
        'username': 'dupuser',
        'email': 'dup@example.com',
        'password': 'password123',
        'password_confirm': 'password123'
    })
    
    # Try to register again
    response = client.post('/auth/register', data={
        'username': 'dupuser',
        'email': 'dup2@example.com',
        'password': 'password123',
        'password_confirm': 'password123'
    })
    
    assert response.status_code == 200
    # Should see validation error
    assert b'Username already taken' in response.data
