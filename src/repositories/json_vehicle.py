import json
from uuid import UUID

from src.protocols.repository import Repository
from src.vehicle import (
    Car,
    Suv,
    Truck,
    Vehicle,
    VehicleStatusEnum,
    VehicleTypeEnum,
)


class JsonVehicleRepository:

    def __init__(self, path: str) -> None:
        self.path = path
        self.items: list[Vehicle] = []

        try:
            with open(self.path, "r") as file:
                data = json.load(file)

        except FileNotFoundError:
            data = []

        for item in data:
            vehicle_type = VehicleTypeEnum[item["type"]]

            match vehicle_type:

                case VehicleTypeEnum.CAR:
                    car = Car(
                        manufacturer=item["manufacturer"],
                        model=item["model"],
                        rate=item["rate"],
                    )

                    car.status = VehicleStatusEnum[item["status"]]
                    car.id = UUID(item["id"])

                    self.items.append(car)

                case VehicleTypeEnum.SUV:
                    suv = Suv(
                        manufacturer=item["manufacturer"],
                        model=item["model"],
                        rate=item["rate"],
                    )

                    suv.status = VehicleStatusEnum[item["status"]]
                    suv.id = UUID(item["id"])

                    self.items.append(suv)

                case VehicleTypeEnum.TRUCK:
                    truck = Truck(
                        manufacturer=item["manufacturer"],
                        model=item["model"],
                        rate=item["rate"],
                    )

                    truck.status = VehicleStatusEnum[item["status"]]
                    truck.id = UUID(item["id"])

                    self.items.append(truck)
                    

    def add(self, obj: Vehicle) -> Vehicle:
        self.items.append(obj)
        self.save()
        return obj

    def get(self, id: str) -> Vehicle | None:
        try:
            uuid_id = UUID(id)
        except ValueError:
            raise ValueError("Please insert a valid UUID.")

        for item in self.items:
            if item.id == uuid_id:
                return item

        return None

    def get_all(self) -> list[Vehicle]:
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

    def update(self, id: str, new_obj: Vehicle) -> Vehicle:
        item = self.get(id)

        if item is None:
            raise ValueError("Object not found")

        index = self.items.index(item)
        new_obj.id = item.id
        self.items[index] = new_obj
        self.save()

        return new_obj

    def save(self) -> None:
        items = []

        for item in self.items:
            data_dict = {
                "id": str(item.id),
                "manufacturer": item.manufacturer,
                "model": item.model,
                "rate": item.rate,
                "status": item.status.name,
                "type": item.type.name,
            }

            items.append(data_dict)

        with open(self.path, "w") as file:
            json.dump(items, file, indent=4)


json_vehicle_repository: Repository[Vehicle] = JsonVehicleRepository(
    r"data\vehicles.json"
)

assert isinstance(json_vehicle_repository, Repository)
