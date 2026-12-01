import pytest

from app import create_app
from app import db as _db
from app.models import Client, Parking


class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def app():
    app = create_app(TestConfig)

    with app.app_context():
        _db.create_all()

        client = Client(
            name="Ivan", surname="Ivanov", credit_card="123456789", car_number="A123BC"
        )

        parking = Parking(
            address="Moscow, Lenina 10",
            opened=True,
            count_places=100,
            count_available_places=99,
        )

        _db.session.add_all([client, parking])
        _db.session.commit()

        yield app

        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    yield _db
