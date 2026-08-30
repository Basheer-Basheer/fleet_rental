from src.repositories.in_memory import InMemoryRepository
from src.repositories.json_vehicle import JsonVehicleRepository
from src.sql.VehicleSqlRepositry import SqlVehicleRepository
from src.vehicle import Car, VehicleTypeEnum
from src.vehicle_service import VehicleService

import pytest

def test_vehicle_service_with_repository_sql():
    repo = SqlVehicleRepository("file_name")
    service = VehicleService(repo)

    vehicle = {"manufacturer": "toyota", "model": "camri", "rate": 150, "type":VehicleTypeEnum.CAR}
    car = service.add_vehicle(**vehicle)

    result = service.get_vehicle(str(car.id))

    assert result.manufacturer == vehicle.get("manufacturer")
    assert result.model == vehicle.get("model")



def test_vehicle_service_with_repository_in_memory():
    repo = InMemoryRepository()
    service = VehicleService(repo)

    vehicle = {"manufacturer": "toyota", "model": "camri", "rate": 150, "type":VehicleTypeEnum.CAR}
    car = service.add_vehicle(**vehicle)

    result = service.get_vehicle(str(car.id))

    assert result.manufacturer == vehicle.get("manufacturer")
    assert result.model == vehicle.get("model")


def test_vehicle_service_with_repository_json(tmp_path):
    repo = JsonVehicleRepository(tmp_path / "vehicles.json")
    service = VehicleService(repo)

    vehicle = {
        "manufacturer": "toyota",
        "model": "camri",
        "rate": 150,
        "type": VehicleTypeEnum.CAR,
    }

    car = service.add_vehicle(**vehicle)

    result = service.get_vehicle(str(car.id))

    assert result.manufacturer == vehicle["manufacturer"]
    assert result.model == vehicle["model"]
    assert result.rate == vehicle["rate"]