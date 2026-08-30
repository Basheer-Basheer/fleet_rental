



from src.customer import Customer
from src.exceptions import CustomerNotFoundError, InvalidNotificationError
from src.notifications.notification_protocol import NotificationProtocol


class NotificationService:
    def __init__(self, notification : NotificationProtocol):
        if notification is None:
            raise InvalidNotificationError(
                "Notification dependency cannot be None"
            )
        self.notification = notification
        


    def send_notification(self, message : str, reciever:Customer)-> None:
        if not isinstance(message,(str, int)) or  message.strip() == "":
            raise ValueError("Please insert a valid message ... ")
        if not isinstance(reciever, Customer):
            raise CustomerNotFoundError("Please insert a valid customer ..... ")

        self.notification.send(message=message, reciever=reciever)


    
        