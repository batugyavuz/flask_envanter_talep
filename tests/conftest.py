import pytest
from app import create_app
from app.extensions import db
from app.models import Department, Category, User, InventoryItem

@pytest.fixture
def app():
    # Use memory database for fast tests
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False, # Disable CSRF for testing convenience
        'SECRET_KEY': 'test-secret'
    })

    with app.app_context():
        db.create_all()
        
        # Seed basic lookup values for tests
        dept = Department(name='Test Dept', description='Testing')
        cat = Category(name='Test Cat', description='Testing')
        db.session.add_all([dept, cat])
        db.session.commit()
        
        yield app
        
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

class AuthActions:
    def __init__(self, client):
        self._client = client

    def login(self, username='testuser', password='password'):
        return self._client.post('/auth/login', data={
            'username': username,
            'password': password
        }, follow_redirects=True)

    def logout(self):
        return self._client.get('/auth/logout', follow_redirects=True)

@pytest.fixture
def auth(client):
    return AuthActions(client)
