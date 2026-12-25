from datetime import UTC, datetime, time
from re import escape
from typing import Any

from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import TimeValueObject


@mark.unit_testing
def test_time_value_object_happy_path() -> None:
    value = time(hour=14, minute=30)

    time_value = TimeValueObject(value=value)

    assert type(time_value.value) is time
    assert time_value.value == value


@mark.unit_testing
def test_time_value_object_accepts_timezone_aware_time() -> None:
    value = time(hour=14, minute=30, second=15, microsecond=500000, tzinfo=UTC)

    time_value = TimeValueObject(value=value)

    assert time_value.value == value
    assert time_value.value.tzinfo is UTC


@mark.unit_testing
def test_time_value_object_accepts_midnight() -> None:
    value = time()

    assert TimeValueObject(value=value).value == time(hour=0, minute=0)


@mark.unit_testing
def test_time_value_object_rejects_datetime() -> None:
    value: Any = datetime(year=2026, month=8, day=18, hour=14, minute=30, tzinfo=UTC)

    with assert_raises(
        expected_exception=TypeError,
        match=r'TimeValueObject value <<<2026-08-18 14:30:00\+00:00>>> must be a time\. Got <<<datetime>>> type\.',
    ):
        TimeValueObject(value=value)


@mark.unit_testing
def test_time_value_object_rejects_string() -> None:
    value: Any = StringMother.create()

    with assert_raises(
        expected_exception=TypeError,
        match=escape(f'TimeValueObject value <<<{value}>>> must be a time. Got <<<str>>> type.'),
    ):
        TimeValueObject(value=value)


@mark.unit_testing
def test_time_value_object_uses_custom_error_metadata() -> None:
    value: Any = 1430

    with assert_raises(
        expected_exception=TypeError,
        match=r'Meeting start <<<1430>>> must be a time\. Got <<<int>>> type\.',
    ):
        TimeValueObject(value=value, title='Meeting', parameter='start')
