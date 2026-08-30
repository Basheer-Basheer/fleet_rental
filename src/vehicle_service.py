from src.vehicle import Vehicle, VehicleTypeEnum,Car,Truck,Suv, VehicleStatusEnum
from typing import TypedDict
from src.protocols.repository import Repository


class VehicleDictType(TypedDict):
    manufacturer: str
    model: str
    rate: int


class VehicleService:
    def __init__(self, vehicle_repositry : Repository[Vehicle]):
        self.vehicle_repositry = vehicle_repositry

    def add_vehicle(self,manufacturer:str,model:str,rate:int,type:VehicleTypeEnum):
        if not isinstance(type,VehicleTypeEnum) :
            raise TypeError("Type should be an instance of  class VehicleTypeEnum .. ")
        data :VehicleDictType = {
            "manufacturer" : manufacturer,
            "model" : model,
            "rate" : rate,
        }


        new_vehicle : Vehicle
        match type:
            case VehicleTypeEnum.CAR:
                new_vehicle = Car(**data)
            case VehicleTypeEnum.SUV:
                new_vehicle = Suv(**data)
            case VehicleTypeEnum.TRUCK:
                new_vehicle = Truck(**data)

        self.vehicle_repositry.add(new_vehicle)
                
        return new_vehicle
        


    def get_vehicle(self, id: str) -> Vehicle | None:
     
        return self.vehicle_repositry.get(id)
        
        
        
    def list_vehicles(self) -> list[Vehicle]:
        return self.vehicle_repositry.get_all()


    def remove_vehicle(self,id)->bool:
    
        return self.vehicle_repositry.remove(id)



    def change_vehicle_status(self, id:str, new_status : VehicleStatusEnum )-> bool:
        vehicle = self.get_vehicle(id=id)
        if vehicle:
            vehicle.change_status(new_status=new_status)
            return True
        else:
            return False

