from object_mother_pattern.mothers.internet import HttpUrlMother, HttpsUrlMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import HttpHttpsUrlValueObject


@mark.unit_testing
def test_http_https_url_value_object_accepts_http_url() -> None:
    raw_value = HttpUrlMother.create(host_type='ipv4')

    assert HttpHttpsUrlValueObject(value=raw_value).scheme == 'http'


@mark.unit_testing
def test_http_https_url_value_object_accepts_https_url() -> None:
    raw_value = HttpsUrlMother.create(host_type='ipv4')

    assert HttpHttpsUrlValueObject(value=raw_value).scheme == 'https'


@mark.unit_testing
def test_http_https_url_value_object_invalid_scheme() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'HttpHttpsUrlValueObject value <<<ftp://example.com>>> scheme is not HTTP or HTTPS',
    ):
        HttpHttpsUrlValueObject(value='ftp://example.com')
