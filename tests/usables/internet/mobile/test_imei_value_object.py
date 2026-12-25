from re import escape

from object_mother_pattern.mothers.internet import ImeiMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet.mobile import ImeiValueObject


@mark.unit_testing
def test_imei_value_object_happy_path() -> None:
    imei = ImeiValueObject(value='490-154-203-237-518')

    assert type(imei.value) is str
    assert imei.value == '490154203237518'
    assert ImeiValueObject.identification_regex().fullmatch('490-154-203-237-518')
    assert ImeiValueObject.validation_regex().fullmatch(imei.value)


@mark.unit_testing
def test_imei_value_object_luhn_checksum() -> None:
    imei = ImeiValueObject(value='490-154-203-237-518')

    assert imei._validate_luhn_checksum(imei='490154203237518')
    assert not imei._validate_luhn_checksum(imei='490154203237519')


@mark.unit_testing
def test_imei_value_object_invalid_value() -> None:
    value = ImeiMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'ImeiValueObject value <<<{value}>>> is not a valid International Mobile Equipment Identity.'),
    ):
        ImeiValueObject(value=value)


@mark.unit_testing
def test_imei_value_object_invalid_luhn_checksum() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ImeiValueObject value <<<490154203237519>>> is not a valid International Mobile Equipment Identity.',
    ):
        ImeiValueObject(value='490154203237519')


@mark.unit_testing
def test_imei_value_object_invalid_processed_value() -> None:
    imei = ImeiValueObject(value='490-154-203-237-518')

    with assert_raises(
        expected_exception=ValueError,
        match=r'ImeiValueObject value <<<490154203237518>>> is not a valid International Mobile Equipment Identity.',
    ):
        imei._ensure_value_follows_validation_regex(value=imei.value, processed_value='INVALID')


@mark.unit_testing
def test_imei_value_object_accepts_generated_value() -> None:
    generated_value = ImeiMother.create()

    assert ImeiValueObject(value=generated_value).value == generated_value
