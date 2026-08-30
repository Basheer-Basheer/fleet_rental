import pytest
from datetime import datetime
from unittest.mock import Mock

from src.customer import Customer
from src.vehicle import Car, VehicleStatusEnum
from src.rental import Rental, RentalStatusEnum
from src.rental_service import RentalService
from src.payments.payment import PaymentMethodEnum

from src.exceptions import (
    RentalNotFoundError,
    VehicleNotAvailableError,
    CustomerNotFoundError,
)

from src.protocols.repository import Repository
from src.repositories.in_memory import InMemoryRepository


# ============================================================
# HELPERS
# ============================================================

def create_customer() -> Customer:
    return Customer(
        name="Basheer",
        email="basheer@gmail.com",
        phone="0501234567",
    )


def create_vehicle() -> Car:
    return Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )


def create_dependencies():
    rental_repository: Repository[Rental] = InMemoryRepository[Rental]()

    customer_service = Mock()
    vehicle_service = Mock()
    payment_service = Mock()
    notification_service = Mock()

    return (
        rental_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    )


def create_rental_service() -> RentalService:

    (
        rental_repository,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    ) = create_dependencies()

    return RentalService(
        rentals_repository=rental_repository,
        customer_service=customer_service,
        vehicle_service=vehicle_service,
        payment_service=payment_service,
        notification_service=notification_service,
    )


def configure_successful_dependencies(
    service: RentalService,
    customer: Customer,
    vehicle: Car,
):

    service.customer_service.get_customer.return_value = customer
    service.vehicle_service.get_vehicle.return_value = vehicle

    service.payment_service.process_payment.return_value = True


# ============================================================
# COMPLETE WORKFLOW
# ============================================================

def test_complete_rental_workflow():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        customer_id=str(customer.id),
        vehicle_id=str(vehicle.id),
        start_date=datetime(2026, 8, 23),
        end_date=datetime(2026, 8, 26),
        payment_method=PaymentMethodEnum.VISA,
    )

    assert isinstance(rental, Rental)

    assert rental.customer is customer
    assert rental.vehicle is vehicle

    assert rental.status == RentalStatusEnum.SUCCESS
    assert vehicle.status == VehicleStatusEnum.RENTED

    assert rental.price == vehicle.calculate_total_rate(days=3)

    assert rental in service.get_rentals()

    service.payment_service.process_payment.assert_called_once()

    service.notification_service.send_notification.assert_called_once()


# ============================================================
# PRICE
# ============================================================

def test_rental_price_is_calculated():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    expected_price = vehicle.calculate_total_rate(days=3)

    assert rental.price == expected_price


# ============================================================
# CUSTOMER SERVICE
# ============================================================

def test_missing_customer():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    service.customer_service.get_customer.side_effect = (
        CustomerNotFoundError("Customer not found")
    )

    service.vehicle_service.get_vehicle.return_value = vehicle

    with pytest.raises(CustomerNotFoundError):

        service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=datetime(2026, 8, 23),
            end_date=datetime(2026, 8, 26),
            payment_method=PaymentMethodEnum.VISA,
        )

    service.vehicle_service.get_vehicle.assert_not_called()
    service.payment_service.process_payment.assert_not_called()


# ============================================================
# VEHICLE SERVICE
# ============================================================

def test_missing_vehicle():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    service.customer_service.get_customer.return_value = customer

    service.vehicle_service.get_vehicle.side_effect = (
        Exception("Vehicle not found")
    )

    with pytest.raises(Exception):

        service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=str(vehicle.id),
            start_date=datetime(2026, 8, 23),
            end_date=datetime(2026, 8, 26),
            payment_method=PaymentMethodEnum.VISA,
        )

    service.payment_service.process_payment.assert_not_called()


# ============================================================
# VEHICLE AVAILABILITY
# ============================================================

def test_unavailable_vehicle():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    vehicle.change_status(VehicleStatusEnum.RENTED)

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    with pytest.raises(VehicleNotAvailableError):

        service.add_rental(
            str(customer.id),
            str(vehicle.id),
            datetime(2026, 8, 23),
            datetime(2026, 8, 26),
            PaymentMethodEnum.VISA,
        )

    service.payment_service.process_payment.assert_not_called()
    service.notification_service.send_notification.assert_not_called()


# ============================================================
# INVALID CUSTOMER ID
# ============================================================

def test_invalid_customer_id_type():

    service = create_rental_service()

    vehicle = create_vehicle()

    with pytest.raises(TypeError):

        service.add_rental(
            customer_id=123,
            vehicle_id=str(vehicle.id),
            start_date=datetime(2026, 8, 23),
            end_date=datetime(2026, 8, 26),
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# INVALID VEHICLE ID
# ============================================================

def test_invalid_vehicle_id_type():

    service = create_rental_service()

    customer = create_customer()

    with pytest.raises(TypeError):

        service.add_rental(
            customer_id=str(customer.id),
            vehicle_id=123,
            start_date=datetime(2026, 8, 23),
            end_date=datetime(2026, 8, 26),
            payment_method=PaymentMethodEnum.VISA,
        )


# ============================================================
# INVALID DATES
# ============================================================

def test_invalid_dates():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    with pytest.raises(ValueError):

        service.add_rental(
            str(customer.id),
            str(vehicle.id),
            datetime(2026, 8, 26),
            datetime(2026, 8, 23),
            PaymentMethodEnum.VISA,
        )

    service.customer_service.get_customer.assert_not_called()
    service.vehicle_service.get_vehicle.assert_not_called()
    service.payment_service.process_payment.assert_not_called()


def test_same_dates():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    date = datetime(2026, 8, 23)

    with pytest.raises(ValueError):

        service.add_rental(
            str(customer.id),
            str(vehicle.id),
            date,
            date,
            PaymentMethodEnum.VISA,
        )


# ============================================================
# PAYMENT
# ============================================================

def test_failed_payment():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    service.payment_service.process_payment.return_value = False

    result = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    assert result is False

    assert vehicle.status == VehicleStatusEnum.AVAILABLE

    assert service.get_rentals() == []

    service.notification_service.send_notification.assert_not_called()


def test_payment_receives_correct_payment():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    service.payment_service.process_payment.assert_called_once()

    payment = (
        service.payment_service
        .process_payment
        .call_args.kwargs["payment"]
    )

    assert payment.rental is rental
    assert payment.amount == rental.price
    assert payment.method == PaymentMethodEnum.VISA


# ============================================================
# NOTIFICATION
# ============================================================

def test_notification_is_sent_after_successful_payment():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    service.notification_service.send_notification.assert_called_once()

    message = (
        service.notification_service
        .send_notification
        .call_args.args[0]
    )

    assert customer.name in message
    assert vehicle.model in message
    assert str(rental.price) in message


def test_notification_failure():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    service.notification_service.send_notification.side_effect = (
        Exception("Notification failed")
    )

    with pytest.raises(Exception, match="Notification failed"):

        service.add_rental(
            str(customer.id),
            str(vehicle.id),
            datetime(2026, 8, 23),
            datetime(2026, 8, 26),
            PaymentMethodEnum.VISA,
        )

    # Payment succeeded before notification
    service.payment_service.process_payment.assert_called_once()


# ============================================================
# GET RENTAL
# ============================================================

def test_get_rental_success():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    result = service.get_rental(str(rental.id))

    assert result is rental


def test_get_rental_invalid_type():

    service = create_rental_service()

    with pytest.raises(TypeError):

        service.get_rental(123)


def test_get_rental_invalid_uuid():

    service = create_rental_service()

    with pytest.raises(ValueError):

        service.get_rental("hello")


def test_get_rental_not_found():

    service = create_rental_service()

    fake_id = "550e8400-e29b-41d4-a716-446655440000"

    with pytest.raises(RentalNotFoundError):

        service.get_rental(fake_id)


# ============================================================
# GET RENTALS
# ============================================================

def test_get_rentals_empty():

    service = create_rental_service()

    assert service.get_rentals() == []


def test_get_rentals():

    service = create_rental_service()

    customer = create_customer()

    vehicle1 = create_vehicle()
    vehicle2 = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle1,
    )

    rental1 = service.add_rental(
        str(customer.id),
        str(vehicle1.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    configure_successful_dependencies(
        service,
        customer,
        vehicle2,
    )

    rental2 = service.add_rental(
        str(customer.id),
        str(vehicle2.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    rentals = service.get_rentals()

    assert len(rentals) == 2
    assert rental1 in rentals
    assert rental2 in rentals


# ============================================================
# RETURN VEHICLE
# ============================================================

def test_return_vehicle_success():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    service.return_vehicle(str(rental.id))

    assert rental.status == RentalStatusEnum.FINISHED
    assert vehicle.status == VehicleStatusEnum.AVAILABLE


def test_return_vehicle_not_found():

    service = create_rental_service()

    fake_id = "550e8400-e29b-41d4-a716-446655440000"

    with pytest.raises(RentalNotFoundError):

        service.return_vehicle(fake_id)


# ============================================================
# CALCULATE PRICE
# ============================================================

def test_calculate_price():

    service = create_rental_service()

    customer = create_customer()
    vehicle = create_vehicle()

    configure_successful_dependencies(
        service,
        customer,
        vehicle,
    )

    rental = service.add_rental(
        str(customer.id),
        str(vehicle.id),
        datetime(2026, 8, 23),
        datetime(2026, 8, 26),
        PaymentMethodEnum.VISA,
    )

    price = service.calculate_price(str(rental.id))

    assert price == rental.price


def test_calculate_price_not_found():

    service = create_rental_service()

    fake_id = "550e8400-e29b-41d4-a716-446655440000"

    with pytest.raises(RentalNotFoundError):

        service.calculate_price(fake_id)