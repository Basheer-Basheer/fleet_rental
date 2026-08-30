import datetime
from src.RentalReportService import ReportService
from src.customer_service import CustomerService
from src.exceptions import FleetRentalError
from src.notifications.emailnotification import EmailNotification
from src.notifications.notification_service import NotificationService
from src.payments.payment import PaymentMethodEnum
from src.protocols.payment_processor_protocol import (
    BankPaymentProcessor,
    VISAPaymentProcessor,
    CashPaymentProcessor,
    PaybalPaymentProcessor,
    PaymentService,
)
from src.rental_service import RentalService
from src.repositories.json_customer import JsonCustomerRepository
from src.repositories.json_rental import JsonRentalRepository
from src.repositories.json_vehicle import JsonVehicleRepository
from src.vehicle import VehicleTypeEnum
from src.vehicle_service import VehicleService


def main():
    customer_json_repo = JsonCustomerRepository(r"data\customers.json")
    customer_service = CustomerService(customer_json_repo)

    vehicle_json_repo = JsonVehicleRepository(r"data\vehicles.json")
    vehicle_service = VehicleService(vehicle_json_repo)

    payment_service = PaymentService(
        {
            PaymentMethodEnum.CASH: CashPaymentProcessor(),
            PaymentMethodEnum.VISA: VISAPaymentProcessor(),
            PaymentMethodEnum.BANK_TRANSFER: BankPaymentProcessor(),
            PaymentMethodEnum.PAYPAL: PaybalPaymentProcessor(),
        }
    )

    email_notification = EmailNotification()
    notification_service = NotificationService(email_notification)

    rentalJson = JsonRentalRepository(
        r"data\rentals.json",
        customer_repo=customer_json_repo,
        vehicles_repo=vehicle_json_repo,
    )
    rental_service = RentalService(
        rentalJson,
        customer_service,
        vehicle_service,
        payment_service,
        notification_service,
    )

    rental_repo = JsonRentalRepository(r"data\rentals.json",customer_json_repo,vehicle_json_repo)
    rental_report_service = ReportService(rental_repo,vehicle_json_repo,customer_json_repo)
        

    while True:
        print("==============================")
        print("       FLEET RENTAL SYSTEM")
        print("==============================")
        print("1. Customers")
        print("2. Vehicles")
        print("3. Rentals")
        print("4. Reports")
        print("5. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            print("Customers")

            while True:

                try:
                    print("==============================")
                    print("       Customer SYSTEM        ")
                    print("==============================")
                    print("1. Add Customers")
                    print("2. Delete Customer")
                    print("3. Get Customer")
                    print("4. Get All Customers")
                    print("5. Back to the main menu...")

                    customer_module_choice = input("Choose an option: ")
                    if customer_module_choice == "1":
                        cus_name = input("Insert the name ... ")
                        cus_email = input("Insert the email ... ")
                        cus_phone = input("Insert the phone ... ")
                        customer = customer_service.add_customer(
                            name=cus_name, email=cus_email, phone=cus_phone
                        )

                        print(f"Customer created successfully.")
                        print(f"Customer ID: {customer.id}")
                    elif customer_module_choice == "2":
                        cus_id = input("Please insert the customer id ...")
                        customer_service.remove_customer(customer_id=cus_id)
                    elif customer_module_choice == "3":
                        cus_id = input("Please insert the customer id ...")
                        customer = customer_service.get_customer(customer_id=cus_id)
                        print(f"customer {customer.name} - email:{customer.email}")
                    elif customer_module_choice == "4":
                        customers = customer_service.get_customers()
                        for number, customer in enumerate(customers, start=1):
                            print(f"customer {number} is {customer.name}")
                    elif customer_module_choice == "5":
                        break
                    else:
                        print("Please insert a valid option .... ")
                except ValueError as e:
                    print(e)
                except TypeError as e:
                    print(e)
                except FleetRentalError as e:
                    print(e)

        elif choice == "2":
            print("Vehicles")
            while True:

                try:
                    print("==============================")
                    print("       Vehicle SYSTEM        ")
                    print("==============================")
                    print("1. Add Vehicle")
                    print("2. Delete Vehicle")
                    print("3. Get Vehicle")
                    print("4. Get All Vehicles")
                    print("5. Back to the main menu...")

                    vehicle_module_choice = input("Choose an option: ")
                    if vehicle_module_choice == "1":

                        vehicle_name = input("Insert the Manufacturer ... ")
                        vehicle_model = input("Insert the model ... ")
                        vehicle_rate = int(input("Insert the rate ... "))
                        vehicle_type = input("Insert the type [ SUV, TRUCK, CAR ] ... ")
                        vehicle_type_enum = VehicleTypeEnum[vehicle_type.upper()]
                        vehicle = vehicle_service.add_vehicle(
                            manufacturer=vehicle_name,
                            model=vehicle_model,
                            rate=vehicle_rate,
                            type=vehicle_type_enum,
                        )
                        print(f"Vehicle created successfully.")
                        print(f"Vehicle ID: {vehicle.id}")

                    elif vehicle_module_choice == "2":
                        vehicle_id = input("Please insert the Vehicle id ...")
                        vehicle_service.remove_vehicle(id=vehicle_id)
                    elif vehicle_module_choice == "3":
                        vehicle_id = input("Please insert the vehicle id ...")
                        vehicle = vehicle_service.get_vehicle(vehicle_id=vehicle_id)
                        print(
                            f"vehicle {vehicle.manufacturer} - model:{vehicle.model} -> rate : {vehicle.rate}"
                        )
                    elif vehicle_module_choice == "4":
                        vehicles = vehicle_service.list_vehicles()
                        for number, vehicle in enumerate(vehicles, start=1):
                            print(
                                f"vehicle id : {str(vehicle.id)[0:5]} -- vehicle {number} is {vehicle.model} "
                            )
                    elif vehicle_module_choice == "5":
                        break
                    else:
                        print("Please insert a valid option .... ")
                except ValueError as e:
                    print(e)
                except TypeError as e:
                    print(e)
                except FleetRentalError as e:
                    print(e)

        elif choice == "3":
            print("Rentals")

            while True:
                try:
                    print("==============================")
                    print("       Rentals SYSTEM        ")
                    print("==============================")
                    print("1. Add Rental")
                    print("2. Delete Rental")
                    print("3. Get Rental")
                    print("4. Get All Rentals")
                    print("5. Back to the main menu...")

                    rental_module_choice = input("Choose an option: ")
                    if rental_module_choice == "1":

                        customer_id = input("Insert the customer id ... ")
                        vehicle_id = input("Insert the vehicle id ... ")
                        print("*********** START DATE **********")
                        start_date_year = int(input("Insert the year ... "))
                        start_date_month = int(input("Insert the month ... "))
                        start_date_day = int(input("Insert the day ... "))
                        start_date = datetime.datetime(
                            start_date_year, start_date_month, start_date_day
                        )
                        print("*********** END DATE **********")
                        end_date_year = int(input("Insert the year ... "))
                        end_date_month = int(input("Insert the month ... "))
                        end_date_day = int(input("Insert the day ... "))
                        end_date = datetime.datetime(
                            end_date_year, end_date_month, end_date_day
                        )

                        payment = input(
                            "Please enter the payment method that you want [1- VISA, 2- Paybal, 3- Cash, 4- Bank Transfer]"
                        )
                        match payment:
                            case "1":
                                payment_method = PaymentMethodEnum.VISA
                            case "2":
                                payment_method = PaymentMethodEnum.PAYPAL
                            case "3":
                                payment_method = PaymentMethodEnum.CASH
                            case "4":
                                payment_method = PaymentMethodEnum.BANK_TRANSFER
                            case _:
                                print("Please enter a valid method ")
                                continue
                        new_rental = rental_service.add_rental(
                            customer_id=customer_id,
                            vehicle_id=vehicle_id,
                            start_date=start_date,
                            end_date=end_date,
                            payment_method=payment_method,
                        )

                        print(f"rent created successfully.")
                        print(f"rent ID: {new_rental.id}")

                    elif rental_module_choice == "2":
                        rental_id = input("Please insert the Rental id ...")
                        rental_service.remove_rental(rental_id)
                    elif rental_module_choice == "3":
                        rental_id = input("Please insert the Rental id ...")
                        rental = rental_service.get_rental(rental_id=rental_id)
                        print(
                            f"Rental id : {str(rental.id)[:5]} - customer:{rental.customer.name} -> price : {rental.price} -- start_date {rental.start_date} -> end_date : {rental.end_date}"
                        )

                    elif rental_module_choice == "4":
                        rentals = rental_service.get_rentals()
                        for number, rental in enumerate(rentals, start=1):
                            print(
                                f"Rental id : {str(rental.id)[:5]} - customer:{rental.customer.name} -> price : {rental.price} -- start_date{rental.    start_date} -> end_date : {rental.end_date}"
                            )

                    elif rental_module_choice == "5":
                        break
                    else:
                        print("Please insert a valid option .... ")
                except ValueError as e:
                    print(e)
                except TypeError as e:
                    print(e)
                except FleetRentalError as e:
                    print(e)

        elif choice == "4":
            print("Reports")

            while True:
                try:
                    print("==============================")
                    print("       Report SYSTEM        ")
                    print("==============================")
                    print("1. total_rentals ")
                    print("2. total_revenue ")
                    print("3. available_vehicles ")
                    print("4. rented_vehicles ")
                    print("5. maintenance_vehicles...")
                    print("6. not_available_vehicles ...")
                    print("7. most_rented_vehicles ...")
                    print("8. revenue_by_month ...")
                    print("9. revenue_by_vehicle...")
                    print("10. Back to the main menu...")
                    report_module_choice = input("Choose an option: ")

                    if report_module_choice == "1":
                        result = rental_report_service.total_rentals()
                        print(f"Total rentals is {result}")

                    elif report_module_choice == "2":
                        result = rental_report_service.total_revenue()
                        print(f"Total revenues is {result}")
                    elif report_module_choice == "3":
                        result = rental_report_service.available_vehicles()
                        for vehicle in result :
                            print(f"vehicle id {str(vehicle.id)[0:5]}--> {vehicle.model}")
                    elif report_module_choice == "4":
                        result = rental_report_service.rented_vehicles()
                        for vehicle in result :
                            print(f"vehicle id {str(vehicle.id)[0:5]}--> {vehicle.model}")

                    elif report_module_choice == "5":
                        result = rental_report_service.maintenance_vehicles()
                        for vehicle in result :
                            print(f"vehicle id {str(vehicle.id)[0:5]}--> {vehicle.model}")

                    elif report_module_choice == "6":
                        result = rental_report_service.not_available_vehicles()
                        for vehicle in result :
                            print(f"vehicle id {str(vehicle.id)[0:5]}--> {vehicle.model}")
                        
                    elif report_module_choice == "7":
                        result = rental_report_service.most_rented_vehicles()
                        for vehicle in result :
                            print(f"vehicle id {str(vehicle.id)[0:5]}--> {vehicle.model}")
                        
                    elif report_module_choice == "8":
                        result = rental_report_service.revenue_by_month()
                        for key, value in result.items():
                            print(f"month : {key} revenues is {value}")
                    elif report_module_choice == "9":
                        result = rental_report_service.revenue_by_vehicle()
                        for key, value in result.items():
                            print(f"vehicle : {key} revenues is {value}")

                    elif report_module_choice == "10":
                        break
                    else:
                        print("Please choose a valid option")
                        continue



                except ValueError as e:
                    print(e)
                except TypeError as e:
                    print(e)
                except FleetRentalError as e:
                    print(e)

        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
