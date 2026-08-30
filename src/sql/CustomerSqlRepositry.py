import sqlite3
import logging
from unittest import result
from uuid import UUID
from src import customer
from src.customer import Customer, CustomerStatusEnum
from src.protocols.repository import Repository


logger = logging.getLogger("fleet_rental")


class CustomerSqlRepository:
    def __init__(self, file_name):
        self.conn = sqlite3.connect(file_name)
        self.cursor = self.conn.cursor()
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY AUTOINCREMENT,customer_id TEXT, name TEXT, email TEXT, phone TEXT, status TEXT )"
        )
        self.conn.commit()

    def add(self, obj: Customer) -> Customer:

        query = """
            INSERT INTO customers
            (customer_id, name, email, phone, status)
            VALUES (?, ?, ?, ?, ?)
        """
        self.cursor.execute(
            query,
            (
                str(obj.id),
                obj.name,
                obj.email,
                obj.phone,
                obj.status.name,
            ),
        )
        self.conn.commit()

        logger.info(f"added new customer {obj.name}")
        return obj

    def get(self, id: str) -> Customer | None:
        self.cursor.execute("SELECT * FROM customers where customer_id =?", (id,))
        result = self.cursor.fetchone()
        if result is None:
            return None

        cus = Customer(
            name=result[2],
            email=result[3],
            phone=result[4],
        )
        cus.id = UUID(result[1])
        cus.status = CustomerStatusEnum[result[5]]
        return cus

    def get_all(self) -> list[Customer]:

        query = "SELECT * FROM customers"
        self.cursor.execute(query)
        result = self.cursor.fetchall()
        customers: list[Customer] = []
        for item in result:
            cus = Customer(
                name=item[2],
                email=item[3],
                phone=item[4],
            )
            cus.id = UUID(item[1])
            cus.status = CustomerStatusEnum[item[5]]
            customers.append(cus)

        return customers

    def remove(self, id: str) -> bool:

        query = "DELETE FROM customers WHERE customer_id=?"
        if self.cursor.execute(query, (id,)):
            self.conn.commit()
            return self.cursor.rowcount > 0

        else:
            return False

    def update(self, cus_id: str, new_obj: Customer) -> Customer:
        query = """UPDATE customers SET name=?, email=?,phone=?,status=? WHERE customer_id=?"""
        self.cursor.execute(
            query,
            (new_obj.name, new_obj.email, new_obj.phone, new_obj.status.name, cus_id),
        )
        self.conn.commit()
        return new_obj
