from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import MultilinePrintableStringValueObject


@mark.unit_testing
def test_multiline_printable_string_value_object_happy_path() -> None:
    string_value = MultilinePrintableStringValueObject(value=StringMother.create())

    assert type(string_value.value) is str
    assert string_value.value.isprintable()


@mark.unit_testing
def test_multiline_printable_string_value_object_keeps_line_breaks() -> None:
    string_value = MultilinePrintableStringValueObject(value='first line\n\nsecond line')

    assert string_value.value == 'first line\n\nsecond line'


@mark.unit_testing
def test_multiline_printable_string_value_object_keeps_windows_line_breaks() -> None:
    string_value = MultilinePrintableStringValueObject(value='first line\r\nsecond line')

    assert string_value.value == 'first line\r\nsecond line'


@mark.unit_testing
def test_multiline_printable_string_value_object_rejects_carriage_return_alone() -> None:
    with assert_raises(ValueError):
        MultilinePrintableStringValueObject(value='first line\rsecond line')


@mark.unit_testing
def test_multiline_printable_string_value_object_rejects_null_character_after_line_break() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MultilinePrintableStringValueObject value <<<(.|\n)*>>> contains invalid characters. Only printable characters and line breaks are allowed.',  # noqa: E501
    ):
        MultilinePrintableStringValueObject(value='first line\n\x00')


@mark.unit_testing
def test_multiline_printable_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        MultilinePrintableStringValueObject(value=StringMother.invalid_type())
