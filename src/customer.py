from dataclasses import dataclass, field
from enum import Enum, auto
from uuid import UUID, uuid4

class CustomerStatusEnum(Enum):
    ACTIVE = auto()
    NOT_ACTIVE = auto()


@dataclass
class Customer:
    id : UUID = field(init=False,default_factory=uuid4)
    name : str
    email :str
    phone : str
    status : CustomerStatusEnum = field(init=False, default=CustomerStatusEnum.ACTIVE)


    def __post_init__(self):
        if not isinstance(self.name, str) or self.name.strip() == "" :
            raise ValueError("Customer Name Should not be empty and string... ")
        if not isinstance(self.email, str) or self.email.strip() == "":
            raise ValueError("Customer Email Should not be empty and string... ")
        if not isinstance(self.phone, str) or self.phone.strip() == "":
            raise ValueError("Customer Phone Should not be empty and string... ")
        