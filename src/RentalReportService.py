import datetime
from typing import Any

from src.customer import Customer
from src.protocols.repository import Repository
from src.rental import Rental, RentalStatusEnum
from src.vehicle import Vehicle, VehicleStatusEnum
from collections import Counter, defaultdict


class ReportService:

    def __init__(
        self,
        rental_repo: Repository,
        vehicle_repo: Repository,
        customer_repo: Repository,
    ):
        self.rental_repo = rental_repo
        self.vehicle_repo = vehicle_repo
        self.customer_repo = customer_repo

    def total_rentals(self) -> int:
        return len(self.rental_repo.get_all())

    def total_revenue(self) -> int | float:
        rentals = self.rental_repo.get_all()

        return sum(rental.price for rental in rentals)

    def available_vehicles(self) -> list[Vehicle] | None:
        vehicles = self.vehicle_repo.get_all()

        return [
            vehicle
            for vehicle in vehicles
            if vehicle.status == VehicleStatusEnum.AVAILABLE
        ]

    def rented_vehicles(self) -> list[Vehicle] | None:
        vehicles = self.vehicle_repo.get_all()

        return [
            vehicle
            for vehicle in vehicles
            if vehicle.status == VehicleStatusEnum.RENTED
        ]

    def maintenance_vehicles(self) -> list[Vehicle]:
        vehicles = self.vehicle_repo.get_all()

        return [
            vehicle
            for vehicle in vehicles
            if vehicle.status == VehicleStatusEnum.MAINTENANCE
        ]

    def not_available_vehicles(self) -> list[Vehicle] | None:
        vehicles = self.vehicle_repo.get_all()
        return [
            vehicle
            for vehicle in vehicles
            if vehicle.status == VehicleStatusEnum.NOT_AVAILABLE
        ]

    def most_rented_vehicles(self, n: int) -> list[tuple[Vehicle, int]]:
        rents = self.rental_repo.get_all()

        good_rents = [
            rent.vehicle.id
            for rent in rents
            if rent.status
            in (
                RentalStatusEnum.FINISHED,
                RentalStatusEnum.SUCCESS,
            )
        ]

        counts = Counter(good_rents).most_common(n)
        result = []

        for vehicle_id, count in counts:
            vehicle = self.vehicle_repo.get(str(vehicle_id))
            result.append((vehicle, count))

        return result

    def most_active_customers(self, n: int) -> list[tuple[Customer, int]]:
        rents = self.rental_repo.get_all()

        good_rents = [
            rent.customer.id
            for rent in rents
            if rent.status
            in (
                RentalStatusEnum.FINISHED,
                RentalStatusEnum.SUCCESS,
            )
        ]

        counts = Counter(good_rents).most_common(n)

        result = []

        for customer_id, count in counts:
            customer = self.customer_repo.get(id=str(customer_id))

            result.append((customer, count))

        return result



    def revenue_by_month(self):
        rentals : list[Rental] = self.rental_repo.get_all()

        revenues = defaultdict(float)

        for rental in rentals :
            month = rental.start_date.strftime("%Y-%m")
            revenues[month] += rental.price

        return dict(revenues)

        
    def revenue_by_vehicle(self):
        rentals : list[Rental] = self.rental_repo.get_all()

        revenues = defaultdict(float)

        for rental in rentals :
            vehicle = rental.vehicle.type.name.capitalize()
            revenues[vehicle] += rental.price

        return dict(revenues)

        