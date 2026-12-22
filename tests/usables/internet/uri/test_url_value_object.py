from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, NoReturn

from pytest import MonkeyPatch, mark, raises as assert_raises

from value_object_pattern.usables.internet import UrlValueObject
from value_object_pattern.usables.internet.uri import url_value_object as url_module
from value_object_pattern.usables.internet.uri.url_value_object import (
    join_url,
    split_netloc,
    split_url,
)


@mark.unit_testing
def test_join_url_with_all_parts() -> None:
    assert join_url('https', 'example.com', 443, 'user:pass', 'path', 'a=1', 'fragment') == (
        'https://user:pass@example.com:443/path?a=1#fragment'
    )


@mark.unit_testing
def test_join_url_with_required_parts() -> None:
    assert join_url('https', 'example.com', None, None, '', '', '') == 'https://example.com'


@mark.unit_testing
def test_join_url_with_ipv6_host() -> None:
    assert join_url('http', '::1', 8000, None, '', '', '') == 'http://[::1]:8000'


@mark.unit_testing
def test_split_url() -> None:
    scheme, netloc, path, query, fragment = split_url(value='https://example.com/path?a=1#fragment')

    assert scheme == 'https'
    assert netloc == 'example.com'
    assert path == '/path'
    assert query == 'a=1'
    assert fragment == 'fragment'


@mark.unit_testing
def test_split_netloc_with_user_information_and_port() -> None:
    assert split_netloc(value='user:pass@example.com:443') == (
        'user:pass',
        'example.com',
        443,
    )


@mark.unit_testing
def test_split_netloc_with_ipv6_address() -> None:
    assert split_netloc(value='[::1]:8000') == (None, '::1', 8000)


@mark.unit_testing
def test_split_netloc_rejects_unbracketed_ipv6_address() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match='IPv6 URL hosts must be enclosed in brackets.',
    ):
        split_netloc(value='2001:db8::1')


@mark.unit_testing
def test_url_value_object_happy_path() -> None:
    url = UrlValueObject(value='HTTPS://User:Pass@Example.COM:443/path/to?q=1#Frag')

    assert type(url.value) is str
    assert url.value == 'https://User:Pass@example.com:443/path/to?q=1#Frag'
    assert url.scheme == 'https'
    assert url.netloc == 'User:Pass@example.com:443'
    assert url.path == '/path/to'
    assert url.query == 'q=1'
    assert url.fragment == 'Frag'


@mark.unit_testing
def test_url_value_object_empty_optional_parts() -> None:
    url = UrlValueObject(value='https://example.com')

    assert url.path is None
    assert url.query is None
    assert url.fragment is None


@mark.unit_testing
def test_url_value_object_accepts_loopback_hosts() -> None:
    assert UrlValueObject(value='http://LOCALHOST:8000').value == 'http://localhost:8000'
    assert UrlValueObject(value='http://127.0.0.1:8000').value == 'http://127.0.0.1:8000'
    assert UrlValueObject(value='http://[::1]').value == 'http://[::1]'
    assert UrlValueObject(value='http://[::1]:8000').value == 'http://[::1]:8000'


@mark.unit_testing
def test_url_value_object_rejects_unbracketed_ipv6_host() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<http://::1>>> is not a valid url.',
    ):
        UrlValueObject(value='http://::1')


@mark.unit_testing
def test_url_value_object_invalid_url() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<http://\[::1>>> is not a valid url.',
    ):
        UrlValueObject(value='http://[::1')


@mark.unit_testing
def test_url_value_object_invalid_scheme() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<1https://example.com>>> contains an invalid scheme <<<>>>.',
    ):
        UrlValueObject(value='1https://example.com')


@mark.unit_testing
def test_url_value_object_invalid_user_information() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://bad user@example.com>>> has not a valid user information <<<bad user>>>.',  # noqa: E501
    ):
        UrlValueObject(value='https://bad user@example.com')


@mark.unit_testing
def test_url_value_object_invalid_host() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://not_a_domain>>> has not a valid host <<<not_a_domain>>>.',
    ):
        UrlValueObject(value='https://not_a_domain')


@mark.unit_testing
def test_url_value_object_invalid_port() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://example.com:70000>>> has not a valid port <<<70000>>>.',
    ):
        UrlValueObject(value='https://example.com:70000')


@mark.unit_testing
def test_url_value_object_non_integer_port() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://example.com:not-a-port>>> has not a valid port <<<not-a-port>>>.',
    ):
        UrlValueObject(value='https://example.com:not-a-port')


@mark.unit_testing
def test_url_value_object_validation_error_hook_is_overridable() -> None:

    class CustomUrlValueObject(UrlValueObject):
        @override
        def _raise_value_has_not_valid_host(self, value: str, host: str) -> NoReturn:
            raise RuntimeError(f'Invalid host: {host}')

    with assert_raises(expected_exception=RuntimeError, match=r'Invalid host: not_a_domain'):
        CustomUrlValueObject(value='https://not_a_domain')


@mark.unit_testing
def test_url_value_object_invalid_path() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://example.com/<bad>>> has not a valid path <<</<bad>>>.',
    ):
        UrlValueObject(value='https://example.com/<bad')


@mark.unit_testing
def test_url_value_object_invalid_query() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://example.com/\?q=<bad>>> has not a valid query <<<q=<bad>>>.',
    ):
        UrlValueObject(value='https://example.com/?q=<bad')


@mark.unit_testing
def test_url_value_object_invalid_fragment() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://example.com/#<bad>>> has not a valid fragment <<<<bad>>>.',
    ):
        UrlValueObject(value='https://example.com/#<bad')


@mark.unit_testing
def test_url_value_object_empty_url_validation() -> None:
    url: Any = UrlValueObject(value='https://example.com')

    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<>>> is not a valid url.',
    ):
        url._validate_url(value='')


@mark.unit_testing
def test_url_value_object_invalid_query_parser(monkeypatch: MonkeyPatch) -> None:
    url: Any = UrlValueObject(value='https://example.com')

    monkeypatch.setattr(url_module, 'parse_qs', lambda qs: (_ for _ in ()).throw(ValueError))

    with assert_raises(
        expected_exception=ValueError,
        match=r'UrlValueObject value <<<https://example.com/\?q=1>>> has not a valid query <<<q=1>>>.',
    ):
        url._validate_url_query(value='https://example.com/?q=1')
