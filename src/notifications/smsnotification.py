



from src import customer
from src.customer import Customer


class SmsNotification:
    def send(self,message:str, reciever:Customer) -> None:
        print(f"sending message {message} to {reciever.name}")