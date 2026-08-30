from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from uuid import uuid4, UUID
from enum import Enum, auto
from src.customer import Customer
from src.exceptions import CustomerNotFoundError, InvalidVehicleStatusError


class VehicleStatusEnum(Enum):
    AVAILABLE = auto()
    NOT_AVAILABLE = auto()
    MAINTENANCE = auto()
    RENTED = auto()


class VehicleTypeEnum(Enum):
    CAR = auto()
    SUV = auto()
    TRUCK = auto()


@dataclass
class Vehicle(ABC):
    id : UUID = field(init=False,default_factory=uuid4)
    manufacturer : str
    model : str
    rate : int
    status :VehicleStatusEnum = field(init=False,default=VehicleStatusEnum.AVAILABLE)
    type : VehicleTypeEnum = field(init=False)

    def __post_init__(self):
        if not isinstance(self.rate, int) or self.rate <= 0:
            raise ValueError("Rate should be more than zero and integer ... ")
        
        if not isinstance(self.manufacturer, str) or self.manufacturer.strip() == "":
            raise TypeError("Manufacturer should be string type and not empty.... ")
        
        if not isinstance(self.model, str) or self.model.strip() == "":
            raise TypeError("Model should be string type and not empty...")


    @abstractmethod
    def calculate_total_rate(self,days : int) -> float:
        return round(self.rate * days, 2)

    def change_status(self, new_status : VehicleStatusEnum ):
        match self.status:
            case VehicleStatusEnum.AVAILABLE:
                if new_status == VehicleStatusEnum.RENTED or new_status == VehicleStatusEnum.MAINTENANCE or new_status == VehicleStatusEnum.NOT_AVAILABLE:
                    self.status = new_status
                else:
                    raise InvalidVehicleStatusError(f"You couldn't transfer  from {self.status.name} to {new_status.name}")
            case VehicleStatusEnum.RENTED | VehicleStatusEnum.MAINTENANCE | VehicleStatusEnum.NOT_AVAILABLE:
                if new_status == VehicleStatusEnum.AVAILABLE :
                    self.status = new_status
                else:
                    raise InvalidVehicleStatusError(f"You couldn't transfer  from {self.status.name} to {new_status.name}")
            case _:
                raise InvalidVehicleStatusError(f"You couldn't transfer  from {self.status.name} to {new_status.name}")
           

## Class -1 
@dataclass
class Car(Vehicle):
    type : VehicleTypeEnum = field(init=False, default=VehicleTypeEnum.CAR)  

    def calculate_total_rate(self, days) -> float:
        total = super().calculate_total_rate(days=days)
        return round(total * 1.1, 2)



## Class -2 
@dataclass
class Suv(Vehicle):
    type : VehicleTypeEnum = field(init=False, default=VehicleTypeEnum.SUV)  

    def calculate_total_rate(self, days) -> float:
        total = super().calculate_total_rate(days=days)
        return round(total * 1.15 , 2)



## Class -3 
@dataclass
class Truck(Vehicle):
    type : VehicleTypeEnum = field(init=False, default=VehicleTypeEnum.TRUCK)  

    def calculate_total_rate(self, days) -> float:
        total = super().calculate_total_rate(days=days)
        return round(total * 1.2, 2)




