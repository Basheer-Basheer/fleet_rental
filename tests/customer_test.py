import pytest
from src.customer import *


def test_create_customer():
    customer = Customer(
        "customer1",
        "custonmer1@gmail.com",
        "01015803348",
    )

    assert customer.name == "customer1"
    assert customer.email == "custonmer1@gmail.com"
    assert customer.phone == "01015803348"
    assert customer.status == CustomerStatusEnum.ACTIVE

def test_create_customer_fail():
    with pytest.raises(ValueError):
        customer = Customer(
                " ",
                "custonmer1@gmail.com",
                "01015803348",
            )
def test_create_customer_fail2():
    with pytest.raises(ValueError):
        customer = Customer(
                "customer1",
                " ",
                "01015803348",
            )
def test_create_customer_fail3():
    with pytest.raises(ValueError):
        customer = Customer(
                "customer1",
                "custonmer1@gmail.com",
                "",
            )
def test_create_customer_wrongtype():
    with pytest.raises(ValueError):
        customer = Customer(
                "customer1",
                "custonmer1@gmail.com",
                234,
            )

def test_generate_uuid():
    customer = Customer(
        "customer1",
        "custonmer1@gmail.com",
        "01015803348",
    )

    assert isinstance(customer.id,UUID)

