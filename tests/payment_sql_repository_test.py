import pytest

from datetime import datetime

from src.payments.payment import (
    Payment,
    PaymentMethodEnum,
    PaymentStatusEnum,
)
from src.rental import Rental
from src.customer import Customer
from src.vehicle import Car
from src.sql.PaymentRepository import SqlPaymentRepository
from src.sql.rental_SQL_Repository import SqlRentalRepository
from src.sql.CustomerSqlRepositry import CustomerSqlRepository
from src.sql.VehicleSqlRepositry import SqlVehicleRepository


def create_repositories(tmp_path):
    db_path = tmp_path / "test.db"

    customer_repo = CustomerSqlRepository(str(db_path))
    vehicle_repo = SqlVehicleRepository(str(db_path))
    rental_repo = SqlRentalRepository(
        str(db_path),
        customer_repo,
        vehicle_repo,
    )

    payment_repo = SqlPaymentRepository(
        str(db_path),
        rental_repo,
    )

    return customer_repo, vehicle_repo, rental_repo, payment_repo





def create_payment(customer_repo, vehicle_repo, rental_repo):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        "Toyota",
        "Camry",
        100,
    )

    customer_repo.add(customer)
    vehicle_repo.add(vehicle)

    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 28),
        end_date=datetime(2026, 8, 30),
    )

    # RentalService normally calculates this.
    # Here we prepare the Rental before passing it to the repository.
    days = (rental.end_date - rental.start_date).days
    rental.price = rental.vehicle.calculate_total_rate(days)

    rental_repo.add(rental)

    payment = Payment(
        rental=rental,
        amount=rental.price,
        method=PaymentMethodEnum.VISA,
    )

    return payment




def test_add_payment(tmp_path):
    customer_repo, vehicle_repo, rental_repo, payment_repo = create_repositories(
        tmp_path
    )

    payment = create_payment(
        customer_repo,
        vehicle_repo,
        rental_repo,
    )

    result = payment_repo.add(payment)

    assert result == payment

    stored = payment_repo.get(str(payment.id))

    assert stored is not None
    assert stored.id == payment.id
    assert stored.amount == payment.amount
    assert stored.method == payment.method
    assert stored.status == payment.status
    assert stored.rental.id == payment.rental.id


def test_get_existing_payment(tmp_path):
    customer_repo, vehicle_repo, rental_repo, payment_repo = create_repositories(
        tmp_path
    )

    payment = create_payment(
        customer_repo,
        vehicle_repo,
        rental_repo,
    )

    payment_repo.add(payment)

    result = payment_repo.get(str(payment.id))

    assert result is not None
    assert result.id == payment.id
    assert result.amount == payment.amount
    assert result.method == payment.method
    assert result.status == payment.status
    assert result.rental.id == payment.rental.id


def test_get_missing_payment(tmp_path):
    _, _, _, payment_repo = create_repositories(tmp_path)

    result = payment_repo.get(
        "00000000-0000-0000-0000-000000000000"
    )

    assert result is None


def test_get_all_payments(tmp_path):
    customer_repo, vehicle_repo, rental_repo, payment_repo = create_repositories(
        tmp_path
    )

    payment1 = create_payment(
        customer_repo,
        vehicle_repo,
        rental_repo,
    )

    payment2 = create_payment(
        customer_repo,
        vehicle_repo,
        rental_repo,
    )

    payment_repo.add(payment1)
    payment_repo.add(payment2)

    result = payment_repo.get_all()

    assert len(result) == 2
    assert result[0].id == payment1.id
    assert result[1].id == payment2.id


def test_get_all_empty(tmp_path):
    _, _, _, payment_repo = create_repositories(tmp_path)

    result = payment_repo.get_all()

    assert result == []


def test_update_payment(tmp_path):
    customer_repo, vehicle_repo, rental_repo, payment_repo = create_repositories(
        tmp_path
    )

    payment = create_payment(
        customer_repo,
        vehicle_repo,
        rental_repo,
    )

    payment_repo.add(payment)

    payment.amount = 500.0
    payment.method = PaymentMethodEnum.CASH
    payment.status = PaymentStatusEnum.SUCCESS

    result = payment_repo.update(
        str(payment.id),
        payment,
    )

    assert result == payment

    stored = payment_repo.get(str(payment.id))

    assert stored is not None
    assert stored.amount == 500.0
    assert stored.method == PaymentMethodEnum.CASH
    assert stored.status == PaymentStatusEnum.SUCCESS


def test_remove_existing_payment(tmp_path):
    customer_repo, vehicle_repo, rental_repo, payment_repo = create_repositories(
        tmp_path
    )

    payment = create_payment(
        customer_repo,
        vehicle_repo,
        rental_repo,
    )

    payment_repo.add(payment)

    result = payment_repo.remove(str(payment.id))

    assert result is True
    assert payment_repo.get(str(payment.id)) is None


def test_remove_missing_payment(tmp_path):
    _, _, _, payment_repo = create_repositories(tmp_path)

    result = payment_repo.remove(
        "00000000-0000-0000-0000-000000000000"
    )

    assert result is False
