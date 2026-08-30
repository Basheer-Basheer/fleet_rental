import datetime
from datetime import timedelta
from uuid import UUID
from unittest.mock import Mock

from src.customer import Customer
from src.vehicle import Car
from src.rental import Rental
from src.payments.payment import (
    Payment,
    PaymentMethodEnum,
    PaymentStatusEnum,
)
from src.protocols.payment_processor_protocol import (
    PaymentProcessorProtocol,
    VISAPaymentProcessor,
    CashPaymentProcessor,
    FakePaymentProcessor,
    PaymentService,
)


def create_payment() -> Payment:
    customer = Customer(
        "basheer",
        "b@gmail.com",
        "0586450040",
    )

    car = Car(
        "toyota",
        "camry",
        150,
    )

    rental = Rental(
        customer=customer,
        vehicle=car,
        start_date=datetime.datetime.now(),
        end_date=datetime.datetime.now() + timedelta(days=6),
    )

    return Payment(
        rental=rental,
        amount=900,
        method=PaymentMethodEnum.CASH,
    )

def create_payment_visa() -> Payment:
    customer = Customer(
        "basheer",
        "b@gmail.com",
        "0586450040",
    )

    car = Car(
        "toyota",
        "camry",
        150,
    )

    rental = Rental(
        customer=customer,
        vehicle=car,
        start_date=datetime.datetime.now(),
        end_date=datetime.datetime.now() + timedelta(days=6),
    )

    return Payment(
        rental=rental,
        amount=900,
        method=PaymentMethodEnum.VISA,
    )


# ==================================================
# PAYMENT MODEL
# ==================================================


def test_create_payment():
    payment = create_payment()

    assert isinstance(payment, Payment)
    assert isinstance(payment.id, UUID)
    assert payment.rental is not None
    assert payment.amount == 900
    assert payment.method is PaymentMethodEnum.CASH
    assert payment.status is PaymentStatusEnum.PENDING
    assert isinstance(payment.created_at, str)


# ==================================================
# PAYMENT PROCESSORS
# ==================================================


def test_card_payment_processor():
    payment = create_payment()
    payment.method = PaymentMethodEnum.VISA

    processor = VISAPaymentProcessor()
    payment_service = PaymentService(processor)

    result = payment_service.process_payment(payment)

    assert result is True


def test_cash_payment_processor():
    payment = create_payment()
   
    processor = CashPaymentProcessor()
    payment_service = PaymentService(processor)

    result = payment_service.process_payment(payment)

    assert result is True


def test_fake_payment_processor():
    payment = create_payment()
   
    processor = FakePaymentProcessor()
    payment_service = PaymentService(processor)

    result = payment_service.process_payment(payment)

    assert result is True


# ==================================================
# PROTOCOL / STRUCTURAL TYPING
# ==================================================


def test_card_processor_matches_protocol():
    processor = VISAPaymentProcessor()

    assert isinstance(processor, PaymentProcessorProtocol)


# ==================================================
# PAYMENT SERVICE
# ==================================================


def test_payment_service():
    payment = create_payment_visa()

    processor = VISAPaymentProcessor()

    service = PaymentService(processor)

    result = service.process_payment(payment)

    assert result is True


# ==================================================
# PAYMENT SERVICE + MOCK
# ==================================================


def test_payment_service_with_mock():
    payment = create_payment()

    mock_processor = Mock(spec=PaymentProcessorProtocol)

    mock_processor.process.return_value = True

    service = PaymentService(mock_processor)

    result = service.process_payment(payment)

    assert result is True

    mock_processor.process.assert_called_once_with(
        payment=payment
    )


# ==================================================
# FAILED PAYMENT
# ==================================================


def test_payment_service_failed_payment():
    payment = create_payment()

    mock_processor = Mock(spec=PaymentProcessorProtocol)

    mock_processor.process.return_value = False

    service = PaymentService(mock_processor)

    result = service.process_payment(payment)

    assert result is False

    mock_processor.process.assert_called_once_with(
        payment=payment
    )


    # =====================================


    # -------------------------------------


