from src.repositories.in_memory import InMemoryRepository
from src.vehicle import Car, Suv, Truck, Vehicle
from src.protocols.repository import Repository
from uuid import uuid4


def test_add_car() -> None:
    car = Car(
            "BMW",
            "M5",
            150
        )
    car_id = car.id
    Vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    
    
    assert Vehicle_repositry.add(car) == car
    
    assert Vehicle_repositry.get(str(car_id)) == car
    

def test_get_cars() -> None:
    car = Car(
            "BMW",
            "M5",
            150
        )
    truck = Truck(
            "truck",
            "truck1",
            150
        )
    suv = Suv(
            "suv",
            "suv2",
            150
        )
    Vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    
    
    assert Vehicle_repositry.add(car)
    assert Vehicle_repositry.add(truck)
    assert Vehicle_repositry.add(suv)
    
    assert Vehicle_repositry.get_all() == [car, truck, suv]
    

def test_remove_vehicle() -> None:
    car = Car(
            "BMW",
            "M5",
            150
        )
    truck = Truck(
            "truck",
            "truck1",
            150
        )
    suv = Suv(
            "suv",
            "suv2",
            150
        )
    Vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()
    
    
    assert Vehicle_repositry.add(car)
    
    assert Vehicle_repositry.add(truck)
    assert Vehicle_repositry.add(suv)
    suv_id = str(suv.id)
    
    process = Vehicle_repositry.remove(suv_id)
    
    assert Vehicle_repositry.get_all() == [car, truck]
    assert process is True
    

def test_remove_vehicle_fail() -> None:
    test_id = str(uuid4())
    
    Vehicle_repositry : Repository[Vehicle] = InMemoryRepository[Vehicle]()

    
    process = Vehicle_repositry.remove(test_id)
    
    assert process is False
