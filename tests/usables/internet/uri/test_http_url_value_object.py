from re import escape

from object_mother_pattern.mothers.internet import HttpUrlMother, HttpsUrlMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import HttpUrlValueObject


@mark.unit_testing
def test_http_url_value_object_happy_path() -> None:
    raw_value = HttpUrlMother.create(host_type='ipv4')

    url = HttpUrlValueObject(value=raw_value)

    assert url.scheme == 'http'


@mark.unit_testing
def test_http_url_value_object_value_is_string() -> None:
    raw_value = HttpUrlMother.create(host_type='ipv4')

    url = HttpUrlValueObject(value=raw_value)

    assert type(url.value) is str


@mark.unit_testing
def test_http_url_value_object_invalid_scheme() -> None:
    value = HttpsUrlMother.create(host_type='ipv4')

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'HttpUrlValueObject value <<<{value}>>> scheme is not HTTP'),
    ):
        HttpUrlValueObject(value=value)
