from typing import Any

from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import StringTimeValueObject


@mark.unit_testing
def test_string_time_value_object_happy_path() -> None:
    time_value = StringTimeValueObject(value='14:30:15')

    assert type(time_value.value) is str
    assert time_value.value == '14:30:15'


@mark.unit_testing
def test_string_time_value_object_normalizes_missing_seconds() -> None:
    assert StringTimeValueObject(value='14:30').value == '14:30:00'


@mark.unit_testing
def test_string_time_value_object_normalizes_fractional_seconds() -> None:
    assert StringTimeValueObject(value='14:30:00.5').value == '14:30:00.500000'


@mark.unit_testing
def test_string_time_value_object_normalizes_utc_designator() -> None:
    assert StringTimeValueObject(value='14:30:00Z').value == '14:30:00+00:00'


@mark.unit_testing
def test_string_time_value_object_preserves_utc_offset() -> None:
    assert StringTimeValueObject(value='14:30:00+02:00').value == '14:30:00+02:00'


@mark.unit_testing
def test_string_time_value_object_rejects_out_of_range_hour() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<25:00:00>>> is not a valid time\.',
    ):
        StringTimeValueObject(value='25:00:00')


@mark.unit_testing
def test_string_time_value_object_rejects_hour_twenty_four() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<24:00:00>>> is not a valid time\.',
    ):
        StringTimeValueObject(value='24:00:00')


@mark.unit_testing
def test_string_time_value_object_rejects_hour_twenty_four_with_time_designator() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<T24:00>>> is not a valid time\.',
    ):
        StringTimeValueObject(value='T24:00')


@mark.unit_testing
def test_string_time_value_object_accepts_last_minute_of_day() -> None:
    string_time = StringTimeValueObject(value='23:59:59')

    assert string_time.value == '23:59:59'


@mark.unit_testing
def test_string_time_value_object_rejects_human_readable_time() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<2:30 PM>>> is not a valid time\.',
    ):
        StringTimeValueObject(value='2:30 PM')


@mark.unit_testing
def test_string_time_value_object_rejects_datetime_input() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<2026-08-18T14:30:00>>> is not a valid time\.',
    ):
        StringTimeValueObject(value='2026-08-18T14:30:00')


@mark.unit_testing
def test_string_time_value_object_rejects_surrounding_whitespace() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<  14:30:00  >>> contains leading or trailing whitespaces\. '
        r'Only trimmed values are allowed\.',
    ):
        StringTimeValueObject(value='  14:30:00  ')


@mark.unit_testing
def test_string_time_value_object_rejects_empty_string() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringTimeValueObject value <<<>>> is an empty string\. Only non-empty strings are allowed\.',
    ):
        StringTimeValueObject(value='')


@mark.unit_testing
def test_string_time_value_object_invalid_type() -> None:
    value: Any = IntegerMother.create()

    with assert_raises(
        expected_exception=TypeError,
        match=rf'StringTimeValueObject value <<<{value}>>> must be a string\. Got <<<int>>> type\.',
    ):
        StringTimeValueObject(value=value)
