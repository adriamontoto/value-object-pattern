from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet.keys import KebabCaseKeyValueObject


@mark.unit_testing
def test_kebab_case_key_value_object_happy_path() -> None:
    raw_value = f'{StringMother.kebab_case()}.{StringMother.kebab_case()}'

    key = KebabCaseKeyValueObject(value=raw_value)

    assert key.value == raw_value


@mark.unit_testing
def test_kebab_case_key_value_object_value_is_string() -> None:
    raw_value = f'{StringMother.kebab_case()}.{StringMother.kebab_case()}'

    key = KebabCaseKeyValueObject(value=raw_value)

    assert type(key.value) is str


@mark.unit_testing
def test_kebab_case_key_value_object_invalid_uppercase_letter() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens inside dot-separated segments are allowed.',  # noqa: E501
    ):
        KebabCaseKeyValueObject(value='Organization.api-keys')


@mark.unit_testing
def test_kebab_case_key_value_object_invalid_snake_case_segment() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens inside dot-separated segments are allowed.',  # noqa: E501
    ):
        KebabCaseKeyValueObject(value='organization.api_keys')


@mark.unit_testing
def test_kebab_case_key_value_object_invalid_empty_segment() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens inside dot-separated segments are allowed.',  # noqa: E501
    ):
        KebabCaseKeyValueObject(value='organization..api-keys')


@mark.unit_testing
def test_kebab_case_key_value_object_invalid_leading_dot() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens inside dot-separated segments are allowed.',  # noqa: E501
    ):
        KebabCaseKeyValueObject(value='.organization.api-keys')


@mark.unit_testing
def test_kebab_case_key_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        KebabCaseKeyValueObject(value=StringMother.empty())


@mark.unit_testing
def test_kebab_case_key_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        KebabCaseKeyValueObject(value=StringMother.not_trimmed())


@mark.unit_testing
def test_kebab_case_key_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'KebabCaseKeyValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        KebabCaseKeyValueObject(value=StringMother.invalid_type())
