import factory

from app.models import Client, Parking


class ClientFactory(factory.alchemy.SQLAlchemyModelFactory):

    class Meta:
        model = Client
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "commit"

    name = factory.Faker("first_name")
    surname = factory.Faker("last_name")
    credit_card = factory.Faker("credit_card_number")
    car_number = factory.Faker("bothify", text="???###")


class ParkingFactory(factory.alchemy.SQLAlchemyModelFactory):

    class Meta:
        model = Parking
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "commit"

    address = factory.Faker("address")
    opened = factory.Faker("boolean")
    count_places = factory.Faker("random_int", min=10, max=500)

    count_available_places = factory.LazyAttribute(lambda obj: obj.count_places)
