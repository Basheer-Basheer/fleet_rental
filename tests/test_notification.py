from src.customer import Customer
from src.exceptions import CustomerNotFoundError, InvalidNotificationError
from src.notifications.emailnotification import EmailNotification
from src.notifications.notification_service import NotificationService
from src.notifications.smsnotification import SmsNotification
from src.notifications.pushnotification import PushNotification
from src.notifications.whatsappnotification import WhatsAppNotification
from unittest.mock import Mock
import pytest

def test_email_notification():
    customer = Customer(
        name="Raouf",
        email="raouf@test.com",
        phone="0500000000",
    )

    notification = EmailNotification()

    notification.send(
        message="Your car is ready",
        reciever=customer,
    )


def test_sms_notification():
    customer = Customer(
        name="Raouf",
        email="raouf@test.com",
        phone="0500000000",
    )

    notification = SmsNotification()

    notification.send(
        message="Your car is ready",
        reciever=customer,
    )


def test_push_notification():
    customer = Customer(
        name="Raouf",
        email="raouf@test.com",
        phone="0500000000",
    )

    notification = PushNotification()

    notification.send(
        message="Your car is ready",
        reciever=customer,
    )


def test_whatsapp_notification():
    customer = Customer(
        name="Raouf",
        email="raouf@test.com",
        phone="0500000000",
    )

    notification = WhatsAppNotification()

    notification.send(
        message="Your car is ready",
        reciever=customer,
    )




def test_notification_service():
    customer = Customer(
        name="basheer",
        email="raouf@test.com",
        phone="0500000000",
    )

    mock_notification = Mock()

    service = NotificationService(mock_notification)
    service.send_notification("hello its first mock ... ", customer)

    mock_notification.send.assert_called_once_with(
    message="hello its first mock ... ",
    reciever=customer
    )


def test_notification_service_empty_message():
    customer = Customer(
        name="basheer",
        email="raouf@test.com",
        phone="0500000000",
    )

    mock_notification = Mock()
    service = NotificationService(mock_notification)

    with pytest.raises(ValueError):
        service.send_notification("", customer)


def test_notification_service_invalid_receiver():
    mock_notification = Mock()
    service = NotificationService(mock_notification)


    with pytest.raises(CustomerNotFoundError):
        service.send_notification(
        message="hello",
        reciever="not a customer",
    )

    

def test_notification_service_none_dependency():
    with pytest.raises(InvalidNotificationError):
        NotificationService(None)

def test_notification_service_none_dependency():
    with pytest.raises(InvalidNotificationError):
        NotificationService(None)


def test_new_notification_type():

    class TelegramNotification:
        def send(self, message: str, reciever: Customer) -> None:
            print(f"sending telegram {message} to {reciever.name}")

    customer = Customer(
        name="basheer",
        email="raouf@test.com",
        phone="0500000000",
    )

    notification = TelegramNotification()

    service = NotificationService(notification)

    service.send_notification(
        message="Hello from Telegram",
        reciever=customer,
    )