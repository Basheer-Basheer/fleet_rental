from dataclasses import dataclass, field
import datetime
from uuid import uuid4, UUID
from src.rental import Rental
from enum import Enum, auto


class PaymentStatusEnum(Enum):
    PENDING  = auto()
    SUCCESS  = auto()
    REJECT  = auto()

class PaymentMethodEnum(Enum):
    BANK_TRANSFER  = auto()
    VISA  = auto()
    PAYPAL  = auto()
    CASH  = auto()



@dataclass
class Payment:
    id : UUID = field(init=False,default_factory=uuid4)
    rental : Rental
    amount : float
    method :PaymentMethodEnum
    status : PaymentStatusEnum = field(init=False,default=PaymentStatusEnum.PENDING)
    created_at : str = field(init=False,default_factory=lambda : datetime.datetime.now().isoformat())

    def __post_init__(self):
        if not isinstance(self.rental,Rental):
            raise TypeError("Rental should be an instance of Payment...")
        if not isinstance(self.amount,(float,int)):
            raise TypeError("Amount should be an instance of Payment...")
        if not self.method in (PaymentMethodEnum.BANK_TRANSFER,PaymentMethodEnum.VISA,PaymentMethodEnum.PAYPAL,PaymentMethodEnum.CASH):
            raise TypeError("Method should be an instance of Payment...")


    