import json
from datetime import datetime

import pytest

from src.customer import Customer, CustomerStatusEnum
from src.rental import Rental, RentalStatusEnum
from src.vehicle import Car, VehicleStatusEnum

from src.repositories.json_customer import JsonCustomerRepository
from src.repositories.json_vehicle import JsonVehicleRepository
from src.repositories.json_rental import JsonRentalRepository


def test_load_rental_from_json(tmp_path):
    # -------------------------
    # Arrange
    # -------------------------

    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
        
    )

    customer.status = CustomerStatusEnum.ACTIVE
    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
        
    )
    vehicle.status = VehicleStatusEnum.AVAILABLE
    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status" : customer.status.name
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status" : vehicle.status.name
                }
            ]
        )
    )
    

    rental_path.write_text(
        json.dumps(
            [
                {
                    "id": "11111111-1111-1111-1111-111111111111",
                    "customer_id": str(customer.id),
                    "vehicle_id": str(vehicle.id),
                    "price": 220.0,
                    "status": "PENDING",
                    "start_date": "2026-08-25T10:00:00",
                    "end_date": "2026-08-27T10:00:00",
                }
            ]
        )
    )

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    # -------------------------
    # Act
    # -------------------------

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    rentals = rental_repo.get_all()

    # -------------------------
    # Assert
    # -------------------------

    assert len(rentals) == 1

    rental = rentals[0]

    assert rental.customer.id == customer.id
    assert rental.vehicle.id == vehicle.id

    assert rental.price == 220.0
    assert rental.status == RentalStatusEnum.PENDING

    assert rental.start_date == datetime.fromisoformat(
        "2026-08-25T10:00:00"
    )

    assert rental.end_date == datetime.fromisoformat(
        "2026-08-27T10:00:00"
    )
def test_add_rental(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    # استخدم نفس JSON schema الموجود عندك
    # هنا يفترض أن customer JSON يحتاج status
    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    # استخدم نفس schema الموجود في JsonVehicleRepository
    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status" : vehicle.status.name
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 8, 25, 10, 0),
        end_date=datetime(2026, 8, 27, 10, 0),
    )

    result = repo.add(rental)

    assert result is rental
    assert len(repo.get_all()) == 1
    assert repo.get(str(rental.id)) is rental
    
def test_get_rental(tmp_path):
    # -------------------------
    # Arrange
    # -------------------------

    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 8, 25, 10, 0),
        end_date=datetime(2026, 8, 27, 10, 0),
    )

    # -------------------------
    # Act
    # -------------------------

    rental_repo.add(rental)

    result = rental_repo.get(str(rental.id))

    # -------------------------
    # Assert
    # -------------------------

    assert result is rental
    
    
def test_get_rental_not_found(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    result = rental_repo.get(
        "11111111-1111-1111-1111-111111111111"
    )

    assert result is None
    
def test_remove_rental(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 8, 25, 10, 0),
        end_date=datetime(2026, 8, 27, 10, 0),
    )

    rental_repo.add(rental)

    result = rental_repo.remove(str(rental.id))

    assert result is True
    assert rental_repo.get(str(rental.id)) is None
    
    
def test_remove_rental_not_found(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    result = rental_repo.remove(
        "11111111-1111-1111-1111-111111111111"
    )

    assert result is False
    
def test_update_rental(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    old_rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 8, 25, 10, 0),
        end_date=datetime(2026, 8, 27, 10, 0),
    )

    rental_repo.add(old_rental)

    old_id = old_rental.id

    new_rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 9, 1, 10, 0),
        end_date=datetime(2026, 9, 5, 10, 0),
    )

    result = rental_repo.update(
        str(old_id),
        new_rental,
    )

    assert result is new_rental
    assert result.id == old_id
    assert rental_repo.get(str(old_id)) is new_rental
    
    
def test_update_rental_not_found(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    new_rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 9, 1, 10, 0),
        end_date=datetime(2026, 9, 5, 10, 0),
    )

    with pytest.raises(ValueError, match="Object not found"):
        rental_repo.update(
            "11111111-1111-1111-1111-111111111111",
            new_rental,
        )



def test_get_rental_invalid_uuid(tmp_path):
    rental_path = tmp_path / "rentals.json"
    rental_path.write_text("[]")

    # ما منحتاج Customer/Vehicle هون
    # لأننا فقط نختبر UUID validation
    rental_repo = JsonRentalRepository(
        str(rental_path),
        None,
        None,
    )

    with pytest.raises(
        ValueError,
        match="Please insert a valid UUID.",
    ):
        rental_repo.get("not-a-valid-uuid")
        
        
def test_remove_rental_invalid_uuid(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    with pytest.raises(
        ValueError,
        match="Please insert a valid UUID.",
    ):
        rental_repo.remove("not-a-valid-uuid")
        
        
def test_save_rental(tmp_path):
    customer = Customer(
        name="Basheer",
        email="basheer@test.com",
        phone="0500000000",
    )

    vehicle = Car(
        manufacturer="Toyota",
        model="Camry",
        rate=100,
    )

    customer_path = tmp_path / "customers.json"
    vehicle_path = tmp_path / "vehicles.json"
    rental_path = tmp_path / "rentals.json"

    customer_path.write_text(
        json.dumps(
            [
                {
                    "id": str(customer.id),
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "status": customer.status.name,
                }
            ]
        )
    )

    vehicle_path.write_text(
        json.dumps(
            [
                {
                    "id": str(vehicle.id),
                    "manufacturer": vehicle.manufacturer,
                    "model": vehicle.model,
                    "rate": vehicle.rate,
                    "type": "CAR",
                    "status": vehicle.status.name,
                }
            ]
        )
    )

    rental_path.write_text("[]")

    customer_repo = JsonCustomerRepository(str(customer_path))
    vehicle_repo = JsonVehicleRepository(str(vehicle_path))

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    rental = Rental(
        customer=customer_repo.get(str(customer.id)),
        vehicle=vehicle_repo.get(str(vehicle.id)),
        start_date=datetime(2026, 8, 25, 10, 0),
        end_date=datetime(2026, 8, 27, 10, 0),
    )
    rental.price = rental.vehicle.calculate_total_rate((rental.end_date - rental.start_date).days )
    rental_repo.add(rental)
    
    rental_repo.save()

    with open(rental_path, "r") as file:
        data = json.load(file)

    assert len(data) == 1

    assert data[0]["id"] == str(rental.id)
    assert data[0]["customer_id"] == str(customer.id)
    assert data[0]["vehicle_id"] == str(vehicle.id)
    assert data[0]["price"] == rental.price
    assert data[0]["status"] == rental.status.name
    assert data[0]["start_date"] == rental.start_date.isoformat()
    assert data[0]["end_date"] == rental.end_date.isoformat()
    
    
def test_load_rental_missing_file(tmp_path):
    rental_path = tmp_path / "rentals.json"

    customer_repo = JsonCustomerRepository(
        str(tmp_path / "customers.json")
    )
    vehicle_repo = JsonVehicleRepository(
        str(tmp_path / "vehicles.json")
    )

    rental_repo = JsonRentalRepository(
        str(rental_path),
        customer_repo,
        vehicle_repo,
    )

    assert rental_repo.get_all() == []