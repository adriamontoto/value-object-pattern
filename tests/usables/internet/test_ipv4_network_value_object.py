from object_mother_pattern.mothers.internet import Ipv4NetworkMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import Ipv4NetworkValueObject


@mark.unit_testing
def test_ipv4_network_value_object_happy_path() -> None:
    raw_network = Ipv4NetworkMother.create()

    network = Ipv4NetworkValueObject(value=raw_network)

    assert type(network.value) is str
    assert network.value == raw_network


@mark.unit_testing
def test_ipv4_network_value_object_hosts() -> None:
    network = Ipv4NetworkValueObject(value='192.168.0.0/30')

    assert [address.value for address in network.hosts()] == [
        '192.168.0.1',
        '192.168.0.2',
    ]


@mark.unit_testing
def test_ipv4_network_value_object_all_addresses() -> None:
    network = Ipv4NetworkValueObject(value='192.168.0.0/30')

    assert [address.value for address in network.all_addresses()] == [
        '192.168.0.0',
        '192.168.0.1',
        '192.168.0.2',
        '192.168.0.3',
    ]


@mark.unit_testing
def test_ipv4_network_value_object_network_properties() -> None:
    network = Ipv4NetworkValueObject(value='192.168.0.0/30')

    assert network.get_network().value == '192.168.0.0'
    assert network.get_broadcast().value == '192.168.0.3'
    assert network.get_mask() == 30
    assert network.get_number_addresses() == 4


@mark.unit_testing
def test_ipv4_network_value_object_invalid_mask() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Ipv4NetworkValueObject value <<<192.168.0.0/33>>> has an invalid netmask.',
    ):
        Ipv4NetworkValueObject(value='192.168.0.0/33')


@mark.unit_testing
def test_ipv4_network_value_object_invalid_address() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Ipv4NetworkValueObject value <<<999.0.0.0/24>>> is not a valid IPv4 network.',
    ):
        Ipv4NetworkValueObject(value='999.0.0.0/24')
