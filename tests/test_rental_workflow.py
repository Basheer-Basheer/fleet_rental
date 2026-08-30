import datetime
from unittest.mock import Mock

import pytest

from src.customer import Customer
from src.customer_service import CustomerService
from src.exceptions import VehicleNotAvailableError, CustomerNotFoundError
from src.notifications.notification_service import NotificationService
from src.payments.payment import PaymentMethodEnum
from src.protocols.payment_processor_protocol import PaymentService
from src.protocols.repository import Repository
from src.rental import Rental, RentalStatusEnum
from src.rental_service import RentalService
from src.vehicle import Car, VehicleStatusEnum
from src.vehicle_service import VehicleService
from src.repositories.in_memory import InMemoryRepository


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture
def customer():
    return Customer(
        name="John Doe",
        email="john@test.com",
        phone="0500000000",
    )


@pytest.fixture
def vehicle():
    return Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )


@pytest.fixture
def customer_repository():
    return InMemoryRepository[Customer]()


@pytest.fixture
def vehicle_repository():
    return InMemoryRepository[Car]()


@pytest.fixture
def rental_repository():
    return InMemoryRepository[Rental]()


@pytest.fixture
def customer_service(customer_repository):
    return CustomerService(customer_repository)


@pytest.fixture
def vehicle_service(vehicle_repository):
    return VehicleService(vehicle_repository)


@pytest.fixture
def payment_service():
    service = Mock(spec=PaymentService)
    service.process_payment.return_value = True
    return service


@pytest.fixture
def notification_service():
    service = Mock(spec=NotificationService)
    service.send_notification.return_value = None
    return service


@pytest.fixture
def rental_service(
    rental_repository,
    customer_service,
    vehicle_service,
    payment_service,
    notification_service,
):
    return RentalService(
        rentals_repository=rental_repository,
        customer_service=customer_service,
        vehicle_service=vehicle_service,
        payment_service=payment_service,
        notification_service=notification_service,
    )


@pytest.fixture
def setup_data(
    customer_repository,
    vehicle_repository,
    customer,
    vehicle,
):
    customer_repository.add(customer)
    vehicle_repository.add(vehicle)

    return customer, vehicle


# ============================================================
# SUCCESSFUL WORKFLOW
# ============================================================

def test_successful_rental_workflow(
    rental_service,
    setup_data,
    payment_service,
    notification_service,
):
    customer, vehicle = setup_data

    rental = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime.datetime(2026, 8, 26),
        end_date=datetime.datetime(2026, 8, 28),
        payment_method=PaymentMethodEnum.VISA,
    )

    assert isinstance(rental, Rental)

    assert rental.customer is customer
    assert rental.vehicle is vehicle

    assert rental.price > 0

    assert rental.status is RentalStatusEnum.SUCCESS

    assert vehicle.status is VehicleStatusEnum.RENTED

    payment_service.process_payment.assert_called_once()

    notification_service.send_notification.assert_called_once()


# ============================================================
# UNAVAILABLE VEHICLE
# ============================================================

def test_rental_with_unavailable_vehicle(
    rental_service,
    setup_data,
):
    customer, vehicle = setup_data

    vehicle.change_status(VehicleStatusEnum.RENTED)

    with pytest.raises(VehicleNotAvailableError):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=datetime.datetime(2026, 8, 26),
            end_date=datetime.datetime(2026, 8, 28),
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# INVALID DATES
# ============================================================

def test_rental_with_invalid_dates(
    rental_service,
    setup_data,
):
    customer, vehicle = setup_data

    with pytest.raises(ValueError):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=datetime.datetime(2026, 8, 28),
            end_date=datetime.datetime(2026, 8, 26),
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# FAILED PAYMENT
# ============================================================

def test_rental_with_failed_payment(
    rental_service,
    setup_data,
    payment_service,
    notification_service,
):
    customer, vehicle = setup_data

    payment_service.process_payment.return_value = False

    result = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime.datetime(2026, 8, 26),
        end_date=datetime.datetime(2026, 8, 28),
        payment_method=PaymentMethodEnum.VISA,
    )

    assert result is False

    assert vehicle.status is VehicleStatusEnum.AVAILABLE

    notification_service.send_notification.assert_not_called()


# ============================================================
# NOTIFICATION FAILURE
# ============================================================

def test_notification_failure(
    rental_service,
    setup_data,
    notification_service,
):
    customer, vehicle = setup_data

    notification_service.send_notification.side_effect = RuntimeError(
        "Notification failed"
    )

    with pytest.raises(RuntimeError, match="Notification failed"):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=datetime.datetime(2026, 8, 26),
            end_date=datetime.datetime(2026, 8, 28),
            payment_method=PaymentMethodEnum.VISA,
        )

    assert vehicle.status is VehicleStatusEnum.RENTED


# ============================================================
# MISSING CUSTOMER
# ============================================================

def test_missing_customer(
    rental_service,
    vehicle_repository,
    vehicle,
):
    vehicle_repository.add(vehicle)

    with pytest.raises(CustomerNotFoundError):
        rental_service.add_rental(
            customer_id="00000000-0000-0000-0000-000000000000",
            vehicle_id=str(vehicle.id),
            start_date=datetime.datetime(2026, 8, 26),
            end_date=datetime.datetime(2026, 8, 28),
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# MISSING VEHICLE
# ============================================================

def test_missing_vehicle(
    rental_service,
    customer_repository,
    customer,
):
    customer_repository.add(customer)

    with pytest.raises(Exception):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id="00000000-0000-0000-0000-000000000000",
            start_date=datetime.datetime(2026, 8, 26),
            end_date=datetime.datetime(2026, 8, 28),
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# PAYMENT RECEIVES CORRECT PAYMENT OBJECT
# ============================================================

def test_payment_receives_correct_payment(
    rental_service,
    setup_data,
    payment_service,
):
    customer, vehicle = setup_data

    rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime.datetime(2026, 8, 26),
        end_date=datetime.datetime(2026, 8, 28),
        payment_method=PaymentMethodEnum.VISA,
    )

    payment = payment_service.process_payment.call_args.kwargs["payment"]

    assert payment.rental.customer is customer
    assert payment.rental.vehicle is vehicle
    assert payment.amount > 0
    assert payment.method is PaymentMethodEnum.VISA


# ============================================================
# NOTIFICATION RECEIVES CORRECT MESSAGE
# ============================================================

def test_notification_receives_correct_message(
    rental_service,
    setup_data,
    notification_service,
):
    customer, vehicle = setup_data

    rental = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime.datetime(2026, 8, 26),
        end_date=datetime.datetime(2026, 8, 28),
        payment_method=PaymentMethodEnum.VISA,
    )

    message = notification_service.send_notification.call_args.args[0]

    assert customer.name in message
    assert vehicle.model in message
    assert str(rental.price) in message


# ============================================================
# PAYMENT FAILURE MUST NOT SAVE RENTAL
# ============================================================

def test_failed_payment_does_not_save_rental(
    rental_service,
    setup_data,
    payment_service,
    rental_repository,
):
    customer, vehicle = setup_data

    payment_service.process_payment.return_value = False

    result = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime.datetime(2026, 8, 26),
        end_date=datetime.datetime(2026, 8, 28),
        payment_method=PaymentMethodEnum.VISA,
    )

    assert result is False
    assert rental_repository.get_all() == []


# ============================================================
# SUCCESSFUL RENTAL MUST BE SAVED
# ============================================================

def test_successful_rental_is_saved(
    rental_service,
    setup_data,
    rental_repository,
):
    customer, vehicle = setup_data

    rental = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime.datetime(2026, 8, 26),
        end_date=datetime.datetime(2026, 8, 28),
        payment_method=PaymentMethodEnum.VISA,
    )

    rentals = rental_repository.get_all()

    assert len(rentals) == 1
    assert rentals[0] is rental