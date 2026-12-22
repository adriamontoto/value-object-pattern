from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers.world import Iso3166Alpha3CodeValueObject


@mark.unit_testing
def test_iso3166_alpha3_code_value_object_happy_path() -> None:
    country_code = Iso3166Alpha3CodeValueObject(value='esp')

    assert type(country_code.value) is str
    assert country_code.value == 'ESP'


@mark.unit_testing
def test_iso3166_alpha3_code_value_object_conversions() -> None:
    country_code = Iso3166Alpha3CodeValueObject(value='esp')

    assert country_code.to_alpha2().value == 'ES'
    assert country_code.to_numeric().value == 724
    assert country_code.to_phone_code().value == '34'
    assert country_code.to_tld().value == 'es'


@mark.unit_testing
def test_iso3166_alpha3_code_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Iso3166Alpha3CodeValueObject value <<<ZZZ>>> is not a valid ISO 3166-1 alpha-3 country code.',
    ):
        Iso3166Alpha3CodeValueObject(value='ZZZ')


@mark.unit_testing
def test_iso3166_alpha3_code_value_object_without_phone_code_conversion() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Iso3166Alpha3CodeValueObject value <<<ATA>>> has no conversion to a phone code.',
    ):
        Iso3166Alpha3CodeValueObject(value='ATA').to_phone_code()
