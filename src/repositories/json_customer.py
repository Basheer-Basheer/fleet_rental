import json
from uuid import UUID

from src.protocols.repository import Repository

from src.customer import Customer, CustomerStatusEnum


class JsonCustomerRepository:

    def __init__(self, path: str) -> None:
        self.path = path
        self.items: list[Customer] = []
        try:
            with open(self.path, "r") as file:
                data = json.load(file)

        except FileNotFoundError:
            data = []

        for item in data:
            customer = Customer(
                        name=item["name"],
                        email=item["email"],
                        phone=item["phone"],
                    )
            status = CustomerStatusEnum[item["status"]]
            customer.id = UUID(item["id"])
            customer.status = status
            self.items.append(customer)

    def add(self, obj: Customer) -> Customer:
        self.items.append(obj)
        self.save()
        return obj

    def get(self, id: str) -> Customer | None:
        try:
            uuid_id = UUID(id)
        except ValueError:
            raise ValueError("Please insert a valid UUID.")

        for item in self.items:
            if item.id == uuid_id:
                return item

        return None

    def get_all(self) -> list[Customer]:
        return self.items

    def remove(self, id: str) -> bool:
        try:
            uuid_id = UUID(id)
        except ValueError:
            raise ValueError("Please insert a valid UUID.")

        for item in self.items:
            if item.id == uuid_id:
                self.items.remove(item)
                self.save()
                return True
        return False

    def update(self, id: str, new_obj: Customer) -> Customer:
        item = self.get(id)

        if item is None:
            raise ValueError("Object not found")

        index = self.items.index(item)
        self.items[index] = new_obj

        new_obj.id = item.id
        self.save()
        return new_obj

    def save(self) -> None:
        items = []

        for item in self.items:
            data_dict = {
                "id": str(item.id),
                "name": item.name,
                "phone": item.phone,
                "email": item.email,
                "status": item.status.name,
            }

            items.append(data_dict)

        with open(self.path, "w") as file:
            json.dump(items, file, indent=4)

