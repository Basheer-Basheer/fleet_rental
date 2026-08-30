
import datetime
from unittest.mock import Mock

import pytest

from src.customer import Customer
from src.customer_service import CustomerService
from src.exceptions import (
    RentalNotFoundError,
    VehicleNotAvailableError,
)
from src.notifications.notification_service import NotificationService
from src.payments.payment import PaymentMethodEnum
from src.protocols.repository import Repository
from src.rental import Rental, RentalStatusEnum
from src.rental_service import RentalService
from src.vehicle import Car, VehicleStatusEnum
from src.vehicle_service import VehicleService




# ============================================================
# Helpers
# ============================================================


def create_services():
    """
    Create all dependencies needed by RentalService.

    PaymentService and NotificationService are mocked because
    Phase 16 focuses on testing the complete workflow and
    interaction between services.
    """

    rental_repository = Mock(spec=Repository)

    customer_repository = Mock(spec=Repository)
    vehicle_repository = Mock(spec=Repository)

    customer_service = CustomerService(customer_repository)
    vehicle_service = VehicleService(vehicle_repository)

    payment_service = Mock()
    notification_service = Mock()

    rental_service = RentalService(
        rentals_repository=rental_repository,
        customer_service=customer_service,
        vehicle_service=vehicle_service,
        payment_service=payment_service,
        notification_service=notification_service,
    )

    return (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    )


def create_customer() -> Customer:
    return Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )


def create_vehicle() -> Car:
    return Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )


def create_dates():
    start_date = datetime.datetime(2026, 8, 27, 10, 0)
    end_date = datetime.datetime(2026, 8, 29, 10, 0)

    return start_date, end_date


# ============================================================
# Successful Workflow
# ============================================================


def test_successful_complete_rental_workflow():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repository.get.return_value = customer
    vehicle_repository.get.return_value = vehicle

    payment_service.process_payment.return_value = True

    start_date, end_date = create_dates()

    result = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=start_date,
        end_date=end_date,
        payment_method=PaymentMethodEnum.VISA,
    )

    # Rental should be returned
    assert isinstance(result, Rental)

    # Rental should contain correct customer and vehicle
    assert result.customer is customer
    assert result.vehicle is vehicle

    # Two rental days
    assert result.price == 220.0

    # Rental should become successful
    assert result.status is RentalStatusEnum.SUCCESS

    # Vehicle should become rented
    assert vehicle.status is VehicleStatusEnum.RENTED

    # Payment service should be called once
    payment_service.process_payment.assert_called_once()

    # Rental should be saved
    rental_repository.add.assert_called_once_with(result)

    # Notification should be sent
    notification_service.send_notification.assert_called_once()


# ============================================================
# Missing Customer
# ============================================================


def test_rental_fails_when_customer_does_not_exist():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer_repository.get.return_value = None

    vehicle = create_vehicle()
    vehicle_repository.get.return_value = vehicle

    start_date, end_date = create_dates()

    with pytest.raises(Exception):
        rental_service.add_rental(
            customer_id="missing-customer",
            vehicle_id=str(vehicle.id),
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )

    payment_service.process_payment.assert_not_called()
    rental_repository.add.assert_not_called()
    notification_service.send_notification.assert_not_called()


# ============================================================
# Missing Vehicle
# ============================================================


def test_rental_fails_when_vehicle_does_not_exist():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer = create_customer()

    customer_repository.get.return_value = customer
    vehicle_repository.get.return_value = None

    start_date, end_date = create_dates()

    with pytest.raises(Exception):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id="missing-vehicle",
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )

    payment_service.process_payment.assert_not_called()
    rental_repository.add.assert_not_called()
    notification_service.send_notification.assert_not_called()


# ============================================================
# Vehicle Unavailable
# ============================================================


def test_rental_fails_when_vehicle_is_unavailable():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer = create_customer()

    vehicle = create_vehicle()
    vehicle.change_status(VehicleStatusEnum.RENTED)

    customer_repository.get.return_value = customer
    vehicle_repository.get.return_value = vehicle

    start_date, end_date = create_dates()

    with pytest.raises(VehicleNotAvailableError):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )

    payment_service.process_payment.assert_not_called()
    rental_repository.add.assert_not_called()
    notification_service.send_notification.assert_not_called()


# ============================================================
# Invalid Dates
# ============================================================


def test_rental_fails_when_end_date_is_before_start_date():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repository.get.return_value = customer
    vehicle_repository.get.return_value = vehicle

    start_date = datetime.datetime(2026, 8, 29, 10, 0)
    end_date = datetime.datetime(2026, 8, 27, 10, 0)

    with pytest.raises(ValueError, match="End date must be after start date"):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )

    customer_repository.get.assert_not_called()
    vehicle_repository.get.assert_not_called()
    payment_service.process_payment.assert_not_called()
    rental_repository.add.assert_not_called()
    notification_service.send_notification.assert_not_called()


def test_rental_fails_when_end_date_equals_start_date():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    start_date = datetime.datetime(2026, 8, 27, 10, 0)
    end_date = datetime.datetime(2026, 8, 27, 10, 0)

    with pytest.raises(
        ValueError,
        match="End date must be after start date",
    ):
        rental_service.add_rental(
            customer_id="customer-id",
            vehicle_id="vehicle-id",
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )

    payment_service.process_payment.assert_not_called()
    rental_repository.add.assert_not_called()
    notification_service.send_notification.assert_not_called()
# ============================================================
# Payment Failure
# ============================================================


def test_rental_fails_when_payment_fails():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repository.get.return_value = customer
    vehicle_repository.get.return_value = vehicle

    payment_service.process_payment.return_value = False

    start_date, end_date = create_dates()

    result = rental_service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=start_date,
        end_date=end_date,
        payment_method=PaymentMethodEnum.VISA,
    )

    assert result is False

    # Vehicle must remain available
    assert vehicle.status is VehicleStatusEnum.AVAILABLE

    # No rental should be stored
    rental_repository.add.assert_not_called()

    # No notification should be sent
    notification_service.send_notification.assert_not_called()

    # Payment must have been attempted
    payment_service.process_payment.assert_called_once()


# ============================================================
# Notification Failure
# ============================================================


def test_notification_failure_after_successful_payment():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_services()

    customer = create_customer()
    vehicle = create_vehicle()

    customer_repository.get.return_value = customer
    vehicle_repository.get.return_value = vehicle

    payment_service.process_payment.return_value = True

    notification_service.send_notification.side_effect = Exception(
        "Notification failed"
    )

    start_date, end_date = create_dates()

    with pytest.raises(Exception, match="Notification failed"):
        rental_service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )

    # Payment happened
    payment_service.process_payment.assert_called_once()

    # Rental was saved before notification
    rental_repository.add.assert_called_once()

    # Vehicle was changed to rented
    assert vehicle.status is VehicleStatusEnum.RENTED

    # Notification was attempted
    notification_service.send_notification.assert_called_once()


# ============================================================
# Type Validation
# ============================================================


def test_customer_id_must_be_string():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        payment_service,
        notification_service,
        *_
    ) = create_services()

    start_date, end_date = create_dates()

    with pytest.raises(TypeError):
        rental_service.add_rental(
            customer_id=123,
            vehicle_id="vehicle-id",
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )


def test_vehicle_id_must_be_string():
    (
        rental_service,
        rental_repository,
        customer_repository,
        vehicle_repository,
        payment_service,
        notification_service,
        *_
    ) = create_services()

    start_date, end_date = create_dates()

    with pytest.raises(TypeError):
        rental_service.add_rental(
            customer_id="customer-id",
            vehicle_id=123,
            start_date=start_date,
            end_date=end_date,
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# get_rental()
# ============================================================


def test_get_rental_success():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    rental = Mock(spec=Rental)

    rental_repository.get.return_value = rental

    result = rental_service.get_rental("rental-id")

    assert result is rental

    rental_repository.get.assert_called_once_with("rental-id")


def test_get_rental_not_found():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    rental_repository.get.return_value = None

    with pytest.raises(RentalNotFoundError):
        rental_service.get_rental("missing-rental")

    rental_repository.get.assert_called_once_with("missing-rental")


def test_get_rental_id_must_be_string():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    with pytest.raises(TypeError):
        rental_service.get_rental(123)


# ============================================================
# get_rentals()
# ============================================================


def test_get_rentals_returns_all_rentals():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    rentals = [
        Mock(spec=Rental),
        Mock(spec=Rental),
    ]

    rental_repository.get_all.return_value = rentals

    result = rental_service.get_rentals()

    assert result == rentals

    rental_repository.get_all.assert_called_once()


# ============================================================
# return_vehicle()
# ============================================================


def test_return_vehicle_success():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    customer = create_customer()
    vehicle = create_vehicle()

    vehicle.change_status(VehicleStatusEnum.RENTED)

    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime.datetime(2026, 8, 27, 10, 0),
        end_date=datetime.datetime(2026, 8, 29, 10, 0),
    )

    rental.change_status(RentalStatusEnum.SUCCESS)

    rental_repository.get.return_value = rental

    rental_service.return_vehicle(str(rental.id))

    assert rental.status is RentalStatusEnum.FINISHED
    assert vehicle.status is VehicleStatusEnum.AVAILABLE

    rental_repository.get.assert_called_once_with(str(rental.id))


def test_return_vehicle_rental_not_found():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    rental_repository.get.return_value = None

    with pytest.raises(RentalNotFoundError):
        rental_service.return_vehicle("missing-rental")


# ============================================================
# calculate_price()
# ============================================================


def test_calculate_price_success():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    rental = Mock(spec=Rental)
    rental.price = 250.0

    rental_repository.get.return_value = rental

    result = rental_service.calculate_price("rental-id")

    assert result == 250.0

    rental_repository.get.assert_called_once_with("rental-id")


def test_calculate_price_rental_not_found():
    (
        rental_service,
        rental_repository,
        *_
    ) = create_services()

    rental_repository.get.return_value = None

    with pytest.raises(RentalNotFoundError):
        rental_service.calculate_price("missing-rental")
