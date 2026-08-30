import json
from uuid import UUID

import pytest

from src.repositories.json_vehicle import JsonVehicleRepository
from src.vehicle import Car, Suv, Truck, VehicleStatusEnum


def create_vehicle_file(tmp_path):
    path = tmp_path / "vehicles.json"

    data = [
        {
            "id": "12345678-1234-5678-1234-567812345678",
            "manufacturer": "Toyota",
            "model": "Camry",
            "rate": 100,
            "status": "AVAILABLE",
            "type": "CAR",
        },
        {
            "id": "22345678-1234-5678-1234-567812345678",
            "manufacturer": "BMW",
            "model": "X5",
            "rate": 150,
            "status": "RENTED",
            "type": "SUV",
        },
        {
            "id": "32345678-1234-5678-1234-567812345678",
            "manufacturer": "Volvo",
            "model": "FH",
            "rate": 200,
            "status": "MAINTENANCE",
            "type": "TRUCK",
        },
    ]

    path.write_text(json.dumps(data))

    return path


def test_load_vehicles(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    vehicles = repo.get_all()

    assert len(vehicles) == 3
    assert isinstance(vehicles[0], Car)
    assert isinstance(vehicles[1], Suv)
    assert isinstance(vehicles[2], Truck)


def test_load_vehicle_data(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    vehicle = repo.get("12345678-1234-5678-1234-567812345678")

    assert vehicle is not None
    assert vehicle.manufacturer == "Toyota"
    assert vehicle.model == "Camry"
    assert vehicle.rate == 100
    assert vehicle.status == VehicleStatusEnum.AVAILABLE


def test_add_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    car = Car(
        manufacturer="Mercedes",
        model="C200",
        rate=120,
    )

    result = repo.add(car)

    assert result is car
    assert car in repo.get_all()


def test_get_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    vehicle = repo.get("12345678-1234-5678-1234-567812345678")

    assert vehicle is not None
    assert vehicle.model == "Camry"


def test_get_missing_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    result = repo.get("99999999-9999-9999-9999-999999999999")

    assert result is None


def test_get_invalid_uuid(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    with pytest.raises(ValueError):
        repo.get("invalid-id")


def test_remove_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    result = repo.remove("12345678-1234-5678-1234-567812345678")

    assert result is True
    assert repo.get("12345678-1234-5678-1234-567812345678") is None


def test_remove_missing_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    result = repo.remove("99999999-9999-9999-9999-999999999999")

    assert result is False


def test_update_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    new_car = Car(
        manufacturer="Audi",
        model="A6",
        rate=180,
    )

    result = repo.update(
        "12345678-1234-5678-1234-567812345678",
        new_car,
    )

    assert result is new_car

    updated = repo.get("12345678-1234-5678-1234-567812345678")

    assert updated is new_car


def test_update_missing_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    car = Car(
        manufacturer="Audi",
        model="A6",
        rate=180,
    )

    with pytest.raises(ValueError):
        repo.update(
            "99999999-9999-9999-9999-999999999999",
            car,
        )


def test_save_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    repo.add(
        Car(
            manufacturer="Honda",
            model="Civic",
            rate=90,
        )
    )

    repo.save()

    data = json.loads(path.read_text())

    assert len(data) == 4
    assert data[-1]["manufacturer"] == "Honda"
    assert data[-1]["model"] == "Civic"


def test_persistence_vehicle(tmp_path):
    path = create_vehicle_file(tmp_path)

    repo = JsonVehicleRepository(str(path))

    car = Car(
        manufacturer="Honda",
        model="Civic",
        rate=90,
    )

    repo.add(car)
    repo.save()

    new_repo = JsonVehicleRepository(str(path))

    loaded_car = new_repo.get(str(car.id))

    assert loaded_car is not None
    assert isinstance(loaded_car, Car)
    assert loaded_car.manufacturer == "Honda"
    assert loaded_car.model == "Civic"
    assert loaded_car.rate == 90