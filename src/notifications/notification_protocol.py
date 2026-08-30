from typing import Protocol

from src.customer import Customer



class NotificationProtocol(Protocol):
    def send(self,message:str, reciever:Customer) -> None:
        ...