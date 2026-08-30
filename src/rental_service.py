import datetime
import logging
from typing import TypedDict

from src.customer import Customer
from src.customer_service import CustomerService
from src.exceptions import RentalNotFoundError, VehicleNotAvailableError
from src.notifications.notification_service import NotificationService
from src.payments.payment import Payment, PaymentMethodEnum
from src.protocols.payment_processor_protocol import PaymentService
from src.protocols.repository import Repository
from src.rental import Rental, RentalStatusEnum
from src.repositories.json_rental import JsonRentalRepository
from src.vehicle import Vehicle, VehicleStatusEnum, VehicleTypeEnum
from src.vehicle_service import VehicleService


logger = logging.getLogger("fleet_rental")


class RentalType(TypedDict):
    customer: Customer
    vehicle: Vehicle
    start_date: datetime.datetime
    end_date: datetime.datetime


class RentalService:

    def __init__(
        self,
        rentals_repository: JsonRentalRepository[Rental],
        customer_service: CustomerService,
        vehicle_service: VehicleService,
        payment_service: PaymentService,
        notification_service: NotificationService,
    ) -> None:
        self.rentals_repository = rentals_repository
        self.customer_service = customer_service
        self.vehicle_service = vehicle_service
        self.payment_service = payment_service
        self.notification_service = notification_service

    def add_rental(
        self,
        customer_id: str,
        vehicle_id: str,
        start_date: datetime.datetime,
        end_date: datetime.datetime,
        payment_method: PaymentMethodEnum,
    ) -> bool | Rental:

        if not isinstance(customer_id, str):
            raise TypeError(
                "Customer should be an str of 'Customer' class"
            )

        if not isinstance(vehicle_id, str):
            raise TypeError(
                "Vehicle should be an str of 'Vehicle' class"
            )

        if end_date <= start_date:
            raise ValueError(
                "End date must be after start date"
            )

        customer = self.customer_service.get_customer(customer_id)
        vehicle = self.vehicle_service.get_vehicle(vehicle_id)

        if vehicle.status is not VehicleStatusEnum.AVAILABLE:
            logger.warning(
                f"Vehicle {vehicle.model} is not available"
            )
            raise VehicleNotAvailableError(
                "Vehicle is not available"
            )

        days = (end_date - start_date).days

        data: RentalType = {
            "customer": customer,
            "vehicle": vehicle,
            "start_date": start_date,
            "end_date": end_date,
        }

        new_rental = Rental(**data)

        new_rental.price = vehicle.calculate_total_rate(
            days=days
        )

        payment = Payment(
            rental=new_rental,
            amount=new_rental.price,
            method=payment_method,
        )

        logger.info(
            f"Processing payment for rental: {new_rental.price}"
        )

        payment_result = self.payment_service.process_payment(
            payment=payment
        )

        if payment_result is True:
            vehicle.change_status(
                VehicleStatusEnum.RENTED
            )

            new_rental.change_status(
                RentalStatusEnum.SUCCESS
            )

            self.rentals_repository.add(new_rental)

            self.notification_service.send_notification(
                f"Customer {new_rental.customer.name} paid "
                f"{new_rental.price} for vehicle "
                f"{new_rental.vehicle.model}",
                customer
            )

            logger.info(
                f"New rental created for vehicle {vehicle.model}"
            )

            # new_rental.vehicle.change_status(VehicleStatusEnum.RENTED)
            self.vehicle_service.vehicle_repositry.save()
            return new_rental

        logger.warning(
            f"Payment failed for rental: {new_rental.id}"
        )

        return False

    def get_rental(self, rental_id: str) -> Rental:

        if not isinstance(rental_id, str):
            raise TypeError(
                "rental_id must be a string"
            )

        rental = self.rentals_repository.get(rental_id)

        if rental:
            return rental

        raise RentalNotFoundError(
            "Rental not found ..."
        )

    def remove_rental(self,id):
        rental = self.get_rental(id)
        rental.vehicle.change_status(VehicleStatusEnum.AVAILABLE)
        self.vehicle_service.vehicle_repositry.save()
        self.rentals_repository.remove(id=id)




    def get_rentals(self) -> list[Rental]:
        return self.rentals_repository.get_all()

    def return_vehicle(self, rental_id: str) -> None:

        rental = self.rentals_repository.get(rental_id)

        if rental is None:
            raise RentalNotFoundError(
                "Rental not found ..."
            )

        rental.change_status(
            RentalStatusEnum.FINISHED
        )

        rental.vehicle.change_status(
            VehicleStatusEnum.AVAILABLE
        )

    def calculate_price(self, rental_id: str) -> float:

        rental = self.rentals_repository.get(rental_id)

        if rental is None:
            raise RentalNotFoundError(
                "Rental not found ..."
            )

        return rental.price


    def total_rental(self) -> int:
        return len(self.rentals_repository.get_all())


