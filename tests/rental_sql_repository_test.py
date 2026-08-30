
from datetime import datetime
from uuid import UUID

from src.customer import Customer
from src.rental import Rental, RentalStatusEnum
from src.sql.CustomerSqlRepositry import CustomerSqlRepository
from src.sql.VehicleSqlRepositry import SqlVehicleRepository
from src.sql.rental_SQL_Repository import SqlRentalRepository
from src.vehicle import Car, VehicleStatusEnum


def create_repositories(tmp_path):
    db_path = str(tmp_path / "test.db")

    customer_repo = CustomerSqlRepository(db_path)
    vehicle_repo = SqlVehicleRepository(db_path)

    rental_repo = SqlRentalRepository(
        db_path,
        customer_repo,
        vehicle_repo,
    )

    return customer_repo, vehicle_repo, rental_repo


def create_customer():
    return Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )


def create_vehicle():
    return Car(
        "Toyota",
        "Camry",
        100,
    )


def create_rental(customer, vehicle):
    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 28, 10, 0),
        end_date=datetime(2026, 8, 30, 10, 0),
    )

    rental.price = 200

    return rental


def test_add_rental(tmp_path):

    customer_repo, vehicle_repo, rental_repo = create_repositories(
        tmp_path
    )

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repo.add(customer)
    vehicle_repo.add(vehicle)

    rental = create_rental(customer, vehicle)

    result = rental_repo.add(rental)

    assert result == rental

    stored = rental_repo.get(str(rental.id))

    assert stored is not None
    assert stored.id == rental.id
    assert stored.customer.id == customer.id
    assert stored.vehicle.id == vehicle.id
    assert stored.start_date == rental.start_date
    assert stored.end_date == rental.end_date
    assert stored.status == RentalStatusEnum.PENDING
    assert stored.price == 200


def test_get_rental(tmp_path):

    customer_repo, vehicle_repo, rental_repo = create_repositories(
        tmp_path
    )

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repo.add(customer)
    vehicle_repo.add(vehicle)

    rental = create_rental(customer, vehicle)

    rental_repo.add(rental)

    result = rental_repo.get(str(rental.id))

    assert result is not None
    assert isinstance(result, Rental)

    assert result.id == rental.id
    assert result.customer.id == customer.id
    assert result.vehicle.id == vehicle.id


def test_get_non_existing_rental(tmp_path):

    _, _, rental_repo = create_repositories(tmp_path)

    result = rental_repo.get(
        "00000000-0000-0000-0000-000000000000"
    )

    assert result is None


def test_get_all_empty(tmp_path):

    _, _, rental_repo = create_repositories(tmp_path)

    result = rental_repo.get_all()

    assert result == []


def test_get_all_rentals(tmp_path):

    customer_repo, vehicle_repo, rental_repo = create_repositories(
        tmp_path
    )

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repo.add(customer)
    vehicle_repo.add(vehicle)

    rental1 = create_rental(customer, vehicle)
    rental2 = create_rental(customer, vehicle)

    rental_repo.add(rental1)
    rental_repo.add(rental2)

    result = rental_repo.get_all()

    assert len(result) == 2

    assert result[0].id == rental1.id
    assert result[1].id == rental2.id

    assert result[0].customer.id == customer.id
    assert result[1].customer.id == customer.id

    assert result[0].vehicle.id == vehicle.id
    assert result[1].vehicle.id == vehicle.id


def test_remove_existing_rental(tmp_path):

    customer_repo, vehicle_repo, rental_repo = create_repositories(
        tmp_path
    )

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repo.add(customer)
    vehicle_repo.add(vehicle)

    rental = create_rental(customer, vehicle)

    rental_repo.add(rental)

    result = rental_repo.remove(str(rental.id))

    assert result is True

    assert rental_repo.get(str(rental.id)) is None


def test_remove_non_existing_rental(tmp_path):

    _, _, rental_repo = create_repositories(tmp_path)

    result = rental_repo.remove(
        "00000000-0000-0000-0000-000000000000"
    )

    assert result is False


def test_update_rental(tmp_path):

    customer_repo, vehicle_repo, rental_repo = create_repositories(
        tmp_path
    )

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repo.add(customer)
    vehicle_repo.add(vehicle)

    rental = create_rental(customer, vehicle)

    rental_repo.add(rental)

    updated_rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 9, 1, 10, 0),
        end_date=datetime(2026, 9, 5, 10, 0),
    )

    updated_rental.id = rental.id
    updated_rental.status = RentalStatusEnum.SUCCESS
    updated_rental.price = 400

    result = rental_repo.update(
        str(rental.id),
        updated_rental,
    )

    assert result == updated_rental

    stored = rental_repo.get(str(rental.id))

    assert stored is not None

    assert stored.id == rental.id
    assert stored.start_date == datetime(
        2026, 9, 1, 10, 0
    )
    assert stored.end_date == datetime(
        2026, 9, 5, 10, 0
    )
    assert stored.status == RentalStatusEnum.SUCCESS
    assert stored.price == 400
