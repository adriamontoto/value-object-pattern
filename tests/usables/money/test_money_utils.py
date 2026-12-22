from pytest import mark

from value_object_pattern.usables.money import utils as money_utils
from value_object_pattern.usables.utils import validate_luhn_checksum


@mark.unit_testing
def test_money_utils_load_iban_lengths() -> None:
    money_utils.get_iban_lengths.cache_clear()

    assert money_utils.get_iban_lengths()['GB'] == 22


@mark.unit_testing
def test_money_utils_load_current_iso4217_codes() -> None:
    money_utils.get_iso4217_alpha3_codes.cache_clear()

    codes = money_utils.get_iso4217_alpha3_codes()

    assert len(codes) == 178
    assert {'EUR', 'USD', 'XAD'} <= set(codes)
    assert 'BGN' not in codes


@mark.unit_testing
def test_validate_luhn_checksum() -> None:
    assert validate_luhn_checksum(value='4111111111111111')
    assert not validate_luhn_checksum(value='4111111111111112')
