from datetime import datetime

from src.customer import Customer
from src.vehicle import Car, Suv, Truck, VehicleStatusEnum
from src.rental import Rental, RentalStatusEnum
import pytest

from src.RentalReportService import ReportService
from src.repositories.json_rental import JsonRentalRepository
from src.repositories.json_vehicle import JsonVehicleRepository
from src.repositories.json_customer import JsonCustomerRepository



@pytest.fixture
def report_service(tmp_path):


    vehicle_repo_service = JsonVehicleRepository(tmp_path / "vehicles.json")
    customer_repo_service = JsonCustomerRepository(tmp_path /  "customers.json")
    rental_repo_service = JsonRentalRepository(tmp_path /  "rentals.json",customer_repo_service,vehicle_repo_service)

    

    return ReportService(
        rental_repo=rental_repo_service,
        vehicle_repo=vehicle_repo_service,
        customer_repo=customer_repo_service,
    )


def test_total_rentals(report_service):

    assert report_service.total_rentals() == 0




def test_total_rentals_with_rentals(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )


    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    assert report_service.total_rentals() == 0




def test_total_rentals_with_one_rental(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    customer = Customer(
        name="basheer",
        email="basher@example.com",
        phone="01015803348",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    rental = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 10),
        end_date=datetime(2026, 8, 25),
    )

    rental.price = vehicle.calculate_total_rate(15)

    rental_repo.add(rental)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    assert report_service.total_rentals() == 1



def test_total_revenue(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    customer = Customer(
        name="basheer",
        email="basheer@example.com",
        phone="01015803348",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    rental_1 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 10),
        end_date=datetime(2026, 8, 15),
    )
    rental_1.price = 500

    rental_2 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 20),
        end_date=datetime(2026, 8, 25),
    )
    rental_2.price = 700

    rental_repo.add(rental_1)
    rental_repo.add(rental_2)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    assert report_service.total_revenue() == 1200




def test_available_vehicles(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    car_1 = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    car_2 = Car(
        manufacturer="BMW",
        model="X5",
        rate=300,
    )
    car_2.status = VehicleStatusEnum.RENTED

    car_3 = Car(
        manufacturer="Mercedes",
        model="C200",
        rate=250,
    )
    car_3.status = VehicleStatusEnum.MAINTENANCE

    car_4 = Car(
        manufacturer="Honda",
        model="Civic",
        rate=120,
    )

    vehicle_repo.add(car_1)
    vehicle_repo.add(car_2)
    vehicle_repo.add(car_3)
    vehicle_repo.add(car_4)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    available = report_service.available_vehicles()

    assert len(available) == 2
    assert car_1 in available
    assert car_4 in available
    assert car_2 not in available
    assert car_3 not in available




def test_rented_vehicles(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    car_1 = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    car_2 = Car(
        manufacturer="BMW",
        model="X5",
        rate=300,
    )
    car_2.status = VehicleStatusEnum.RENTED

    car_3 = Car(
        manufacturer="Mercedes",
        model="C200",
        rate=250,
    )
    car_3.status = VehicleStatusEnum.MAINTENANCE

    car_4 = Car(
        manufacturer="Honda",
        model="Civic",
        rate=120,
    )

    vehicle_repo.add(car_1)
    vehicle_repo.add(car_2)
    vehicle_repo.add(car_3)
    vehicle_repo.add(car_4)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    rented = report_service.rented_vehicles()

    assert len(rented) == 1
    assert car_1 not in rented
    assert car_4 not in rented
    assert car_2  in rented
    assert car_3 not in rented



def test_most_rented_vehicles(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    customer = Customer(
        name="basheer",
        email="basheer@example.com",
        phone="01015803348",
    )

    car_1 = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    car_2 = Car(
        manufacturer="BMW",
        model="X5",
        rate=300,
    )

    car_3 = Car(
        manufacturer="Honda",
        model="Civic",
        rate=120,
    )

    vehicle_repo.add(car_1)
    vehicle_repo.add(car_2)
    vehicle_repo.add(car_3)

    rental_1 = Rental(
        customer=customer,
        vehicle=car_1,
        start_date=datetime(2026, 8, 1),
        end_date=datetime(2026, 8, 5),
    )
    rental_1.price = 500
    rental_1.status = RentalStatusEnum.FINISHED

    rental_2 = Rental(
        customer=customer,
        vehicle=car_1,
        start_date=datetime(2026, 8, 6),
        end_date=datetime(2026, 8, 10),
    )
    rental_2.price = 500
    rental_2.status = RentalStatusEnum.SUCCESS

    rental_3 = Rental(
        customer=customer,
        vehicle=car_2,
        start_date=datetime(2026, 8, 11),
        end_date=datetime(2026, 8, 15),
    )
    rental_3.price = 500
    rental_3.status = RentalStatusEnum.SUCCESS

    rental_4 = Rental(
        customer=customer,
        vehicle=car_3,
        start_date=datetime(2026, 8, 16),
        end_date=datetime(2026, 8, 20),
    )
    rental_4.price = 500
    rental_4.status = RentalStatusEnum.CANCELLED

    rental_repo.add(rental_1)
    rental_repo.add(rental_2)
    rental_repo.add(rental_3)
    rental_repo.add(rental_4)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    result = report_service.most_rented_vehicles(2)

    assert len(result) == 2

    assert result[0][0] == car_1
    assert result[0][1] == 2

    assert result[1][0] == car_2
    assert result[1][1] == 1


def test_revenue_by_month(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    customer = Customer(
        name="Basheer",
        email="basheer@example.com",
        phone="01015803348",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    vehicle_repo.add(vehicle)

    rental_1 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 1),
        end_date=datetime(2026, 8, 5),
    )
    rental_1.price = 500

    rental_2 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 8, 10),
        end_date=datetime(2026, 8, 15),
    )
    rental_2.price = 700

    rental_3 = Rental(
        customer=customer,
        vehicle=vehicle,
        start_date=datetime(2026, 9, 1),
        end_date=datetime(2026, 9, 5),
    )
    rental_3.price = 300

    rental_repo.add(rental_1)
    rental_repo.add(rental_2)
    rental_repo.add(rental_3)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    result = report_service.revenue_by_month()

    assert result["2026-08"] == 1200
    assert result["2026-09"] == 300


def test_revenue_by_vehicle(tmp_path):

    vehicle_file = tmp_path / "vehicles.json"
    customer_file = tmp_path / "customers.json"
    rental_file = tmp_path / "rentals.json"

    vehicle_repo = JsonVehicleRepository(str(vehicle_file))
    customer_repo = JsonCustomerRepository(str(customer_file))

    rental_repo = JsonRentalRepository(
        str(rental_file),
        customer_repo,
        vehicle_repo,
    )

    customer = Customer(
        name="Basheer",
        email="basheer@example.com",
        phone="01015803348",
    )

    car = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=150,
    )

    suv = Suv(
        manufacturer="BMW",
        model="X5",
        rate=300,
    )

    truck = Truck(
        manufacturer="Volvo",
        model="FH",
        rate=400,
    )

    vehicle_repo.add(car)
    vehicle_repo.add(suv)
    vehicle_repo.add(truck)

    rental_1 = Rental(
        customer=customer,
        vehicle=car,
        start_date=datetime(2026, 8, 1),
        end_date=datetime(2026, 8, 5),
    )
    rental_1.price = 500

    rental_2 = Rental(
        customer=customer,
        vehicle=car,
        start_date=datetime(2026, 8, 10),
        end_date=datetime(2026, 8, 15),
    )
    rental_2.price = 700

    rental_3 = Rental(
        customer=customer,
        vehicle=suv,
        start_date=datetime(2026, 8, 16),
        end_date=datetime(2026, 8, 20),
    )
    rental_3.price = 1000

    rental_4 = Rental(
        customer=customer,
        vehicle=truck,
        start_date=datetime(2026, 8, 21),
        end_date=datetime(2026, 8, 25),
    )
    rental_4.price = 1500

    rental_repo.add(rental_1)
    rental_repo.add(rental_2)
    rental_repo.add(rental_3)
    rental_repo.add(rental_4)

    report_service = ReportService(
        rental_repo=rental_repo,
        vehicle_repo=vehicle_repo,
        customer_repo=customer_repo,
    )

    result = report_service.revenue_by_vehicle()

    assert result["Car"] == 1200
    assert result["Suv"] == 1000
    assert result["Truck"] == 1500