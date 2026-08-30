import pytest
from src.exceptions import *

from src.vehicle import Car, Suv, Truck, Vehicle, VehicleStatusEnum, VehicleTypeEnum
from src.vehicle_service import VehicleService
from src.protocols.repository import Repository
from src.repositories.in_memory import InMemoryRepository


# ==================================================
# ADD VEHICLE
# ==================================================

def test_add_car()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)

    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    assert isinstance(car, Car)
    assert car.manufacturer == "BMW"
    assert car.model == "M5"
    assert car.rate == 150
    assert car.type == VehicleTypeEnum.CAR
    assert car.status == VehicleStatusEnum.AVAILABLE
    assert car in service.list_vehicles()
    assert len(service.list_vehicles()) == 1


def test_add_suv()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)

    suv = service.add_vehicle(
        "Kia",
        "Sportage",
        120,
        VehicleTypeEnum.SUV,
    )

    assert isinstance(suv, Suv)
    assert suv.manufacturer == "Kia"
    assert suv.model == "Sportage"
    assert suv.rate == 120
    assert suv.type == VehicleTypeEnum.SUV
    assert suv.status == VehicleStatusEnum.AVAILABLE
    assert suv in service.list_vehicles()
    assert len(service.list_vehicles()) == 1

def test_add_truck()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    truck = service.add_vehicle(
        "Volvo",
        "FH",
        200,
        VehicleTypeEnum.TRUCK,
    )

    assert isinstance(truck, Truck)
    assert truck.manufacturer == "Volvo"
    assert truck.model == "FH"
    assert truck.rate == 200
    assert truck.type == VehicleTypeEnum.TRUCK
    assert truck.status == VehicleStatusEnum.AVAILABLE
    assert truck in service.list_vehicles()
    assert len(service.list_vehicles()) == 1


def test_add_multiple_vehicles()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    suv = service.add_vehicle(
        "Kia",
        "Sportage",
        120,
        VehicleTypeEnum.SUV,
    )

    truck = service.add_vehicle(
        "Volvo",
        "FH",
        200,
        VehicleTypeEnum.TRUCK,
    )

    assert len(service.list_vehicles()) == 3
    assert car in service.list_vehicles()
    assert suv in service.list_vehicles()
    assert truck in service.list_vehicles()


def test_add_vehicle_returns_created_vehicle()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    vehicle = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    assert vehicle is service.list_vehicles()[0]


def test_add_vehicle_invalid_type()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    with pytest.raises(TypeError):
        service.add_vehicle(
            "BMW",
            "M5",
            150,
            "CAR",
        )


# ==================================================
# GET VEHICLE
# ==================================================

def test_get_vehicle_success()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    result = service.get_vehicle(str(car.id))

    assert result is car


def test_get_missing_vehicle()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    service.remove_vehicle(str(car.id))

    result = service.get_vehicle(str(car.id))

    assert result is None


def test_get_vehicle_invalid_uuid()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    with pytest.raises(ValueError):
        service.get_vehicle("not-a-valid-uuid")


# ==================================================
# LIST VEHICLES
# ==================================================

def test_list_vehicles_empty()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    vehicles = service.list_vehicles()

    assert vehicles == []


def test_list_vehicles_success()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    suv = service.add_vehicle(
        "Kia",
        "Sportage",
        120,
        VehicleTypeEnum.SUV,
    )

    vehicles = service.list_vehicles()

    assert len(vehicles) == 2
    assert car in vehicles
    assert suv in vehicles


# ==================================================
# REMOVE VEHICLE
# ==================================================

def test_remove_vehicle_success()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    result = service.remove_vehicle(str(car.id))

    assert result is True
    assert car not in service.list_vehicles()
    assert len(service.list_vehicles()) == 0


def test_remove_missing_vehicle()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    service.remove_vehicle(str(car.id))

    result = service.remove_vehicle(str(car.id))

    assert result is False


def test_remove_vehicle_invalid_uuid()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    with pytest.raises(ValueError):
        service.remove_vehicle("invalid-uuid")


# ==================================================
# CHANGE VEHICLE STATUS
# ==================================================

def test_change_vehicle_status_success()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    result = service.change_vehicle_status(
        str(car.id),
        VehicleStatusEnum.RENTED,
    )

    assert result is True
    assert car.status == VehicleStatusEnum.RENTED


def test_change_vehicle_status_missing_vehicle()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    result = service.change_vehicle_status(
        "00000000-0000-0000-0000-000000000000",
        VehicleStatusEnum.RENTED,
    )

    assert result is False


def test_change_vehicle_status_invalid_operation()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    car = service.add_vehicle(
        "BMW",
        "M5",
        150,
        VehicleTypeEnum.CAR,
    )

    car.change_status(VehicleStatusEnum.MAINTENANCE)

    with pytest.raises(InvalidVehicleStatusError):
        service.change_vehicle_status(
            str(car.id),
            VehicleStatusEnum.RENTED,
        )


def test_change_vehicle_status_invalid_uuid()->None:
    vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    service = VehicleService(vehicle_repositry)
    
    with pytest.raises(ValueError):
        service.change_vehicle_status(
            "invalid-uuid",
            VehicleStatusEnum.RENTED,
        )
        
        
        
        