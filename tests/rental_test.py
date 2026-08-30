from datetime import datetime
from uuid import UUID

from src.rental import Rental, RentalStatusEnum
from src.customer import Customer, CustomerStatusEnum
from src.vehicle import Car, VehicleStatusEnum


def test_create_rental():
    customer = Customer(
        name="Bashir",
        email="bashir@example.com",
        phone="0501234567",
    )

    vehicle = Car(
        "BMW",
        "M5",
        150,
    )

    start_date = datetime(2026, 8, 20)
    end_date = datetime(2026, 8, 25)

    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=start_date,
        end_date=end_date,
    )

    assert isinstance(rental, Rental)
    assert isinstance(rental.id, UUID)

    assert rental.customer == customer
    assert rental.vehicle == vehicle

    assert rental.start_date == start_date
    assert rental.end_date == end_date

    assert rental.status == RentalStatusEnum.PENDING


def test_rental_has_unique_uuid():
    customer = Customer(
        name="Bashir",
        email="bashir@example.com",
        phone="0501234567",
    )

    vehicle = Car(
        "BMW",
        "M5",
        150,
    )

    rental1 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 20),
        end_date=datetime(2026, 8, 25),
    )

    rental2 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 20),
        end_date=datetime(2026, 8, 25),
    )

    assert rental1.id != rental2.id


def test_rental_status_is_pending_by_default():
    customer = Customer(
        name="Bashir",
        email="bashir@example.com",
        phone="0501234567",
    )

    vehicle = Car(
        "BMW",
        "M5",
        150,
    )

    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 20),
        end_date=datetime(2026, 8, 25),
    )

    assert rental.status == RentalStatusEnum.PENDING