from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import HttpStatusCodeValueObject


@mark.unit_testing
def test_http_status_code_value_object_accepts_lower_bound() -> None:
    value = IntegerMother.create(value=100)

    assert HttpStatusCodeValueObject(value=value).value == 100


@mark.unit_testing
def test_http_status_code_value_object_accepts_upper_bound() -> None:
    value = IntegerMother.create(value=599)

    assert HttpStatusCodeValueObject(value=value).value == 599


@mark.unit_testing
def test_http_status_code_value_object_named_constructors() -> None:
    expected_status_codes = {
        'CONTINUE': 100,
        'SWITCHING_PROTOCOLS': 101,
        'PROCESSING': 102,
        'EARLY_HINTS': 103,
        'UPLOAD_RESUMPTION_SUPPORTED': 104,
        'OK': 200,
        'CREATED': 201,
        'ACCEPTED': 202,
        'NON_AUTHORITATIVE_INFORMATION': 203,
        'NO_CONTENT': 204,
        'RESET_CONTENT': 205,
        'PARTIAL_CONTENT': 206,
        'MULTI_STATUS': 207,
        'ALREADY_REPORTED': 208,
        'IM_USED': 226,
        'MULTIPLE_CHOICES': 300,
        'MOVED_PERMANENTLY': 301,
        'FOUND': 302,
        'SEE_OTHER': 303,
        'NOT_MODIFIED': 304,
        'USE_PROXY': 305,
        'UNUSED': 306,
        'TEMPORARY_REDIRECT': 307,
        'PERMANENT_REDIRECT': 308,
        'BAD_REQUEST': 400,
        'UNAUTHORIZED': 401,
        'PAYMENT_REQUIRED': 402,
        'FORBIDDEN': 403,
        'NOT_FOUND': 404,
        'METHOD_NOT_ALLOWED': 405,
        'NOT_ACCEPTABLE': 406,
        'PROXY_AUTHENTICATION_REQUIRED': 407,
        'REQUEST_TIMEOUT': 408,
        'CONFLICT': 409,
        'GONE': 410,
        'LENGTH_REQUIRED': 411,
        'PRECONDITION_FAILED': 412,
        'CONTENT_TOO_LARGE': 413,
        'URI_TOO_LONG': 414,
        'UNSUPPORTED_MEDIA_TYPE': 415,
        'RANGE_NOT_SATISFIABLE': 416,
        'EXPECTATION_FAILED': 417,
        'IM_A_TEAPOT': 418,
        'MISDIRECTED_REQUEST': 421,
        'UNPROCESSABLE_CONTENT': 422,
        'LOCKED': 423,
        'FAILED_DEPENDENCY': 424,
        'TOO_EARLY': 425,
        'UPGRADE_REQUIRED': 426,
        'PRECONDITION_REQUIRED': 428,
        'TOO_MANY_REQUESTS': 429,
        'REQUEST_HEADER_FIELDS_TOO_LARGE': 431,
        'UNAVAILABLE_FOR_LEGAL_REASONS': 451,
        'INTERNAL_SERVER_ERROR': 500,
        'NOT_IMPLEMENTED': 501,
        'BAD_GATEWAY': 502,
        'SERVICE_UNAVAILABLE': 503,
        'GATEWAY_TIMEOUT': 504,
        'HTTP_VERSION_NOT_SUPPORTED': 505,
        'VARIANT_ALSO_NEGOTIATES': 506,
        'INSUFFICIENT_STORAGE': 507,
        'LOOP_DETECTED': 508,
        'NOT_EXTENDED': 510,
        'NETWORK_AUTHENTICATION_REQUIRED': 511,
    }

    for constructor_name, expected_value in expected_status_codes.items():
        status_code = getattr(HttpStatusCodeValueObject, constructor_name)()

        assert status_code.value == expected_value
        assert type(status_code.reason_phrase) is str


@mark.unit_testing
def test_http_status_code_value_object_reason_phrases() -> None:
    expected_reason_phrases = {
        100: 'Continue',
        104: 'Upload Resumption Supported',
        200: 'OK',
        306: 'Unused',
        308: 'Permanent Redirect',
        404: 'Not Found',
        413: 'Content Too Large',
        418: "I'm a Teapot",
        422: 'Unprocessable Content',
        510: 'Not Extended',
        511: 'Network Authentication Required',
    }

    for value, expected_reason_phrase in expected_reason_phrases.items():
        status_code = HttpStatusCodeValueObject(value=IntegerMother.create(value=value))

        assert status_code.reason_phrase == expected_reason_phrase


@mark.unit_testing
def test_http_status_code_value_object_unassigned_reason_phrase() -> None:
    status_code = HttpStatusCodeValueObject(value=IntegerMother.create(value=599))

    assert status_code.reason_phrase is None


@mark.unit_testing
def test_http_status_code_value_object_rejects_value_below_range() -> None:
    value = IntegerMother.create(value=99)

    with assert_raises(
        expected_exception=ValueError,
        match=r'HttpStatusCodeValueObject value <<<99>>> must be between 100 and 599.',
    ):
        HttpStatusCodeValueObject(value=value)


@mark.unit_testing
def test_http_status_code_value_object_rejects_value_above_range() -> None:
    value = IntegerMother.create(value=600)

    with assert_raises(
        expected_exception=ValueError,
        match=r'HttpStatusCodeValueObject value <<<600>>> must be between 100 and 599.',
    ):
        HttpStatusCodeValueObject(value=value)


@mark.unit_testing
def test_http_status_code_value_object_rejects_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'HttpStatusCodeValueObject value <<<.*>>> must be an integer. Got <<<.*>>> type.',
    ):
        HttpStatusCodeValueObject(value=IntegerMother.invalid_type())
