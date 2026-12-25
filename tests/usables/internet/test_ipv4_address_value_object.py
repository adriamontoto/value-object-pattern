from re import escape

from object_mother_pattern.mothers.internet import Ipv4AddressMother
from pytest import MonkeyPatch, mark, raises as assert_raises

from value_object_pattern.usables.internet import Ipv4AddressValueObject


@mark.unit_testing
def test_ipv4_address_value_object_happy_path() -> None:
    address = Ipv4AddressValueObject(value='127.0.0.1/32')

    assert type(address.value) is str
    assert address.value == '127.0.0.1'


@mark.unit_testing
def test_ipv4_address_value_object_classification_methods() -> None:
    assert Ipv4AddressValueObject(value='240.0.0.1').is_reserved()
    assert Ipv4AddressValueObject(value='192.168.0.1').is_private()
    assert Ipv4AddressValueObject(value='8.8.8.8').is_global()
    assert Ipv4AddressValueObject(value='224.0.0.1').is_multicast()
    assert Ipv4AddressValueObject.UNSPECIFIED().is_unspecified()
    assert Ipv4AddressValueObject.LOOPBACK().is_loopback()
    assert Ipv4AddressValueObject(value='169.254.0.1').is_link_local()
    assert Ipv4AddressValueObject.BROADCAST().value == '255.255.255.255'


@mark.unit_testing
def test_ipv4_address_value_object_invalid_value() -> None:
    value = Ipv4AddressMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'Ipv4AddressValueObject value <<<{value}>>> is not a valid IPv4 address.'),
    ):
        Ipv4AddressValueObject(value=value)


@mark.unit_testing
def test_ipv4_address_value_object_raises_invalid_ipv4_address() -> None:
    address = Ipv4AddressValueObject(value='127.0.0.1')

    with assert_raises(
        expected_exception=ValueError,
        match=r'Ipv4AddressValueObject value <<<999.0.0.1>>> is not a valid IPv4 address.',
    ):
        address._raise_value_is_not_valid_ipv4_address(value='999.0.0.1')


@mark.unit_testing
def test_ipv4_address_value_object_rejects_invalid_normalized_value(
    monkeypatch: MonkeyPatch,
) -> None:
    address = Ipv4AddressValueObject(value='127.0.0.1')

    monkeypatch.setattr(
        Ipv4AddressValueObject,
        '_ensure_value_is_normalized',
        lambda self, value: '999.0.0.1',
    )

    with assert_raises(
        expected_exception=ValueError,
        match=r'Ipv4AddressValueObject value <<<invalid-ipv4>>> is not a valid IPv4 address.',
    ):
        address._ensure_value_is_valid_ipv4_address(value='invalid-ipv4')


@mark.unit_testing
def test_ipv4_address_value_object_operators() -> None:
    lower = Ipv4AddressValueObject(value='10.0.0.9')
    higher = Ipv4AddressValueObject(value='10.0.0.10')

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]


@mark.unit_testing
def test_ipv4_address_value_object_accepts_generated_value() -> None:
    generated_value = Ipv4AddressMother.create()

    assert Ipv4AddressValueObject(value=generated_value).value == generated_value
