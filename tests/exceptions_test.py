import pytest

from src.exceptions import (
    CustomerNotFoundError,
    VehicleNotFoundError,
    RentalNotFoundError,
    VehicleNotAvailableError,
    InvalidRentalDatesError,
    InvalidCustomerError,
    InvalidVehicleError,
    InvalidPaymentError,
    InvalidNotificationError,
)


def test_customer_not_found_error():
    with pytest.raises(CustomerNotFoundError):
        raise CustomerNotFoundError("Customer not found")


def test_vehicle_not_found_error():
    with pytest.raises(VehicleNotFoundError):
        raise VehicleNotFoundError("Vehicle not found")


def test_rental_not_found_error():
    with pytest.raises(RentalNotFoundError):
        raise RentalNotFoundError("Rental not found")


def test_vehicle_not_available_error():
    with pytest.raises(VehicleNotAvailableError):
        raise VehicleNotAvailableError("Vehicle is not available")


def test_invalid_rental_dates_error():
    with pytest.raises(InvalidRentalDatesError):
        raise InvalidRentalDatesError("Invalid rental dates")


def test_invalid_customer_error():
    with pytest.raises(InvalidCustomerError):
        raise InvalidCustomerError("Invalid customer")


def test_invalid_vehicle_error():
    with pytest.raises(InvalidVehicleError):
        raise InvalidVehicleError("Invalid vehicle")


def test_invalid_payment_error():
    with pytest.raises(InvalidPaymentError):
        raise InvalidPaymentError("Invalid payment")


def test_invalid_notification_error():
    with pytest.raises(InvalidNotificationError):
        raise InvalidNotificationError("Invalid notification")