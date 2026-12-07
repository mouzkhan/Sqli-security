"""Pytest configuration for the secure SQL Injection Training Platform."""

import pytest
import sys
sys.path.insert(0, '.')

from secure_app import create_app, db
from secure_app.models import User


@pytest.fixture
def app():
    """Create application for testing."""
    app = create_app('secure_app.config.TestingConfig')
    
    with app.app_context():
        db.create_all()
        
        # Create test user
        user = User(
            username='testuser',
            email='test@example.com',
            is_active=True
        )
        user.password = 'testpass123'
        db.session.add(user)
        db.session.commit()
        
        yield app
        
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture
def auth(client):
    """Helper to authenticate test user."""
    def authenticate(username='testuser', password='testpass123'):
        return client.post('/auth/login', data={
            'username': username,
            'password': password,
            'remember': False
        }, follow_redirects=True)
    
    return authenticate
