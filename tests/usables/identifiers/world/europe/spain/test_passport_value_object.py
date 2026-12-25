from re import escape

from object_mother_pattern.mothers.identifiers.countries.spain import PassportMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers.world.europe.spain import (
    PassportValueObject,
)


@mark.unit_testing
def test_passport_value_object_happy_path() -> None:
    passport_value = PassportValueObject(value='abc123456')

    assert type(passport_value.value) is str
    assert passport_value.value == 'ABC123456'
    assert PassportValueObject.identification_regex().fullmatch('abc123456')
    assert PassportValueObject.validation_regex().fullmatch(passport_value.value)


@mark.unit_testing
def test_passport_value_object_invalid_value() -> None:
    value = PassportMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'PassportValueObject value <<<{value}>>> is not a valid Spanish passport.'),
    ):
        PassportValueObject(value=value)


@mark.unit_testing
def test_passport_value_object_too_few_letters() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PassportValueObject value <<<A12345678>>> is not a valid Spanish passport.',
    ):
        PassportValueObject(value='A12345678')


@mark.unit_testing
def test_passport_value_object_invalid_processed_value() -> None:
    passport_value = PassportValueObject(value='abc123456')

    with assert_raises(
        expected_exception=ValueError,
        match=r'PassportValueObject value <<<ABC123456>>> is not a valid Spanish passport.',
    ):
        passport_value._ensure_value_follows_validation_regex(value='ABC123456', processed_value='INVALID')


@mark.unit_testing
def test_passport_value_object_accepts_generated_value() -> None:
    generated_value = PassportMother.create()

    assert PassportValueObject(value=generated_value).value == generated_value.upper()
