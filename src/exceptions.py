class FleetRentalError(Exception):
    pass


class CustomerNotFoundError(FleetRentalError):
    pass


class VehicleNotFoundError(FleetRentalError):
    pass


class RentalNotFoundError(FleetRentalError):
    pass


class VehicleNotAvailableError(FleetRentalError):
    pass


class InvalidRentalDatesError(FleetRentalError):
    pass


class InvalidCustomerError(FleetRentalError):
    pass


class InvalidVehicleError(FleetRentalError):
    pass


class InvalidVehicleStatusError(FleetRentalError):
    pass


class InvalidPaymentError(FleetRentalError):
    pass


class InvalidNotificationError(FleetRentalError):
    pass

class InvalidRentalStatusError(FleetRentalError):
    pass

