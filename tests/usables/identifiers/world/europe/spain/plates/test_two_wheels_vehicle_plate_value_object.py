from pytest import mark

from tests.usables.identifiers.world.europe.spain.plates.helpers import (
    assert_vehicle_plate_value_object_happy_path,
    assert_vehicle_plate_value_object_invalid_processed_value,
    assert_vehicle_plate_value_object_invalid_value,
)
from value_object_pattern.usables.identifiers.world.europe.spain.plates import (
    TwoWheelsVehiclePlateValueObject,
)


@mark.unit_testing
def test_two_wheels_vehicle_plate_value_object_happy_path() -> None:
    assert_vehicle_plate_value_object_happy_path(
        value_object_type=TwoWheelsVehiclePlateValueObject,
        raw_value='c-1234-abc',
        expected_value='C1234ABC',
    )


@mark.unit_testing
def test_two_wheels_vehicle_plate_value_object_invalid_value() -> None:
    assert_vehicle_plate_value_object_invalid_value(value_object_type=TwoWheelsVehiclePlateValueObject)


@mark.unit_testing
def test_two_wheels_vehicle_plate_value_object_invalid_processed_value() -> None:
    assert_vehicle_plate_value_object_invalid_processed_value(
        value_object_type=TwoWheelsVehiclePlateValueObject,
        raw_value='c-1234-abc',
        expected_value='C1234ABC',
    )
