
import sqlite3
from uuid import UUID
import pytest
from src.vehicle import (
    Car,
    Suv,
    Truck,
    Vehicle,
    VehicleStatusEnum,
    VehicleTypeEnum,
)
from src.sql.VehicleSqlRepositry import SqlVehicleRepository


def create_repository(tmp_path) -> SqlVehicleRepository:
    repo = SqlVehicleRepository(str(tmp_path / "test.db"))
    return repo


def create_car() -> Car:
    return Car(
        "Toyota",
        "Camry",
        100,
    )


def create_suv() -> Suv:
    return Suv(
        "BMW",
        "X5",
        150,
    )


def create_truck() -> Truck:
    return Truck(
        "Volvo",
        "FH",
        200,
    )


def test_add_vehicle(tmp_path):
    repo = create_repository(tmp_path)

    vehicle = create_car()

    result = repo.add(vehicle)

    assert result == vehicle

    stored = repo.get(str(vehicle.id))

    assert stored is not None
    assert isinstance(stored, Car)
    assert stored.id == vehicle.id
    assert stored.manufacturer == vehicle.manufacturer
    assert stored.model == vehicle.model
    assert stored.rate == vehicle.rate
    assert stored.status == vehicle.status
    assert stored.type == vehicle.type

    repo.conn.close()


def test_get_existing_vehicle(tmp_path):
    repo = create_repository(tmp_path)

    vehicle = create_car()
    repo.add(vehicle)

    result = repo.get(str(vehicle.id))

    assert result is not None
    assert isinstance(result, Car)
    assert result.id == vehicle.id
    assert result.manufacturer == vehicle.manufacturer
    assert result.model == vehicle.model

    repo.conn.close()


def test_get_non_existing_vehicle(tmp_path):
    repo = create_repository(tmp_path)

    result = repo.get("00000000-0000-0000-0000-000000000000")

    assert result is None

    repo.conn.close()


def test_get_all_empty_database(tmp_path):
    repo = create_repository(tmp_path)

    result = repo.get_all()

    assert result == []

    repo.conn.close()


def test_get_all_vehicles(tmp_path):
    repo = create_repository(tmp_path)

    car = create_car()
    suv = create_suv()
    truck = create_truck()

    repo.add(car)
    repo.add(suv)
    repo.add(truck)

    result = repo.get_all()

    assert len(result) == 3

    assert isinstance(result[0], Car)
    assert isinstance(result[1], Suv)
    assert isinstance(result[2], Truck)

    assert result[0].id == car.id
    assert result[1].id == suv.id
    assert result[2].id == truck.id

    repo.conn.close()


def test_remove_existing_vehicle(tmp_path):
    repo = create_repository(tmp_path)

    vehicle = create_car()
    repo.add(vehicle)

    result = repo.remove(str(vehicle.id))

    assert result is True
    assert repo.get(str(vehicle.id)) is None

    repo.conn.close()


def test_remove_non_existing_vehicle(tmp_path):
    repo = create_repository(tmp_path)

    result = repo.remove(
        "00000000-0000-0000-0000-000000000000"
    )

    assert result is False

    repo.conn.close()


def test_update_vehicle(tmp_path):
    repo = create_repository(tmp_path)

    vehicle = create_car()
    repo.add(vehicle)

    updated_vehicle = Car(
        "Honda",
        "Accord",
        120,
    )

    updated_vehicle.id = vehicle.id
    updated_vehicle.status = VehicleStatusEnum.MAINTENANCE

    result = repo.update(
        str(vehicle.id),
        updated_vehicle,
    )

    assert result == updated_vehicle

    stored = repo.get(str(vehicle.id))

    assert stored is not None
    assert isinstance(stored, Car)
    assert stored.id == vehicle.id
    assert stored.manufacturer == "Honda"
    assert stored.model == "Accord"
    assert stored.rate == 120
    assert stored.status == VehicleStatusEnum.MAINTENANCE
    assert stored.type == VehicleTypeEnum.CAR

    repo.conn.close()
