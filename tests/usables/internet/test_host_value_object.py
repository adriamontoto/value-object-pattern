from re import escape

from object_mother_pattern.mothers.internet import HostMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import HostValueObject


@mark.unit_testing
def test_host_value_object_accepts_domain() -> None:
    host = HostValueObject(value='Example.COM')

    assert type(host.value) is str
    assert host.value == 'example.com'
    assert host.is_domain()
    assert not host.is_ipv4_address()
    assert not host.is_ipv6_address()


@mark.unit_testing
def test_host_value_object_accepts_localhost() -> None:
    host = HostValueObject(value='LOCALHOST.')

    assert host.value == 'localhost'
    assert host.is_domain()
    assert not host.is_ipv4_address()
    assert not host.is_ipv6_address()


@mark.unit_testing
def test_host_value_object_accepts_ipv4_address() -> None:
    assert HostValueObject(value=HostMother.ipv4_address()).is_ipv4_address()


@mark.unit_testing
def test_host_value_object_accepts_ipv6_address() -> None:
    assert HostValueObject(value=HostMother.ipv6_address()).is_ipv6_address()


@mark.unit_testing
def test_host_value_object_invalid_value() -> None:
    value = HostMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'HostValueObject value <<<{value}>>> must be a domain or an IPv4 or IPv6 address.'),
    ):
        HostValueObject(value=value)
