from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import Base36StringValueObject


@mark.unit_testing
def test_base36_string_value_object_happy_path() -> None:
    value = StringMother.base36()

    assert Base36StringValueObject(value=value).value == value
    assert Base36StringValueObject(value='').value == ''


@mark.unit_testing
def test_base36_string_value_object_invalid_value() -> None:
    for value in ('abc', 'ABC-'):
        with assert_raises(
            expected_exception=ValueError,
            match=r'Base36StringValueObject value <<<.*>>> contains invalid Base36 characters.',
        ):
            Base36StringValueObject(value=value)


@mark.unit_testing
def test_base36_string_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'.* value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',
    ):
        Base36StringValueObject(value='ABC ')


@mark.unit_testing
def test_base36_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        Base36StringValueObject(value=StringMother.invalid_type())
