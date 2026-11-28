import os

os.environ['FLASK_SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'

import pytest

from app import app, db


@pytest.fixture
def client():
    app.config['TESTING'] = True

    with app.app_context():
        db.drop_all()
        db.create_all()

    with app.test_client() as client:
        yield client

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def token(client):
    client.post('/invocadores', json={
        'nick': 'Faker',
        'email': 'faker@t1.com',
        'senha': '123',
        'elo': 'Desafiante'
    })
    response = client.post('/login', json={'email': 'faker@t1.com', 'senha': '123'})
    return response.get_json()['token']
