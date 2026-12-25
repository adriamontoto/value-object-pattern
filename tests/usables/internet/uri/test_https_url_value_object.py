from re import escape

from object_mother_pattern.mothers.internet import HttpUrlMother, HttpsUrlMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import HttpsUrlValueObject


@mark.unit_testing
def test_https_url_value_object_happy_path() -> None:
    raw_value = HttpsUrlMother.create(host_type='ipv4')

    url = HttpsUrlValueObject(value=raw_value)

    assert url.scheme == 'https'


@mark.unit_testing
def test_https_url_value_object_value_is_string() -> None:
    raw_value = HttpsUrlMother.create(host_type='ipv4')

    url = HttpsUrlValueObject(value=raw_value)

    assert type(url.value) is str


@mark.unit_testing
def test_https_url_value_object_invalid_scheme() -> None:
    value = HttpUrlMother.create(host_type='ipv4')

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'HttpsUrlValueObject value <<<{value}>>> scheme is not HTTPS'),
    ):
        HttpsUrlValueObject(value=value)
