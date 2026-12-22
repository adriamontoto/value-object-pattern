from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import TrimmedStringValueObject


@mark.unit_testing
def test_trimmed_string_value_object_happy_path() -> None:
    string_value = TrimmedStringValueObject(value=StringMother.create())

    assert type(string_value.value) is str
    assert string_value.value == string_value.value.strip()


@mark.unit_testing
def test_trimmed_string_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'TrimmedStringValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        TrimmedStringValueObject(value=StringMother.not_trimmed())


@mark.unit_testing
def test_trimmed_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        TrimmedStringValueObject(value=StringMother.invalid_type())
