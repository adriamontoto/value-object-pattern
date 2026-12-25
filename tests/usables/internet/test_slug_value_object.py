from object_mother_pattern import StringMother
from object_mother_pattern.mothers.internet import SlugMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import SlugValueObject


@mark.unit_testing
def test_slug_value_object_happy_path() -> None:
    raw_value = SlugMother.create()

    identifier = SlugValueObject(value=raw_value)

    assert identifier.value == raw_value


@mark.unit_testing
def test_slug_value_object_value_is_string() -> None:
    raw_value = SlugMother.create()

    identifier = SlugValueObject(value=raw_value)

    assert type(identifier.value) is str


@mark.unit_testing
def test_slug_value_object_invalid_underscore_separator() -> None:
    value = f'{StringMother.lowercase()}_{StringMother.lowercase()}'

    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens are allowed.',  # noqa: E501
    ):
        SlugValueObject(value=value)


@mark.unit_testing
def test_slug_value_object_invalid_uppercase_letter() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens are allowed.',  # noqa: E501
    ):
        SlugValueObject(value='Abc-123')


@mark.unit_testing
def test_slug_value_object_invalid_leading_hyphen() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens are allowed.',  # noqa: E501
    ):
        SlugValueObject(value='-abc-123')


@mark.unit_testing
def test_slug_value_object_invalid_double_hyphen() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens are allowed.',  # noqa: E501
    ):
        SlugValueObject(value='abc--123')


@mark.unit_testing
def test_slug_value_object_invalid_trailing_hyphen() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> has invalid format. Only lowercase letters and digits separated by single hyphens are allowed.',  # noqa: E501
    ):
        SlugValueObject(value='abc-123-')


@mark.unit_testing
def test_slug_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        SlugValueObject(value=StringMother.empty())


@mark.unit_testing
def test_slug_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SlugValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        SlugValueObject(value=StringMother.not_trimmed())


@mark.unit_testing
def test_slug_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SlugValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        SlugValueObject(value=StringMother.invalid_type())
