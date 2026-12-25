from re import escape

from object_mother_pattern.mothers.identifiers.countries.spain import NieMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers.world.europe.spain import NieValueObject


@mark.unit_testing
def test_nie_value_object_happy_path() -> None:
    nie_value = NieValueObject(value='x-1234567-l')

    assert type(nie_value.value) is str
    assert nie_value.value == 'X1234567L'
    assert NieValueObject.identification_regex().fullmatch('x-1234567-l')
    assert NieValueObject.validation_regex().fullmatch(nie_value.value)


@mark.unit_testing
def test_nie_value_object_invalid_value() -> None:
    value = NieMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'NieValueObject value <<<{value}>>> is not a valid Spanish NIE.'),
    ):
        NieValueObject(value=value)


@mark.unit_testing
def test_nie_value_object_invalid_control_letter() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NieValueObject value <<<X1234567T>>> is not a valid Spanish NIE.',
    ):
        NieValueObject(value='X1234567T')


@mark.unit_testing
def test_nie_value_object_invalid_processed_value() -> None:
    nie_value = NieValueObject(value='x-1234567-l')

    with assert_raises(
        expected_exception=ValueError,
        match=r'NieValueObject value <<<X1234567L>>> is not a valid Spanish NIE.',
    ):
        nie_value._ensure_value_follows_validation_regex(value='X1234567L', processed_value='INVALID')


@mark.unit_testing
def test_nie_value_object_accepts_generated_value() -> None:
    generated_value = NieMother.create()

    assert NieValueObject(value=generated_value).value == generated_value.upper()
