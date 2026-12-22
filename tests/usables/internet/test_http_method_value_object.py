from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import HttpMethodValueObject


@mark.unit_testing
def test_http_method_value_object_accepts_supported_methods() -> None:
    methods = ('CONNECT', 'DELETE', 'GET', 'HEAD', 'OPTIONS', 'PATCH', 'POST', 'PUT', 'QUERY', 'TRACE')

    for method in methods:
        value = StringMother.create(value=method)

        assert HttpMethodValueObject(value=value).value == method


@mark.unit_testing
def test_http_method_value_object_named_constructors() -> None:
    expected_methods = {
        'CONNECT': 'CONNECT',
        'DELETE': 'DELETE',
        'GET': 'GET',
        'HEAD': 'HEAD',
        'OPTIONS': 'OPTIONS',
        'PATCH': 'PATCH',
        'POST': 'POST',
        'PUT': 'PUT',
        'QUERY': 'QUERY',
        'TRACE': 'TRACE',
    }

    for constructor_name, expected_value in expected_methods.items():
        assert getattr(HttpMethodValueObject, constructor_name)().value == expected_value


@mark.unit_testing
def test_http_method_value_object_rejects_invalid_method() -> None:
    value = StringMother.create(value='FETCH')

    with assert_raises(
        expected_exception=ValueError,
        match=r'HttpMethodValueObject value <<<FETCH>>> is not a supported HTTP method.',
    ):
        HttpMethodValueObject(value=value)


@mark.unit_testing
def test_http_method_value_object_rejects_lowercase_method() -> None:
    value = StringMother.create(value='get')

    with assert_raises(
        expected_exception=ValueError,
        match=r'HttpMethodValueObject value <<<get>>> is not a supported HTTP method.',
    ):
        HttpMethodValueObject(value=value)


@mark.unit_testing
def test_http_method_value_object_rejects_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'HttpMethodValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        HttpMethodValueObject(value=StringMother.invalid_type())
