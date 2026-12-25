from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet.keys import SnakeCaseKeyValueObject


@mark.unit_testing
def test_snake_case_key_value_object_happy_path() -> None:
    raw_value = f'{StringMother.snake_case()}.{StringMother.snake_case()}'

    key = SnakeCaseKeyValueObject(value=raw_value)

    assert key.value == raw_value


@mark.unit_testing
def test_snake_case_key_value_object_value_is_string() -> None:
    raw_value = f'{StringMother.snake_case()}.{StringMother.snake_case()}'

    key = SnakeCaseKeyValueObject(value=raw_value)

    assert type(key.value) is str


@mark.unit_testing
def test_snake_case_key_value_object_invalid_uppercase_letter() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single underscores inside dot-separated segments are allowed.',  # noqa: E501
    ):
        SnakeCaseKeyValueObject(value='Organization.api_keys')


@mark.unit_testing
def test_snake_case_key_value_object_invalid_hyphenated_segment() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single underscores inside dot-separated segments are allowed.',  # noqa: E501
    ):
        SnakeCaseKeyValueObject(value='organization.api-keys')


@mark.unit_testing
def test_snake_case_key_value_object_invalid_empty_segment() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single underscores inside dot-separated segments are allowed.',  # noqa: E501
    ):
        SnakeCaseKeyValueObject(value='organization..api_keys')


@mark.unit_testing
def test_snake_case_key_value_object_invalid_leading_dot() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single underscores inside dot-separated segments are allowed.',  # noqa: E501
    ):
        SnakeCaseKeyValueObject(value='.organization.api_keys')


@mark.unit_testing
def test_snake_case_key_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        SnakeCaseKeyValueObject(value=StringMother.empty())


@mark.unit_testing
def test_snake_case_key_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        SnakeCaseKeyValueObject(value=StringMother.not_trimmed())


@mark.unit_testing
def test_snake_case_key_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SnakeCaseKeyValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        SnakeCaseKeyValueObject(value=StringMother.invalid_type())
