from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import PrintableStringValueObject


@mark.unit_testing
def test_printable_string_value_object_happy_path() -> None:
    string_value = PrintableStringValueObject(value=StringMother.create())

    assert type(string_value.value) is str
    assert string_value.value.isprintable()


@mark.unit_testing
def test_printable_string_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PrintableStringValueObject value <<<.*>>> contains invalid characters. Only printable characters are allowed.',  # noqa: E501
    ):
        PrintableStringValueObject(value=StringMother.invalid_value())


@mark.unit_testing
def test_printable_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        PrintableStringValueObject(value=StringMother.invalid_type())
