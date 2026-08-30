import sqlite3
from uuid import uuid4

from src.customer import Customer, CustomerStatusEnum
from src.customer_sql_repository import CustomerSqlRepository


def create_repository(tmp_path) -> CustomerSqlRepository:
    repo = CustomerSqlRepository()

    # Replace the database connection with a temporary database
    repo.conn.close()

    db_path = tmp_path / "test.db"

    repo.conn = sqlite3.connect(db_path)
    repo.cursor = repo.conn.cursor()

    repo.cursor.execute(
        """
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            name TEXT,
            email TEXT,
            phone TEXT,
            status TEXT
        )
        """
    )

    repo.conn.commit()

    return repo


def create_customer() -> Customer:
    return Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0501234567",
    )


def test_add_customer(tmp_path):
    repo = create_repository(tmp_path)

    customer = create_customer()

    result = repo.add(customer)

    assert result == customer

    stored = repo.get(str(customer.id))

    assert stored is not None
    assert stored.id == customer.id
    assert stored.name == customer.name
    assert stored.email == customer.email
    assert stored.phone == customer.phone
    assert stored.status == customer.status

    repo.conn.close()


def test_get_existing_customer(tmp_path):
    repo = create_repository(tmp_path)

    customer = create_customer()
    repo.add(customer)

    result = repo.get(str(customer.id))

    assert result is not None
    assert result.id == customer.id
    assert result.name == customer.name
    assert result.email == customer.email
    assert result.phone == customer.phone
    assert result.status == CustomerStatusEnum.ACTIVE

    repo.conn.close()


def test_get_non_existing_customer(tmp_path):
    repo = create_repository(tmp_path)

    random_id = str(uuid4())

    result = repo.get(random_id)

    assert result is None

    repo.conn.close()


def test_get_all_customers(tmp_path):
    repo = create_repository(tmp_path)

    customer1 = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0501111111",
    )

    customer2 = Customer(
        name="Ali",
        email="ali@test.com",
        phone="0502222222",
    )

    repo.add(customer1)
    repo.add(customer2)

    result = repo.get_all()

    assert len(result) == 2
    assert isinstance(result[0], Customer)
    assert isinstance(result[1], Customer)

    assert result[0].id == customer1.id
    assert result[1].id == customer2.id

    repo.conn.close()


def test_get_all_empty_database(tmp_path):
    repo = create_repository(tmp_path)

    result = repo.get_all()

    assert result == []

    repo.conn.close()


def test_remove_existing_customer(tmp_path):
    repo = create_repository(tmp_path)

    customer = create_customer()
    repo.add(customer)

    result = repo.remove(str(customer.id))

    assert result is True
    assert repo.get(str(customer.id)) is None

    repo.conn.close()


def test_remove_non_existing_customer(tmp_path):
    repo = create_repository(tmp_path)

    random_id = str(uuid4())

    result = repo.remove(random_id)

    assert result is False

    repo.conn.close()


def test_update_customer(tmp_path):
    repo = create_repository(tmp_path)

    customer = create_customer()
    repo.add(customer)

    updated_customer = Customer(
        name="Updated Basheer",
        email="updated@test.com",
        phone="0559999999",
    )

    updated_customer.id = customer.id

    result = repo.update(
        str(customer.id),
        updated_customer,
    )

    assert result == updated_customer

    stored = repo.get(str(customer.id))

    assert stored is not None
    assert stored.id == customer.id
    assert stored.name == "Updated Basheer"
    assert stored.email == "updated@test.com"
    assert stored.phone == "0559999999"

    repo.conn.close()


def test_update_non_existing_customer(tmp_path):
    repo = create_repository(tmp_path)

    customer = create_customer()

    result = repo.update(
        str(uuid4()),
        customer,
    )

    assert result == customer

    repo.conn.close()
