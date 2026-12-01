from datetime import datetime

from flask import Blueprint, jsonify, request

from app import db
from app.models import Client, ClientParking, Parking

main = Blueprint("main", __name__)


@main.route("/clients", methods=["GET"])
def get_clients():
    clients = Client.query.all()

    return (
        jsonify(
            [
                {
                    "id": c.id,
                    "name": c.name,
                    "surname": c.surname,
                    "car_number": c.car_number,
                }
                for c in clients
            ]
        ),
        200,
    )


@main.route("/clients/<int:client_id>", methods=["GET"])
def get_client(client_id):
    client = db.session.get(Client, client_id)

    if not client:
        return jsonify({"error": "Client not found"}), 404

    return (
        jsonify(
            {
                "id": client.id,
                "name": client.name,
                "surname": client.surname,
                "credit_card": client.credit_card,
                "car_number": client.car_number,
            }
        ),
        200,
    )


@main.route("/clients", methods=["POST"])
def create_client():
    data = request.get_json(silent=True) or {}

    if not data.get("name") or not data.get("surname"):
        return jsonify({"error": "Name and surname required"}), 400

    client = Client(
        name=data["name"],
        surname=data["surname"],
        credit_card=data.get("credit_card"),
        car_number=data.get("car_number"),
    )

    db.session.add(client)
    db.session.commit()

    return jsonify({"id": client.id}), 201


@main.route("/parkings", methods=["POST"])
def create_parking():
    data = request.get_json(silent=True) or {}

    try:
        count_places = int(data["count_places"])
        count_available = int(data.get("count_available_places", count_places))

        if not data.get("address"):
            return jsonify({"error": "Address required"}), 400

        if count_places <= 0:
            return jsonify({"error": "Invalid places count"}), 400

        if not 0 <= count_available <= count_places:
            return jsonify({"error": "Invalid available places count"}), 400

    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid parking data"}), 400

    parking = Parking(
        address=data["address"],
        opened=data.get("opened", True),
        count_places=count_places,
        count_available_places=count_available,
    )

    db.session.add(parking)
    db.session.commit()

    return jsonify({"id": parking.id}), 201


@main.route("/client_parkings", methods=["POST"])
def parking_entry():
    data = request.get_json(silent=True) or {}

    client = db.session.get(Client, data.get("client_id"))
    parking = db.session.get(Parking, data.get("parking_id"))

    if not client or not parking:
        return jsonify({"error": "Client or parking not found"}), 404

    if not parking.opened:
        return jsonify({"error": "Parking is closed"}), 400

    if parking.count_available_places <= 0:
        return jsonify({"error": "No available places"}), 400

    existing = ClientParking.query.filter_by(
        client_id=client.id, parking_id=parking.id, time_out=None
    ).first()

    if existing:
        return jsonify({"error": "Client is already parked"}), 400

    log = ClientParking(
        client_id=client.id, parking_id=parking.id, time_in=datetime.utcnow()
    )

    parking.count_available_places -= 1

    db.session.add(log)
    db.session.commit()

    return jsonify({"message": "Parking entry successful"}), 201


@main.route("/client_parkings", methods=["DELETE"])
def parking_exit():
    data = request.get_json(silent=True) or {}

    client = db.session.get(Client, data.get("client_id"))
    parking = db.session.get(Parking, data.get("parking_id"))

    if not client or not parking:
        return jsonify({"error": "Client or parking not found"}), 404

    log = ClientParking.query.filter_by(
        client_id=client.id, parking_id=parking.id, time_out=None
    ).first()

    if not log:
        return jsonify({"error": "Active parking session not found"}), 404

    if not client.credit_card:
        return jsonify({"error": "Credit card is not attached"}), 400

    log.time_out = datetime.utcnow()

    if log.time_out < log.time_in:
        return jsonify({"error": "Invalid parking time"}), 400

    parking.count_available_places = min(
        parking.count_available_places + 1, parking.count_places
    )

    db.session.commit()

    return (
        jsonify(
            {
                "message": "Parking exit successful",
                "time_in": log.time_in.isoformat(),
                "time_out": log.time_out.isoformat(),
            }
        ),
        200,
    )
