from src.customer import Customer
from uuid import uuid4, UUID
from typing import TypedDict
from src.exceptions import CustomerNotFoundError
from src.protocols.repository import Repository


class CustomerType(TypedDict):
    name : str  
    email : str
    phone : str

class CustomerService():
    # def __init__(self, customers : list[Customer] | None):
    #     self.customers = customers if customers is not None else []
        
    
    def __init__(self, customer_repositry : Repository[Customer]) -> None:
        self.customer_repositry = customer_repositry 
        
    def add_customer(self, name:str , email: str, phone: str) -> Customer:
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("Please insert a valid name ... ")
        if not isinstance(email, str) or email.strip() == "":
            raise ValueError("Please insert a valid email ... ")
        if not isinstance(phone, str) or phone.strip() == "":
            raise ValueError("Please insert a valid phone ... ")
        
        data : CustomerType = {
            "name" : name,
            "email" : email,
            "phone" : phone
        }
        
        new_customer = Customer(**data)
        self.customer_repositry.add(new_customer)
        
        return new_customer
    
    def get_customer(self, customer_id : str) -> Customer:
        if not isinstance(customer_id, str):
            raise TypeError("customer_id must be a string")

        cus = self.customer_repositry.get(customer_id)
        if cus :
            return cus 
            
        raise CustomerNotFoundError("Customer not found ... ")
    
    
    def get_customers(self)-> list[Customer]:
        return self.customer_repositry.get_all()
    
    
    def remove_customer(self, customer_id: str) -> bool:
        return  self.customer_repositry.remove(customer_id)
        