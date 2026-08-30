import sqlite3

from pytest import Item
from src.payments.payment import Payment, PaymentMethodEnum, PaymentStatusEnum
from uuid import UUID

from src.protocols.repository import Repository
from src.rental import Rental
from src.rental_service import RentalService




class SqlPaymentRepository:
    def __init__(self, file_name, rental_repository: Repository[Rental]):
        self.conn = sqlite3.connect(file_name)
        self.cursor = self.conn.cursor()
        self.rental_repository = rental_repository
        self.cursor.execute(
            """CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY AUTOINCREMENT,payment_id TEXT,rental_id TEXT , amount DECIMAL, method TEXT, status TEXT, created_at TEXT)"""
        )
        self.conn.commit()

    def add(self, obj: Payment) -> Payment:
        query = """INSERT INTO payments (payment_id,rental_id , amount, method, status, created_at) values (?,?,?,?,?,?)"""
        self.cursor.execute(
            query,
            (
                str(obj.id),
                str(obj.rental.id),
                obj.amount,
                obj.method.name,
                obj.status.name,
                obj.created_at,
            ),
        )
        self.conn.commit()
        return obj

    def get(self, id: str) -> Payment | None:
        query = "SELECT payment_id , rental_id, amount, method, status, created_at FROM payments WHERE payment_id=?"
        self.cursor.execute(query, (id,))
        result = self.cursor.fetchone()
        if result is None:
            return None
        method = PaymentMethodEnum[result[3]]
        rental = self.rental_repository.get(result[1])
        payment_obj = Payment(
                rental=rental,
                amount=result[2],
                method=PaymentMethodEnum[result[3]],
            )
        payment_obj.id = UUID(result[0])
        payment_obj.status = PaymentStatusEnum[result[4]]

        return payment_obj
    
    def get_all(self) -> list[Payment]:
        query = """
            SELECT payment_id, rental_id, amount, method, status, created_at
            FROM payments
        """
        self.cursor.execute(query)
        result = self.cursor.fetchall()
        payments = []
        if result == []:
            return []
        for item in result:
            method = PaymentMethodEnum[item[3]]
            rental = self.rental_repository.get(item[1])
            payment_obj = Payment(
                    rental=rental,
                    amount=item[2],
                    method=PaymentMethodEnum[item[3]],
                )
            payment_obj.id = UUID(item[0])
            payment_obj.status = PaymentStatusEnum[item[4]]
            payments.append(payment_obj)

        return payments


    def remove(self, id: str) -> bool:
        query = "DELETE FROM payments where payment_id=?"
        self.cursor.execute(query, (id,))

        self.conn.commit()
        return self.cursor.rowcount > 0

    def update(self, id: str, new_obj: Payment) -> Payment:
        query = """UPDATE payments SET rental_id=?, amount=?,method=?,status=?,created_at=? WHERE payment_id=?"""
        self.cursor.execute(
            query,
            (
                str(new_obj.rental.id),
                new_obj.amount,
                new_obj.method.name,
                new_obj.status.name,
                new_obj.created_at,
                id,
            ),
        )
        self.conn.commit()
        return new_obj
