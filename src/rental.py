from enum import Enum, auto
from dataclasses import dataclass, field
from uuid import UUID, uuid4
from datetime import datetime

from src.vehicle import Vehicle
from src.customer import Customer
from src.exceptions import InvalidRentalStatusError




class RentalStatusEnum(Enum): 
    PENDING = auto()
    SUCCESS = auto()
    FAILED = auto()
    FINISHED = auto()
    CANCELLED = auto()

@dataclass
class Rental:
    id : UUID = field(init=False, default_factory=uuid4)
    customer : Customer 
    vehicle : Vehicle
    start_date : datetime
    end_date : datetime
    status : RentalStatusEnum = field(init=False,default=RentalStatusEnum.PENDING)
    price : float = field(init=False)
    
    
    
    def change_status(self, new_status : RentalStatusEnum ):
        match self.status:
            case RentalStatusEnum.PENDING:
                if new_status in(RentalStatusEnum.SUCCESS , RentalStatusEnum.FAILED,RentalStatusEnum.CANCELLED ):
                    self.status = new_status
                else:
                    raise InvalidRentalStatusError(f"You couldn't transfer  from {self.status.name} to {new_status.name}")
            case RentalStatusEnum.SUCCESS:
                if new_status == RentalStatusEnum.FINISHED:
                    self.status = new_status
                else:
                    raise InvalidRentalStatusError(f"You couldn't transfer  from {self.status.name} to {new_status.name}")
            case _:
                raise InvalidRentalStatusError(f"You couldn't transfer  from {self.status.name} to {new_status.name}")
            



