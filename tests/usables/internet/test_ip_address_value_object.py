from re import escape

from object_mother_pattern.mothers.internet import IpAddressMother, Ipv4AddressMother, Ipv6AddressMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import IpAddressValueObject


@mark.unit_testing
def test_ip_address_value_object_accepts_ipv4_address() -> None:
    ip_address = IpAddressValueObject(value=Ipv4AddressMother.create())

    assert type(ip_address.value) is str
    assert ip_address.is_ipv4_address()
    assert not ip_address.is_ipv6_address()


@mark.unit_testing
def test_ip_address_value_object_accepts_ipv6_address() -> None:
    ip_address = IpAddressValueObject(value=Ipv6AddressMother.create())

    assert ip_address.is_ipv6_address()
    assert not ip_address.is_ipv4_address()


@mark.unit_testing
def test_ip_address_value_object_invalid_value() -> None:
    value = IpAddressMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'IpAddressValueObject value <<<{value}>>> must be an IPv4 or IPv6 address.'),
    ):
        IpAddressValueObject(value=value)


@mark.unit_testing
def test_ip_address_value_object_operators() -> None:
    lower = IpAddressValueObject(value='10.0.0.9')
    higher = IpAddressValueObject(value='10.0.0.10')

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]


@mark.unit_testing
def test_ip_address_value_object_operators_raise_when_versions_are_different() -> None:
    with assert_raises(expected_exception=TypeError, match=r'^10\.0\.0\.1 and ::1 are not of the same version$'):
        _ = IpAddressValueObject(value='10.0.0.1') < IpAddressValueObject(value='::1')
