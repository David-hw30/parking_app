import pytest
from factories import ClientFactory, ParkingFactory

from app.models import Client, ClientParking, Parking


@pytest.mark.parametrize("url", ["/clients", "/clients/1"])
def test_get_methods(client, url):
    response = client.get(url)
    assert response.status_code == 200


def test_create_client(client, db):
    response = client.post(
        "/clients",
        json={
            "name": "Ivan",
            "surname": "Ivanov",
            "credit_card": "12345",
            "car_number": "B456CD",
        },
    )

    assert response.status_code == 201

    new_client = db.session.get(Client, 2)

    assert new_client is not None
    assert new_client.name == "Ivan"


def test_create_parking(client, db):
    response = client.post(
        "/parkings",
        json={
            "address": "Grozny, Street 1",
            "opened": True,
            "count_places": 50,
            "count_available_places": 50,
        },
    )

    assert response.status_code == 201

    parking = db.session.get(Parking, 2)

    assert parking is not None
    assert parking.count_places == 50


@pytest.mark.parking
def test_parking_entry(client, db):
    response = client.post("/client_parkings", json={"client_id": 1, "parking_id": 1})

    assert response.status_code == 201

    parking = db.session.get(Parking, 1)

    assert parking.count_available_places == 98

    log = db.session.query(ClientParking).filter_by(client_id=1, parking_id=1).first()

    assert log is not None
    assert log.time_in is not None
    assert log.time_out is None


@pytest.mark.parking
def test_parking_exit(client, db):
    entry = client.post("/client_parkings", json={"client_id": 1, "parking_id": 1})

    assert entry.status_code == 201

    response = client.delete("/client_parkings", json={"client_id": 1, "parking_id": 1})

    assert response.status_code == 200

    parking = db.session.get(Parking, 1)

    assert parking.count_available_places == 99

    log = (
        db.session.query(ClientParking)
        .filter_by(
            client_id=1,
            parking_id=1,
        )
        .first()
    )

    assert log.time_out is not None
    assert log.time_out >= log.time_in


def test_create_client_factory(client, db):
    client_data = ClientFactory.build()

    response = client.post(
        "/clients",
        json={
            "name": client_data.name,
            "surname": client_data.surname,
            "credit_card": client_data.credit_card,
            "car_number": client_data.car_number,
        },
    )

    assert response.status_code == 201

    created_client = db.session.get(Client, response.json["id"])

    assert created_client is not None
    assert created_client.name == client_data.name


def test_create_parking_factory(client, db):
    parking_data = ParkingFactory.build()

    response = client.post(
        "/parkings",
        json={
            "address": parking_data.address,
            "opened": parking_data.opened,
            "count_places": parking_data.count_places,
            "count_available_places": parking_data.count_available_places,
        },
    )

    assert response.status_code == 201

    created_parking = db.session.get(Parking, response.json["id"])

    assert created_parking is not None
    assert created_parking.address == parking_data.address
    assert created_parking.count_available_places == created_parking.count_places
