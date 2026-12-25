from object_mother_pattern import StringMother
from object_mother_pattern.mothers.dates import StringTimezoneMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import StringTimezoneValueObject


@mark.unit_testing
def test_string_timezone_value_object_happy_path() -> None:
    timezone_value = StringTimezoneValueObject(value=StringTimezoneMother.create())

    assert type(timezone_value.value) is str


@mark.unit_testing
def test_string_timezone_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringTimezoneValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        StringTimezoneValueObject(value=StringTimezoneMother.invalid_type())


@mark.unit_testing
def test_string_timezone_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimezoneValueObject value <<<.*>>> must be a timezone.',
    ):
        StringTimezoneValueObject(value=StringMother.create())


@mark.unit_testing
def test_string_timezone_value_object_not_normalized_path() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimezoneValueObject value <<<http://>>> must be a timezone\.',
    ):
        StringTimezoneValueObject(value='http://')


@mark.unit_testing
def test_string_timezone_value_object_too_long_value() -> None:
    value = 'x' * 5000

    with assert_raises(
        expected_exception=ValueError,
        match=rf'StringTimezoneValueObject value <<<{value}>>> must be a timezone\.',
    ):
        StringTimezoneValueObject(value=value)
