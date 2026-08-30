import sqlite3
from uuid import UUID
from datetime import datetime
from src.rental import Rental, RentalStatusEnum
from src.customer import Customer, CustomerStatusEnum
from src.vehicle import (
    Car,
    Suv,
    Truck,
    Vehicle,
    VehicleStatusEnum,
    VehicleTypeEnum,
)


class SqlRentalRepository:

    def __init__(
        self,
        file_name: str,
        customer_repo,
        vehicle_repo,
    ):
        self.conn = sqlite3.connect(file_name)
        self.cursor = self.conn.cursor()

        self.customer_repo = customer_repo
        self.vehicle_repo = vehicle_repo

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS rentals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rental_id TEXT,
                customer_id TEXT,
                vehicle_id TEXT,
                start_date TEXT,
                end_date TEXT,
                status TEXT,
                price REAL
            )
            """
        )

        self.conn.commit()

    def add(self, obj: Rental) -> Rental:

        query = """
            INSERT INTO rentals
            (
                rental_id,
                customer_id,
                vehicle_id,
                start_date,
                end_date,
                status,
                price
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        self.cursor.execute(
            query,
            (
                str(obj.id),
                str(obj.customer.id),
                str(obj.vehicle.id),
                obj.start_date.isoformat(),
                obj.end_date.isoformat(),
                obj.status.name,
                obj.price,
            ),
        )

        self.conn.commit()

        return obj

    def get(self, id: str) -> Rental | None:

        query = """
            SELECT
                rental_id,
                customer_id,
                vehicle_id,
                start_date,
                end_date,
                status,
                price
            FROM rentals
            WHERE rental_id = ?
        """

        self.cursor.execute(query, (id,))

        result = self.cursor.fetchone()

        if result is None:
            return None

        customer = self.customer_repo.get(result[1])

        vehicle = self.vehicle_repo.get(result[2])

        if customer is None:
            return None

        if vehicle is None:
            return None

        rental = Rental(
            customer=customer,
            vehicle=vehicle,
            start_date=datetime.fromisoformat(result[3]),
            end_date=datetime.fromisoformat(result[4]),
        )

        rental.id = UUID(result[0])
        rental.status = RentalStatusEnum[result[5]]
        rental.price = result[6]

        return rental

    def get_all(self) -> list[Rental]:

        rentals: list[Rental] = []

        query = """
            SELECT
                rental_id,
                customer_id,
                vehicle_id,
                start_date,
                end_date,
                status,
                price
            FROM rentals
        """

        self.cursor.execute(query)

        result = self.cursor.fetchall()

        for item in result:

            customer = self.customer_repo.get(item[1])
            vehicle = self.vehicle_repo.get(item[2])

            if customer is None or vehicle is None:
                continue

            rental = Rental(
                customer=customer,
                vehicle=vehicle,
                start_date=datetime.fromisoformat(item[3]),
                end_date=datetime.fromisoformat(item[4]),
            )

            rental.id = UUID(item[0])
            rental.status = RentalStatusEnum[item[5]]
            rental.price = item[6]

            rentals.append(rental)

        return rentals

    def remove(self, id: str) -> bool:

        query = "DELETE FROM rentals WHERE rental_id = ?"

        self.cursor.execute(query, (id,))

        deleted = self.cursor.rowcount

        self.conn.commit()

        return deleted > 0

    def update(self, id: str, new_obj: Rental) -> Rental:

        query = """
            UPDATE rentals
            SET
                customer_id = ?,
                vehicle_id = ?,
                start_date = ?,
                end_date = ?,
                status = ?,
                price = ?
            WHERE rental_id = ?
        """

        self.cursor.execute(
            query,
            (
                str(new_obj.customer.id),
                str(new_obj.vehicle.id),
                new_obj.start_date.isoformat(),
                new_obj.end_date.isoformat(),
                new_obj.status.name,
                new_obj.price,
                id,
            ),
        )

        self.conn.commit()

        return new_obj
