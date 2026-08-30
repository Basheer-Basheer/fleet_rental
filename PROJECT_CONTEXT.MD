FLEET RENTAL MANAGEMENT SYSTEM
==============================

PROJECT CONTEXT
===============

PURPOSE
-------
This file is the single source of truth for the CURRENT state of the project.

The project is being built step-by-step for learning Python, OOP,
software architecture, testing, and clean code.

IMPORTANT RULE:
Do NOT move to the next phase until the current phase is:

1. Implemented
2. Tested
3. Understood
4. All tests are passing
5. Marked [DONE]

The goal is NOT to finish quickly.

The goal is to understand:
- WHAT we are building
- WHY we are building it
- HOW components communicate
- WHY each abstraction exists
- HOW to test it
- HOW to modify one component without breaking the system


==================================================
CURRENT PROJECT STATUS
==================================================

Current completed phase:

PHASE 7 - VEHICLE SERVICE [DONE]

Current next phase:

PHASE 8 - CUSTOMER SERVICE

The next task is to implement CustomerService.

DO NOT start Phase 9 until Phase 8 is:
- implemented
- tested
- understood
- all tests passing
- marked [DONE]


==================================================
CURRENT TEST STATUS
==================================================

Latest complete pytest run:

48 passed in 0.29s

Current test suite includes:

- Customer tests
- Custom Exceptions tests
- Rental tests
- Vehicle Service tests
- Vehicle tests

Current status:

48 PASSED
0 FAILED


==================================================
COMPLETED PHASES
==================================================

PHASE 0 - PROJECT SETUP
-----------------------
STATUS: [DONE]

Completed:
- fleet_rental project
- .venv
- pytest
- requirements.txt
- .gitignore
- README.md
- src/
- tests/
- data/
- src/__init__.py


PHASE 1 - CUSTOMER MODEL
------------------------
STATUS: [DONE]

Customer model exists.

Concepts learned:
- dataclass
- Enum
- UUID
- default_factory
- type hints
- validation
- pytest


PHASE 2 - VEHICLE ARCHITECTURE
------------------------------
STATUS: [DONE]

Vehicle is an ABC.

Architecture:

                    Vehicle (ABC)
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
            Car         SUV        Truck

Vehicle contains common fields and behavior.

Vehicle is abstract and cannot be instantiated directly.


PHASE 3 - VEHICLE TYPES
-----------------------
STATUS: [DONE]

Implemented:

- Car(Vehicle)
- Suv(Vehicle)
- Truck(Vehicle)

Each class implements:

calculate_total_rate()

Current pricing multipliers:

Car:
    base total * 1.10

Suv:
    base total * 1.15

Truck:
    base total * 1.20

Example:

Vehicle rate = 150
days = 10

Car:
150 * 10 * 1.10 = 1650

SUV:
150 * 10 * 1.15 = 1725

Truck:
150 * 10 * 1.20 = 1800


PHASE 4 - VEHICLE BUSINESS RULES
--------------------------------
STATUS: [DONE]

VehicleStatusEnum:

AVAILABLE
NOT_AVAILABLE
MAINTENANCE
RENTED

VehicleTypeEnum:

CAR
SUV
TRUCK

Vehicle validation exists for:

- rate
- manufacturer
- model

Vehicle status transition rules are implemented.

Important current rules:

AVAILABLE can become:
- RENTED
- MAINTENANCE
- NOT_AVAILABLE

RENTED can become:
- AVAILABLE

MAINTENANCE can become:
- AVAILABLE

NOT_AVAILABLE can become:
- AVAILABLE

Invalid transitions raise:

InvalidVehicleStatusError


PHASE 5 - RENTAL MODEL
----------------------
STATUS: [DONE]

Rental dataclass exists.

Rental contains:

- id
- customer
- vehicle
- start_date
- end_date
- status
- price

RentalStatusEnum:

PENDING
SUCCESS
FAILED

Rental price is:

field(init=False)

IMPORTANT DESIGN DECISION:

Rental does NOT independently calculate the vehicle pricing logic.

Vehicle owns the pricing calculation.

Rental will use:

vehicle.calculate_total_rate(days)

when the RentalService is implemented.

The Rental object represents the rental relationship:

Rental
 |
 +-- Customer
 |
 +-- Vehicle


PHASE 6 - CUSTOM EXCEPTIONS
----------------------------
STATUS: [DONE]

Current exceptions:

CustomerNotFoundError
VehicleNotFoundError
RentalNotFoundError
VehicleNotAvailableError
InvalidRentalDatesError
InvalidCustomerError
InvalidVehicleError
InvalidPaymentError
InvalidNotificationError

Base exception:

FleetRentalError

Vehicle-specific exception:

InvalidVehicleStatusError

Rental-specific exception:

InvalidRentalError


PHASE 7 - VEHICLE SERVICE
-------------------------
STATUS: [DONE]

VehicleService exists.

Current methods:

add_vehicle()
get_vehicle()
list_vehicles()
remove_vehicle()
change_vehicle_status()

Current VehicleService implementation concept:

VehicleService manages Vehicle objects.

It does NOT contain Car/SUV/Truck business logic.

It uses VehicleTypeEnum to decide which concrete Vehicle to create.

add_vehicle():

Input:
- manufacturer
- model
- rate
- type

The type must be:

VehicleTypeEnum

A TypedDict is used to avoid repeating:

Car(
    manufacturer=...,
    model=...,
    rate=...
)

for each vehicle type.

Current TypedDict:

class VehicleDictType(TypedDict):
    manufacturer: str
    model: str
    rate: int

Data:

data: VehicleDictType = {
    "manufacturer": manufacturer,
    "model": model,
    "rate": rate,
}

Then:

match type:
    case VehicleTypeEnum.CAR:
        new_vehicle = Car(**data)

    case VehicleTypeEnum.SUV:
        new_vehicle = Suv(**data)

    case VehicleTypeEnum.TRUCK:
        new_vehicle = Truck(**data)

VehicleService appends the new vehicle:

self.vehicles.append(new_vehicle)

and returns it.

VehicleService constructor:

def __init__(self, vehicles: list[Vehicle] | None = None):
    self.vehicles = vehicles if vehicles is not None else []

IMPORTANT:
Do NOT use a mutable default like:

vehicles=[]

The current implementation correctly avoids the mutable-default argument problem.


get_vehicle():

Input:
    id: str

Converts the string into UUID.

Invalid UUID:
    raises ValueError

If the Vehicle exists:
    returns Vehicle

If it does not exist:
    returns None


list_vehicles():

Returns:

list[Vehicle]


remove_vehicle():

Input:
    id: str

Invalid UUID:
    raises ValueError

Existing Vehicle:
    removes Vehicle
    returns True

Missing Vehicle:
    returns False


change_vehicle_status():

Input:
- id
- new_status

It first calls:

get_vehicle()

If Vehicle exists:
    vehicle.change_status(new_status)

returns True

If Vehicle does not exist:
    returns False

Invalid status transition:
    InvalidVehicleStatusError is raised from Vehicle.


==================================================
CURRENT VEHICLE ARCHITECTURE
==================================================

Vehicle:

@dataclass
class Vehicle(ABC):

Fields:

id:
    UUID
    automatically generated

manufacturer:
    str

model:
    str

rate:
    int

status:
    VehicleStatusEnum
    default AVAILABLE

type:
    VehicleTypeEnum
    defined by subclasses


Car:

Car(Vehicle)

type = VehicleTypeEnum.CAR

calculate_total_rate():
    base * 1.10


Suv:

Suv(Vehicle)

type = VehicleTypeEnum.SUV

calculate_total_rate():
    base * 1.15


Truck:

Truck(Vehicle)

type = VehicleTypeEnum.TRUCK

calculate_total_rate():
    base * 1.20


==================================================
CURRENT TEST COVERAGE
==================================================

Vehicle tests include:

- Car creation
- SUV creation
- Truck creation
- UUID generation
- inheritance
- abstract Vehicle
- validation
- default status
- price calculation
- status transitions
- invalid status transitions

VehicleService tests include:

ADD:
- add car
- add SUV
- add Truck
- add multiple vehicles
- returned object
- invalid vehicle type

GET:
- successful get
- missing vehicle
- invalid UUID

LIST:
- empty list
- populated list

REMOVE:
- successful removal
- missing vehicle
- invalid UUID

STATUS:
- successful status change
- missing vehicle
- invalid status operation
- invalid UUID


==================================================
IMPORTANT LEARNING DECISIONS
==================================================

1. Validation belongs primarily to the model when it validates
   the model's own state.

Example:

Vehicle validates:
- manufacturer
- model
- rate

VehicleService does NOT duplicate these validations.

2. VehicleService has a different validation responsibility.

VehicleService validates that:

type is an instance of VehicleTypeEnum

This is different from validating the Vehicle's own fields.

3. Vehicle owns pricing behavior.

Vehicle subclasses decide how pricing works.

Rental should NOT duplicate Car/SUV/Truck pricing logic.

RentalService will ask the Vehicle:

vehicle.calculate_total_rate(days)

4. Rental stores price:

price: float = field(init=False)

The price will be calculated when the rental is created
through the service.

5. VehicleService works with the abstraction Vehicle.

The service stores:

list[Vehicle]

rather than separate:

list[Car]
list[Suv]
list[Truck]

6. TypedDict is currently used to define the structure of
the constructor data passed into Vehicle subclasses.

7. Custom exceptions are used where domain-specific errors
are useful.

8. Tests are written immediately after implementing functionality.


==================================================
CURRENT FILE STRUCTURE
==================================================

fleet_rental/

    .venv/

    src/
        __init__.py
        customer.py
        vehicle.py
        rental.py
        exceptions.py
        vehicle_service.py

    tests/
        customer_test.py
        vehicle_test.py
        rental_test.py
        vehicle_service_test.py
        exceptions_test.py

    data/

    README.md
    requirements.txt
    .gitignore

    PROJECT_ROADMAP / progress file
    PROJECT_CONTEXT.txt


==================================================
NEXT PHASE
==================================================

PHASE 8 - CUSTOMER SERVICE
--------------------------

STATUS: [NOT STARTED]

Create:

CustomerService


Required methods:

[ ] add_customer()
[ ] get_customer()
[ ] list_customers()
[ ] remove_customer()


Business requirements:

[ ] Validate Customer existence
[ ] Raise correct exceptions
[ ] Write tests
[ ] Test successful operations
[ ] Test missing Customer
[ ] Test invalid operations


Expected architecture:

Customer
   ^
   |
CustomerService


CustomerService should manage Customer objects
in the same general style that VehicleService manages Vehicles.


==================================================
HOW TO APPROACH PHASE 8
==================================================

STEP 1:
Understand the existing Customer model.

STEP 2:
Design CustomerService before coding.

STEP 3:
Implement only the required methods.

STEP 4:
Write tests.

STEP 5:
Run pytest.

STEP 6:
Fix failures.

STEP 7:
Explain why each method exists.

STEP 8:
Only after all tests pass and the phase is understood,
mark Phase 8 as [DONE].

DO NOT start RentalService yet.


==================================================
PHASE 9 PREVIEW
==================================================

After CustomerService is complete:

Create RentalService.

Methods:

create_rental()
get_rental()
list_rentals()
return_vehicle()
cancel_rental()
calculate_price()


RentalService will eventually coordinate:

CustomerService
VehicleService
Rental
Vehicle
Customer

Important Rental business rules:

- Customer must exist
- Vehicle must exist
- Vehicle must be AVAILABLE
- Start date must be valid
- End date must be after start date
- Price must be calculated correctly
- Vehicle becomes RENTED
- Returning vehicle makes it AVAILABLE
- Cancelling rental changes Rental status


==================================================
MENTORING RULE
==================================================

The user wants to learn, not just receive finished code.

When teaching:

- Explain WHY before or alongside implementation.
- Do not blindly generate large amounts of code.
- Prefer step-by-step implementation.
- Let the user understand each design decision.
- Do not move phases prematurely.
- Tests are part of the implementation.
- Keep architecture simple until the roadmap introduces
  more advanced architecture.

The user is comfortable writing Python code and is currently
working at an early/intermediate OOP level.

Topics already practiced:

- Classes
- Dataclasses
- Enum
- UUID
- Type hints
- TypedDict
- Validation
- ABC
- abstractmethod
- inheritance
- method overriding
- polymorphism
- super()
- custom exceptions
- pytest
- pytest.raises()
- Service Layer
- basic Dependency Injection concepts


==================================================
CURRENT STOP POINT
==================================================

STOP HERE.

The next action is:

PHASE 8
CustomerService

First understand the Customer model and decide the
CustomerService API.

Do NOT implement RentalService yet.

Current project test status:

48 PASSED

Current completed phase:

PHASE 7 - VEHICLE SERVICE [DONE]

Current phase:

PHASE 8 - CUSTOMER SERVICE [NEXT]


==================================================
END OF PROJECT CONTEXT
==================================================