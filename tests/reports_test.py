# from src import notification
# from src.rental_service import RentalService
# import pytest
# from src.repositories import json_customer
# from src.repositories import json_vehicle
# from src.repositories import json_rental
# from src.vehicle_service import VehicleService
# from src.customer_service import CustomerService
# from src.rental_service import RentalService
# from src.vehicle import Car
# from src.customer import Customer
# from src.rental import Rental
# from datetime import datetime
# from src.notifications.notification_service import NotificationService
# from src.notifications.emailnotification import EmailNotification
# from src.payments import payment
# from src.protocols.payment_processor_protocol import (
#     PaymentService,
#     CardPaymentProcessor,
# )


# @pytest.fixture
# def create_customer_service() -> CustomerService:
#     customer_service = CustomerService(json_customer)
#     customer_service.add_customer(
#         name="basheer", email="basher.fadi.basher@gmail.com", phone="01015803348"
#     )
#     return customer_service


# @pytest.fixture
# def create_car_service() -> VehicleService:
#     vehicle_service = VehicleService(json_vehicle)
#     vehicle_service.add(
#         manufacturer="toyota",
#         model="camri",
#         rate=150,
#     )
#     return vehicle_service


# @pytest.fixture
# def create_rental():

#     new_customer = Customer(
#         name="basheer", email="basher.fadi.basher@gmail.com", phone="01015803348"
#     )

#     new_vehicle = Car(manufacturer="toyota", model="camri", rate=150)

#     rental = Rental(
#         customer=new_customer,
#         vehicle=new_vehicle,
#         start_date=datetime(2026, 8, 10),
#         end_date=datetime(2026, 8, 25),
#     )
#     rental.price = rental.vehicle.calculate_total_rate(
#         (rental.end_date - rental.start_date).days
#     )

#     return rental


# @pytest.fixture
# def setup_rental_test(create_rental, create_customer_service, create_car_service):
#     rental = create_rental
#     total_rentals = 1

#     payment_processor = CardPaymentProcessor()
#     payment_service = PaymentService(payment_processor)

#     email_notification = EmailNotification()
#     notification_service = NotificationService(email_notification)

#     rental_service: RentalService = RentalService(
#         json_rental,
#         create_customer_service,
#         create_car_service,
#         payment_service,
#         notification_service,
#     )
#     cus = create_customer_service.get_customers()[0]
#     car = create_car_service.list_vehicles()[0]
#     rental_service.add_rental(
#         start_date=rental.start_date,
#         end_date=rental.end_date,
#         customer_id=cus.id,
#         payment_method=payment.PaymentMethodEnum.VISA,
#         vehicle_id=car.id,
#     )
#     return rental_service


# def rentals_count_test(setup_rental_test):
#     rental_service = setup_rental_test

#     assert rental_service.total_rental() == 1
