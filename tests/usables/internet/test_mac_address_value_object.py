from re import escape

from object_mother_pattern.mothers.internet import MacAddressMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import MacAddressValueObject


@mark.unit_testing
def test_mac_address_value_object_accepts_raw_format() -> None:
    assert MacAddressValueObject(value='d5b9eb4dc2cc').value == 'D5B9EB4DC2CC'


@mark.unit_testing
def test_mac_address_value_object_accepts_universal_format() -> None:
    assert MacAddressValueObject(value='d5:b9:eb:4d:c2:cc').value == 'D5B9EB4DC2CC'


@mark.unit_testing
def test_mac_address_value_object_accepts_windows_format() -> None:
    assert MacAddressValueObject(value='d5-b9-eb-4d-c2-cc').value == 'D5B9EB4DC2CC'


@mark.unit_testing
def test_mac_address_value_object_accepts_cisco_format() -> None:
    assert MacAddressValueObject(value='d5b9.eb4d.c2cc').value == 'D5B9EB4DC2CC'


@mark.unit_testing
def test_mac_address_value_object_accepts_space_format() -> None:
    assert MacAddressValueObject(value='d5 b9 eb 4d c2 cc').value == 'D5B9EB4DC2CC'


@mark.unit_testing
def test_mac_address_value_object_conversions() -> None:
    mac_address = MacAddressValueObject(value='d5:b9:eb:4d:c2:cc')

    assert mac_address.to_raw().value == 'D5B9EB4DC2CC'
    assert mac_address.to_universal().value == 'D5:B9:EB:4D:C2:CC'
    assert mac_address.to_windows().value == 'D5-B9-EB-4D-C2-CC'
    assert mac_address.to_cisco().value == 'D5B9.EB4D.C2CC'
    assert mac_address.to_space().value == 'D5 B9 EB 4D C2 CC'


@mark.unit_testing
def test_mac_address_value_object_classmethods() -> None:
    assert MacAddressValueObject.NULL().value == '000000000000'
    assert MacAddressValueObject.BROADCAST().value == 'FFFFFFFFFFFF'


@mark.unit_testing
def test_mac_address_value_object_invalid_value() -> None:
    value = MacAddressMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'MacAddressValueObject value <<<{value}>>> is not a valid MAC address.'),
    ):
        MacAddressValueObject(value=value)


@mark.unit_testing
def test_mac_address_value_object_formatting_returns_none_for_unknown_mac_address() -> None:
    mac_address = MacAddressValueObject(value='d5:b9:eb:4d:c2:cc')

    assert mac_address._ensure_value_is_formatted(value='invalid') is None


@mark.unit_testing
def test_mac_address_value_object_accepts_generated_value() -> None:
    generated_value = MacAddressMother.raw_format()

    assert MacAddressValueObject(value=generated_value).value == generated_value.upper()
