import pytest
from app import create_app, db
from app.models import User, Card
from config import TestingConfig
import os

@pytest.fixture(scope='module')
def test_client():
    flask_app = create_app(TestingConfig)

    with flask_app.test_client() as testing_client:
        with flask_app.app_context():
            db.create_all()
            yield testing_client
            db.drop_all()

def test_home_page(test_client):
    """
    GIVEN a Flask application configured for testing
    WHEN the '/' page is requested (GET)
    THEN check that the response is valid
    """
    response = test_client.get('/')
    assert response.status_code == 200
    assert b"Welcome to the Pok" in response.data

def test_signup_and_login(test_client):
    """
    GIVEN a Flask application
    WHEN the '/signup' page is posted to (POST)
    THEN check that a new user is created and can log in
    """
    # Signup
    response = test_client.post('/auth/signup',
                                data=dict(email='testuser@example.com', name='Test User', password='password'),
                                follow_redirects=True)
    assert response.status_code == 200
    assert b"Login" in response.data

    # Login
    response = test_client.post('/auth/login',
                                data=dict(email='testuser@example.com', password='password'),
                                follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome, Test User!" in response.data
    assert b"Your Collection" in response.data

def test_add_card(test_client):
    """
    GIVEN a logged in user
    WHEN a card is added
    THEN check that the card appears on the profile page
    """
    # First, sign up and log in
    test_client.post('/auth/signup', data=dict(email='carduser@example.com', name='Card User', password='password'), follow_redirects=True)
    test_client.post('/auth/login', data=dict(email='carduser@example.com', password='password'), follow_redirects=True)

    # Create a dummy file for upload
    with open("dummy_card.jpg", "w") as f:
        f.write("dummy image data")

    with open("dummy_card.jpg", "rb") as f:
        response = test_client.post('/add_card',
                                    data={
                                        'card_name': 'Pikachu',
                                        'card_set': 'Base Set',
                                        'photo': (f, 'dummy_card.jpg')
                                    },
                                    follow_redirects=True,
                                    content_type='multipart/form-data')

    os.remove("dummy_card.jpg")

    assert response.status_code == 200
    assert b"Pikachu" in response.data
    assert b"Base Set" in response.data
    assert b"dummy_card.jpg" in response.data