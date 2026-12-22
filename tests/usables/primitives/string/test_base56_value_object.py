from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import Base56StringValueObject


@mark.unit_testing
def test_base56_string_value_object_happy_path() -> None:
    value = StringMother.base56()

    assert Base56StringValueObject(value=value).value == value
    assert Base56StringValueObject(value='').value == ''


@mark.unit_testing
def test_base56_string_value_object_invalid_value() -> None:
    for value in ('0', '1', 'I', 'O', 'l', 'o'):
        with assert_raises(
            expected_exception=ValueError,
            match=r'Base56StringValueObject value <<<.*>>> contains invalid Base56 characters.',
        ):
            Base56StringValueObject(value=value)


@mark.unit_testing
def test_base56_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        Base56StringValueObject(value=StringMother.invalid_type())
