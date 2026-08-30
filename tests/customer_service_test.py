import pytest
from src.customer_service import CustomerService
from uuid import UUID
from src.protocols.repository import Repository
from src.repositories.in_memory import InMemoryRepository
from src.customer import Customer
from src.exceptions import CustomerNotFoundError


def test_customer_service_add_customer()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)

    data = {"name": "basheer", "email": "b@gmail.com", "phone": "010158033348"}

    new_customer = c_manager.add_customer(**data)
    
    assert isinstance(new_customer.id, UUID)
    assert new_customer.email == data["email"]
    assert new_customer.phone == data["phone"]
    assert new_customer.name == data["name"]
    
def test_customer_service_add_customer_fail_name()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data = {"name": " ", "email": "b@gmail.com", "phone": "010158033348"}
    with pytest.raises(ValueError):        
        new_customer = c_manager.add_customer(**data)
        
def test_customer_service_add_customer_fail_name2()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data = {"name": 3, "email": "b@gmail.com", "phone": "010158033348"}

    
    with pytest.raises(ValueError):        
        new_customer = c_manager.add_customer(**data)
        
def test_customer_service_add_customer_fail_email1()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data = {"name": "basheer", "email": " ", "phone": "010158033348"}

    with pytest.raises(ValueError):        
        new_customer = c_manager.add_customer(**data)
        
def test_customer_service_add_customer_fail_email2()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data = {"name": "basheer", "email": 56, "phone": "010158033348"}
    with pytest.raises(ValueError):        
        new_customer = c_manager.add_customer(**data)
        
        
def test_customer_service_get_customer()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data1 = {"name": "basheer", "email": "b@gmail.com", "phone": "010158033348"}
    data2 = {"name": "osama", "email": "osama@gmail.com", "phone": "010158033348"}
    data3 = {"name": "mazen", "email": "mazen@gmail.com", "phone": "010158033348"}
    
    
    new_customer1 = c_manager.add_customer(**data1)
    new_customer2 = c_manager.add_customer(**data2)
    new_customer3 = c_manager.add_customer(**data3)
    
    cus_id1 = str(new_customer1.id)
    
    searched_cus = c_manager.get_customer(cus_id1)
    
    assert searched_cus is new_customer1
    assert searched_cus.email == new_customer1.email
    
def test_customer_service_get_customer_fail()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data1 = {"name": "basheer", "email": "b@gmail.com", "phone": "010158033348"}
    new_customer1 = c_manager.add_customer(**data1)
        
    with pytest.raises(ValueError):
        searched_cus = c_manager.get_customer("212456316872335")
            
    
        
def test_customer_service_remove_customer()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data1 = {"name": "basheer", "email": "b@gmail.com", "phone": "010158033348"}
    data2 = {"name": "osama", "email": "osama@gmail.com", "phone": "010158033348"}
    data3 = {"name": "mazen", "email": "mazen@gmail.com", "phone": "010158033348"}

    new_customer1 = c_manager.add_customer(**data1)
    new_customer2 = c_manager.add_customer(**data2)
    new_customer3 = c_manager.add_customer(**data3)
    
    cus_id1 = str(new_customer1.id)
    
    assert c_manager.remove_customer(cus_id1) == True
    
    
    
def test_customer_service_remove_customer_fail()->None:
    customer_repo :Repository[Customer] = InMemoryRepository[Customer]() 
    c_manager = CustomerService(customer_repo)
    
    data1 = {"name": "basheer", "email": "b@gmail.com", "phone": "010158033348"}
    data2 = {"name": "osama", "email": "osama@gmail.com", "phone": "010158033348"}
    data3 = {"name": "mazen", "email": "mazen@gmail.com", "phone": "010158033348"}

    new_customer1 = c_manager.add_customer(**data1)
    new_customer2 = c_manager.add_customer(**data2)
    new_customer3 = c_manager.add_customer(**data3)
    
    cus_id1 = str("45asd5465641")
    with pytest.raises(ValueError):
        c_manager.remove_customer(cus_id1)
        
    
    
    
    
def test_customer_service_get_customer_not_found() -> None:
    customer_repo: Repository[Customer] = InMemoryRepository[Customer]()
    c_manager = CustomerService(customer_repo)

    missing_id = "00000000-0000-0000-0000-000000000000"

    with pytest.raises(CustomerNotFoundError):
        c_manager.get_customer(missing_id)