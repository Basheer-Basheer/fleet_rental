from encodings.uu_codec import uu_decode
import sqlite3

from uuid import uuid4, UUID

from src.vehicle import Car, Suv, Truck, Vehicle, VehicleStatusEnum, VehicleTypeEnum

# id : UUID = field(init=False,default_factory=uuid4)
# manufacturer : str
# model : str
# rate : int
# status :VehicleStatusEnum = field(init=False,default=VehicleStatusEnum.AVAILABLE)
# type : VehicleTypeEnum = field(init=False)


import sqlite3

from src.protocols.repository import Repository


class SqlVehicleRepository:
    def __init__(self, file_name):
        self.conn = sqlite3.connect(file_name)
        self.cursor = self.conn.cursor()
        self.cursor.execute(
            """CREATE TABLE IF NOT EXISTS vehicles (id INTEGER PRIMARY KEY AUTOINCREMENT,vehicle_id TEXT , manufacturer TEXT, model TEXT, rate decimal, status TEXT, type TEXT)"""
        )
        self.conn.commit()

    def add(self, obj: Vehicle) -> Vehicle:
        query = """INSERT INTO vehicles (vehicle_id , manufacturer, model, rate, status, type) values (?,?,?,?,?,?)"""
        self.cursor.execute(
            query,
            (
                str(obj.id),
                obj.manufacturer,
                obj.model,
                obj.rate,
                obj.status.name,
                obj.type.name,
            ),
        )
        self.conn.commit()
        return obj

    def get(self, id: str) -> Vehicle | None:
        query = "SELECT vehicle_id , manufacturer, model, rate, status, type FROM vehicles WHERE vehicle_id=?"
        self.cursor.execute(query, (id,))
        result = self.cursor.fetchone()
        if result is None:
            return None
        type = VehicleTypeEnum[result[5]]
        match type:
            case VehicleTypeEnum.CAR:
                veh = Car(
                    result[1],
                    result[2],
                    result[3],
                )
            case VehicleTypeEnum.SUV:
                veh = Suv(
                    result[1],
                    result[2],
                    result[3],
                )
            case VehicleTypeEnum.TRUCK:
                veh = Truck(
                    result[1],
                    result[2],
                    result[3],
                )
        veh.id = UUID(result[0])
        veh.status = VehicleStatusEnum[result[4]]

        return veh

    def get_all(self) -> list[Vehicle]:
        vehicles: list[Vehicle] = []
        query = "SELECT * FROM vehicles"
        self.cursor.execute(query)
        result = self.cursor.fetchall()
        for item in result:
            vehicle_type = VehicleTypeEnum[item[6]]
            match vehicle_type:
                case VehicleTypeEnum.CAR:
                    veh = Car(
                        item[2],
                        item[3],
                        item[4],
                    )
                case VehicleTypeEnum.SUV:
                    veh = Suv(
                        item[2],
                        item[3],
                        item[4],
                    )
                case VehicleTypeEnum.TRUCK:
                    veh = Truck(
                        item[2],
                        item[3],
                        item[4],
                    )
            veh.id = UUID(item[1])
            veh.status = VehicleStatusEnum[item[5]]

            vehicles.append(veh)
        return vehicles

    def remove(self, id: str) -> bool:
        query = "DELETE FROM vehicles where vehicle_id=?"
        self.cursor.execute(query, (id,))

        self.conn.commit()
        return self.cursor.rowcount > 0

    def update(self, id: str, new_obj: Vehicle) -> Vehicle:
        query = """UPDATE vehicles SET manufacturer=?, model=?,rate=?,status=?,type=? WHERE vehicle_id=?"""
        self.cursor.execute(
            query,
            (
                new_obj.manufacturer,
                new_obj.model,
                new_obj.rate,
                new_obj.status.name,
                new_obj.type.name,
                id,
            ),
        )
        self.conn.commit()
        return new_obj
