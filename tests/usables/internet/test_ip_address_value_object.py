from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import IpAddressValueObject


@mark.unit_testing
def test_ip_address_value_object_accepts_ipv4_address() -> None:
    ip_address = IpAddressValueObject(value='192.168.0.1')

    assert type(ip_address.value) is str
    assert ip_address.is_ipv4_address()
    assert not ip_address.is_ipv6_address()


@mark.unit_testing
def test_ip_address_value_object_accepts_ipv6_address() -> None:
    ip_address = IpAddressValueObject(value='2001:db8::1')

    assert ip_address.is_ipv6_address()
    assert not ip_address.is_ipv4_address()


@mark.unit_testing
def test_ip_address_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'IpAddressValueObject value <<<example.com>>> must be an IPv4 or IPv6 address.',
    ):
        IpAddressValueObject(value='example.com')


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
