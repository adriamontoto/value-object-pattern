from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import DigitStringValueObject


@mark.unit_testing
def test_digit_string_value_object_happy_path() -> None:
    string_value = DigitStringValueObject(value=StringMother.numeric())

    assert type(string_value.value) is str
    assert string_value.value.isdigit()


@mark.unit_testing
def test_digit_string_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DigitStringValueObject value <<<.*>>> contains invalid characters. Only digit characters are allowed.',
    ):
        DigitStringValueObject(value=StringMother.alpha())


@mark.unit_testing
def test_digit_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        DigitStringValueObject(value=StringMother.invalid_type())
