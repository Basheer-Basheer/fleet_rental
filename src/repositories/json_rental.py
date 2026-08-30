import json
from uuid import UUID
from src.customer import Customer
from src.exceptions import CustomerNotFoundError, VehicleNotFoundError
from src.protocols.repository import Repository
from src.rental import Rental, RentalStatusEnum
from src.vehicle import Vehicle
import datetime


class JsonRentalRepository:
    def __init__(
        self,
        path: str,
        customer_repo: Repository[Customer],
        vehicles_repo: Repository[Vehicle],
    ) -> None:
        self.path = path
        self.items: list[Rental] = []
        self.customer_repo = customer_repo
        self.vehicles_repo = vehicles_repo
        try:
            with open(self.path, "r") as file:
                data = json.load(file)

        except FileNotFoundError:
            data = []

        for item in data:
            customer = self.customer_repo.get(item["customer_id"])

            vehicle = self.vehicles_repo.get(item["vehicle_id"])

            if customer is None:
                raise CustomerNotFoundError("Customer not found ... ")
            if vehicle is None:
                raise VehicleNotFoundError("Vehicle not found ... ")

            rental = Rental(
                customer=customer,
                vehicle=vehicle,
                start_date=datetime.datetime.fromisoformat(item["start_date"]),
                end_date=datetime.datetime.fromisoformat(item["end_date"]),
            )
            status = RentalStatusEnum[item["status"]]
            rental.id = UUID(item["id"])
            rental.status = status
            rental.price = float(item["price"])
            self.items.append(rental)

    def add(self, obj: Rental) -> Rental:
        self.items.append(obj)
        self.save()
        return obj

    def get(self, id: str) -> Rental | None:
        try:
            uuid_id = UUID(id)
        except ValueError:
            raise ValueError("Please insert a valid UUID.")

        for item in self.items:
            if item.id == uuid_id:
                return item

        return None

    def get_all(self) -> list[Rental]:
        return self.items.copy()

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

    def update(self, id: str, new_obj: Rental) -> Rental:
        item = self.get(id)

        if item is None:
            raise ValueError("Object not found")

        index = self.items.index(item)
        new_obj.id = item.id
        self.save()
        self.items[index] = new_obj

        return new_obj

    def save(self) -> None:
        items = []

        for item in self.items:
            data_dict = {
                "id": str(item.id),
                "customer_id": str(item.customer.id),
                "vehicle_id": str(item.vehicle.id),
                "price": item.price,
                "status": item.status.name,
                "start_date": item.start_date.isoformat(),
                "end_date": item.end_date.isoformat(),
            }

            items.append(data_dict)

        with open(self.path, "w") as file:
            json.dump(items, file, indent=4)



