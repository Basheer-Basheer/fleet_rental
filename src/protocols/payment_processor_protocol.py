from typing import Protocol, runtime_checkable

from src.customer import Customer
from src.payments.payment import Payment, PaymentMethodEnum
from src.rental import Rental



@runtime_checkable
class PaymentProcessorProtocol(Protocol):

    def process(self,payment: Payment) -> bool:
        ...






class VISAPaymentProcessor:

    def process(self,payment: Payment) -> bool:   
        if payment.method is not PaymentMethodEnum.VISA:
            raise ValueError("Payment Method be 'VISA' ...") 

        return True



class CashPaymentProcessor:
    def process(self,payment: Payment) -> bool:   
        if payment.method is not PaymentMethodEnum.CASH:
            raise ValueError("Payment Method be 'CASH' ...") 
        return True

class PaybalPaymentProcessor:
    def process(self,payment: Payment) -> bool:   
        if payment.method is not PaymentMethodEnum.PAYPAL:
            raise ValueError("Payment Method be 'PAYPAL' ...") 
        return True


        
class BankPaymentProcessor:
    def process(self,payment: Payment) -> bool:   
        if payment.method is not PaymentMethodEnum.BANK_TRANSFER:
            raise ValueError("Payment Method be 'BANK TRANSFER' ...") 
        return True

    
class FakePaymentProcessor:
    def process(self,payment: Payment) -> bool:   
        return True


class PaymentService():
    def __init__(self, processors: dict[str,PaymentProcessorProtocol]):
        self.processors = processors



    def process_payment(self,payment:Payment) -> bool:
        processor = self.processors[payment.method]
        return processor.process(payment=payment)


