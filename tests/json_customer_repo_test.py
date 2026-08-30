import json

import pytest

from src.customer import Customer, CustomerStatusEnum
from src.repositories.json_customer import JsonCustomerRepository


def create_customer_file(tmp_path):
    path = tmp_path / "customers.json"

    data = [
        {
            "id": "12345678-1234-5678-1234-567812345678",
            "name": "Basheer",
            "email": "basheer@test.com",
            "phone": "0500000000",
            "status": "ACTIVE",
        },
        {
            "id": "22345678-1234-5678-1234-567812345678",
            "name": "Ahmad",
            "email": "ahmad@test.com",
            "phone": "0511111111",
            "status": "ACTIVE",
        },
    ]

    path.write_text(json.dumps(data))

    return path


def test_load_customers(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    customers = repo.get_all()

    assert len(customers) == 2
    assert customers[0].name == "Basheer"
    assert customers[1].name == "Ahmad"


def test_load_customer_data(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    customer = repo.get("12345678-1234-5678-1234-567812345678")

    assert customer is not None
    assert customer.name == "Basheer"
    assert customer.email == "basheer@test.com"
    assert customer.phone == "0500000000"
    assert customer.status == CustomerStatusEnum.ACTIVE


def test_add_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    customer = Customer(
        name="Ali",
        email="ali@test.com",
        phone="0522222222",
    )

    result = repo.add(customer)

    assert result is customer
    assert customer in repo.get_all()


def test_get_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    customer = repo.get("12345678-1234-5678-1234-567812345678")

    assert customer is not None
    assert customer.name == "Basheer"


def test_get_missing_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    result = repo.get("99999999-9999-9999-9999-999999999999")

    assert result is None


def test_get_invalid_uuid(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    with pytest.raises(ValueError):
        repo.get("invalid-id")


def test_remove_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    result = repo.remove("12345678-1234-5678-1234-567812345678")

    assert result is True
    assert repo.get("12345678-1234-5678-1234-567812345678") is None


def test_remove_missing_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    result = repo.remove("99999999-9999-9999-9999-999999999999")

    assert result is False


def test_update_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    new_customer = Customer(
        name="Updated",
        email="updated@test.com",
        phone="0533333333",
    )
    
    result = repo.update(
        "12345678-1234-5678-1234-567812345678",
        new_customer,
    )

    assert result is new_customer

    updated = repo.get("12345678-1234-5678-1234-567812345678")

    assert updated is new_customer


def test_update_missing_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    customer = Customer(
        name="Updated",
        email="updated@test.com",
        phone="0533333333",
    )

    with pytest.raises(ValueError):
        repo.update(
            "99999999-9999-9999-9999-999999999999",
            customer,
        )


def test_save_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    repo.add(
        Customer(
            name="Ali",
            email="ali@test.com",
            phone="0522222222",
        )
    )

    repo.save()

    data = json.loads(path.read_text())

    assert len(data) == 3
    assert data[-1]["name"] == "Ali"
    assert data[-1]["email"] == "ali@test.com"


def test_persistence_customer(tmp_path):
    path = create_customer_file(tmp_path)

    repo = JsonCustomerRepository(str(path))

    customer = Customer(
        name="Ali",
        email="ali@test.com",
        phone="0522222222",
    )

    repo.add(customer)
    repo.save()

    new_repo = JsonCustomerRepository(str(path))

    loaded_customer = new_repo.get(str(customer.id))

    assert loaded_customer is not None
    assert loaded_customer.name == "Ali"
    assert loaded_customer.email == "ali@test.com"
    assert loaded_customer.phone == "0522222222"