from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import PascalCaseStringValueObject


@mark.unit_testing
def test_pascal_case_string_value_object_happy_path() -> None:
    raw_value = StringMother.pascal_case()

    string_value = PascalCaseStringValueObject(value=raw_value)

    assert string_value.value == raw_value


@mark.unit_testing
def test_pascal_case_string_value_object_value_is_string() -> None:
    raw_value = StringMother.pascal_case()

    string_value = PascalCaseStringValueObject(value=raw_value)

    assert type(string_value.value) is str


@mark.unit_testing
def test_pascal_case_string_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PascalCaseStringValueObject value <<<.*>>> has invalid format. Only PascalCase strings starting with an uppercase letter and continuing with alphanumeric words are allowed.',  # noqa: E501
    ):
        PascalCaseStringValueObject(value='helloWorld')


@mark.unit_testing
def test_pascal_case_string_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PascalCaseStringValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        PascalCaseStringValueObject(value=StringMother.empty())


@mark.unit_testing
def test_pascal_case_string_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PascalCaseStringValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        PascalCaseStringValueObject(value=StringMother.not_trimmed())


@mark.unit_testing
def test_pascal_case_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'PascalCaseStringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        PascalCaseStringValueObject(value=StringMother.invalid_type())
