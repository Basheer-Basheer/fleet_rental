import pytest
from src.vehicle import *
from src.exceptions import * 



def test_car_vehicle():
    car = Car(
        "BMW",
        "M5",
        150
    )
    assert isinstance(car,Car)
    assert isinstance(car.id, UUID)
    assert isinstance(car, Vehicle)
    assert car.rate == 150
    assert car.manufacturer == "BMW"
    assert car.model == "M5"
    assert car.status == VehicleStatusEnum.AVAILABLE
    assert car.type == VehicleTypeEnum.CAR
    # ( 150 * 100 ) * 1.1 = 1650
    assert car.calculate_total_rate(10) == 1650

def test_car_vehicle_fail1():
    with pytest.raises(TypeError):
        car = Car(
            " ",
            "M5",
            150
        )
def test_car_vehicle_fail2():
    with pytest.raises(TypeError):
        car = Car(
            "CAR1",
            150,
            150
        )

def test_car_vehicle_fail3():
    with pytest.raises(ValueError):
        car = Car(
            "CAR1",
            "Camri",
            -150
        )


def test_suv_vehicle():
    suv = Suv(
        "SUV1",
        "Kia",
        150
    )
    assert isinstance(suv,Suv)
    assert isinstance(suv.id, UUID)
    assert isinstance(suv, Vehicle)
    assert suv.rate == 150
    assert suv.manufacturer == "SUV1"
    assert suv.model == "Kia"
    assert suv.status == VehicleStatusEnum.AVAILABLE
    assert suv.type == VehicleTypeEnum.SUV

    # ( 150 * 100 ) * 1.1 = 1725
    assert suv.calculate_total_rate(10) == 1725

def test_truck_vehicle():
    truck = Truck(
        "Truck1",
        "M5",
        150
    )
    assert isinstance(truck,Truck)
    assert isinstance(truck.id, UUID)
    assert isinstance(truck, Vehicle)
    assert truck.rate == 150
    assert truck.manufacturer == "Truck1"
    assert truck.model == "M5"
    assert truck.status == VehicleStatusEnum.AVAILABLE
    assert truck.type == VehicleTypeEnum.TRUCK
    # ( 150 * 100 ) * 1.1 = 1800
    assert truck.calculate_total_rate(10) == 1800


def test_vehicle_is_abstract():
    with pytest.raises(TypeError):
        car = Vehicle(
             "Truck1",
                    "M5",
                    150
        )


def test_vehicle_can_change_status_to_maintenance():
    truck = Truck(
            "Truck1",
            "M5",
            150
        )

    assert truck.status == VehicleStatusEnum.AVAILABLE
    
    truck.change_status(VehicleStatusEnum.MAINTENANCE)

    assert truck.status == VehicleStatusEnum.MAINTENANCE



def test_available_to_rented():
    car = Car("BMW", "M5", 150)

    car.change_status(VehicleStatusEnum.RENTED)

    assert car.status == VehicleStatusEnum.RENTED

def test_rented_to_available():
    car = Car("BMW", "M5", 150)

    car.change_status(VehicleStatusEnum.RENTED)
    car.change_status(VehicleStatusEnum.AVAILABLE)

    assert car.status == VehicleStatusEnum.AVAILABLE


def test_maintenance_to_rented_is_not_allowed():
    car = Car("BMW", "M5", 150)

    car.change_status(VehicleStatusEnum.MAINTENANCE)

    with pytest.raises(InvalidVehicleStatusError):
        car.change_status(VehicleStatusEnum.RENTED)

def test_not_available_to_available():
    car = Car("BMW", "M5", 150)

    car.change_status(VehicleStatusEnum.NOT_AVAILABLE)
    car.change_status(VehicleStatusEnum.AVAILABLE)

    assert car.status == VehicleStatusEnum.AVAILABLE






