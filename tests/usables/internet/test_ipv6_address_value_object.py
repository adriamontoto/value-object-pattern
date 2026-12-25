from re import escape

from object_mother_pattern.mothers.internet import Ipv6AddressMother
from pytest import MonkeyPatch, mark, raises as assert_raises

from value_object_pattern.usables.internet import Ipv6AddressValueObject


@mark.unit_testing
def test_ipv6_address_value_object_happy_path() -> None:
    address = Ipv6AddressValueObject(value='[::1]')

    assert type(address.value) is str
    assert address.value == '::1'
    assert Ipv6AddressValueObject(value='::1/128').value == '::1'


@mark.unit_testing
def test_ipv6_address_value_object_classification_methods() -> None:
    assert Ipv6AddressValueObject(value='100::').is_reserved()
    assert Ipv6AddressValueObject(value='fd00::1').is_private()
    assert Ipv6AddressValueObject(value='2001:4860:4860::8888').is_global()
    assert Ipv6AddressValueObject(value='ff02::1').is_multicast()
    assert Ipv6AddressValueObject.UNSPECIFIED().is_unspecified()
    assert Ipv6AddressValueObject.LOOPBACK().is_loopback()
    assert Ipv6AddressValueObject(value='fe80::1').is_link_local()


@mark.unit_testing
def test_ipv6_address_value_object_invalid_value() -> None:
    value = Ipv6AddressMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'Ipv6AddressValueObject value <<<{value}>>> is not a valid IPv6 address.'),
    ):
        Ipv6AddressValueObject(value=value)


@mark.unit_testing
def test_ipv6_address_value_object_raises_invalid_ipv6_address() -> None:
    address = Ipv6AddressValueObject(value='::1')

    with assert_raises(
        expected_exception=ValueError,
        match=r'Ipv6AddressValueObject value <<<not-an-ipv6-address>>> is not a valid IPv6 address.',
    ):
        address._raise_value_is_not_valid_ipv6_address(value='not-an-ipv6-address')


@mark.unit_testing
def test_ipv6_address_value_object_rejects_invalid_normalized_value(
    monkeypatch: MonkeyPatch,
) -> None:
    address = Ipv6AddressValueObject(value='::1')

    monkeypatch.setattr(
        Ipv6AddressValueObject,
        '_ensure_value_is_normalized',
        lambda self, value: 'not-an-ipv6-address',
    )

    with assert_raises(
        expected_exception=ValueError,
        match=r'Ipv6AddressValueObject value <<<invalid-ipv6>>> is not a valid IPv6 address.',
    ):
        address._ensure_value_is_valid_ipv6_address(value='invalid-ipv6')


@mark.unit_testing
def test_ipv6_address_value_object_operators() -> None:
    lower = Ipv6AddressValueObject(value='2001:db8::9')
    higher = Ipv6AddressValueObject(value='2001:db8::10')

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]


@mark.unit_testing
def test_ipv6_address_value_object_accepts_generated_value() -> None:
    generated_value = Ipv6AddressMother.create()

    assert Ipv6AddressValueObject(value=generated_value).value == generated_value
