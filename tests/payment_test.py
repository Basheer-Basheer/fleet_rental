import datetime

import pytest

from src.rental import Rental, RentalStatusEnum
from src.vehicle import *
from src.customer import Customer
from src.payments.payment import Payment, PaymentMethodEnum
from datetime import timedelta
from src.protocols.payment_processor_protocol import(
    VISAPaymentProcessor,
    CashPaymentProcessor,
    FakePaymentProcessor,
    PaymentService,
)

def create_payment_test():
    customer = Customer(
        "basheer",
        "b@gmail.com",
        "0586450040"
    )

    car = Car(
        "toyota",
        "camri",
        150.0
    )

    rental = Rental(
        customer=customer,
        vehicle=car,
        start_date=datetime.datetime.now(),
        end_date= datetime.datetime.now() + timedelta(days=6)
    )
    days = (rental.end_date - rental.start_date).days
    rental.price = rental.vehicle.calculate_total_rate(days=days)
    rental.vehicle.change_status(VehicleStatusEnum.RENTED)
    rental.change_status(RentalStatusEnum.SUCCESS)

    payment = Payment(
        rental=rental,
        amount=rental.price,
        method=PaymentMethodEnum.CASH,
    )

    assert isinstance(payment, Payment)
    assert payment.rental.customer is customer
    assert payment.amount == rental.price



import pytest

from src.payments.payment import (
    Payment,
    PaymentMethodEnum,
    PaymentStatusEnum,
)

from src.protocols.payment_processor_protocol import (
    PaymentProcessorProtocol,
)



# ============================================================
# Fixtures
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
def rental(customer, vehicle):
    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date="2026-08-26",
        end_date="2026-08-28",
    )
    rental .price = 100
    return rental


@pytest.fixture
def visa_payment(rental):
    return Payment(
        rental=rental,
        amount=200.0,
        method=PaymentMethodEnum.VISA,
    )


@pytest.fixture
def cash_payment(rental):
    return Payment(
        rental=rental,
        amount=200.0,
        method=PaymentMethodEnum.CASH,
    )


# ============================================================
# Payment Model
# ============================================================

def test_create_payment(visa_payment, rental):
    assert visa_payment.rental is rental
    assert visa_payment.amount == 200.0
    assert visa_payment.method is PaymentMethodEnum.VISA


def test_payment_has_default_pending_status(visa_payment):
    assert visa_payment.status is PaymentStatusEnum.PENDING


def test_payment_generates_id(visa_payment):
    assert visa_payment.id is not None


def test_payment_generates_created_at(visa_payment):
    assert visa_payment.created_at is not None


def test_payment_invalid_rental():
    with pytest.raises(TypeError):
        Payment(
            rental="invalid",
            amount=200.0,
            method=PaymentMethodEnum.VISA,
        )


@pytest.mark.parametrize(
    "amount",
    ["200", None, [], {}],
)
def test_payment_invalid_amount(rental, amount):
    with pytest.raises(TypeError):
        Payment(
            rental=rental,
            amount=amount,
            method=PaymentMethodEnum.VISA,
        )


def test_payment_invalid_method(rental):
    with pytest.raises(TypeError):
        Payment(
            rental=rental,
            amount=200.0,
            method="VISA",
        )


# ============================================================
# PaymentProcessor Protocol
# ============================================================

def test_card_processor_implements_protocol():
    processor = VISAPaymentProcessor()

    assert isinstance(processor, PaymentProcessorProtocol)


def test_cash_processor_implements_protocol():
    processor = CashPaymentProcessor()

    assert isinstance(processor, PaymentProcessorProtocol)


def test_fake_processor_implements_protocol():
    processor = FakePaymentProcessor()

    assert isinstance(processor, PaymentProcessorProtocol)


# ============================================================
# CardPaymentProcessor
# ============================================================

def test_card_payment_success(visa_payment):
    processor = VISAPaymentProcessor()

    result = processor.process(visa_payment)

    assert result is True


def test_card_payment_rejects_cash_payment(cash_payment):
    processor = VISAPaymentProcessor()

    with pytest.raises(ValueError):
        processor.process(cash_payment)


# ============================================================
# CashPaymentProcessor
# ============================================================

def test_cash_payment_success(cash_payment):
    processor = CashPaymentProcessor()

    result = processor.process(cash_payment)

    assert result is True


def test_cash_payment_rejects_visa_payment(visa_payment):
    processor = CashPaymentProcessor()

    with pytest.raises(ValueError):
        processor.process(visa_payment)


# ============================================================
# FakePaymentProcessor
# ============================================================

def test_fake_payment_processor_returns_true(visa_payment):
    processor = FakePaymentProcessor()

    result = processor.process(visa_payment)

    assert result is True


# ============================================================
# PaymentService
# ============================================================

def test_payment_service_with_fake_processor(visa_payment):
    processor = FakePaymentProcessor()

    service = PaymentService(processor)

    result = service.process_payment(visa_payment)

    assert result is True


def test_payment_service_with_card_processor(visa_payment):
    processor = VISAPaymentProcessor()

    service = PaymentService(processor)

    result = service.process_payment(visa_payment)

    assert result is True


def test_payment_service_with_cash_processor(cash_payment):
    processor = CashPaymentProcessor()

    service = PaymentService(processor)

    result = service.process_payment(cash_payment)

    assert result is True

