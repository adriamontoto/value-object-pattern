from datetime import UTC, datetime
from re import escape

from object_mother_pattern import StringDatetimeMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import StringDatetimeValueObject


@mark.unit_testing
def test_string_datetime_value_object_happy_path() -> None:
    raw_datetime = StringDatetimeMother.create()

    datetime_value = StringDatetimeValueObject(value=raw_datetime)

    assert type(datetime_value.value) is str
    assert datetime_value.value == raw_datetime


@mark.unit_testing
def test_string_datetime_value_object_normalizes_z_and_fractional_seconds() -> None:
    assert StringDatetimeValueObject(value='2000-05-20T08:30:00.123456Z').value == '2000-05-20T08:30:00.123456+00:00'


@mark.unit_testing
def test_string_datetime_value_object_normalizes_positive_offset_across_day_boundary() -> None:
    assert StringDatetimeValueObject(value='2000-05-20T00:30:00+14:00').value == '2000-05-19T10:30:00+00:00'


@mark.unit_testing
def test_string_datetime_value_object_normalizes_negative_offset_across_day_boundary() -> None:
    assert StringDatetimeValueObject(value='2000-05-20T23:30:00-05:45').value == '2000-05-21T05:15:00+00:00'


@mark.unit_testing
def test_string_datetime_value_object_rejects_surrounding_whitespace() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<  2000-05-20T08:30:00\+00:00  >>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.',  # noqa: E501
    ):
        StringDatetimeValueObject(value='  2000-05-20T08:30:00+00:00  ')


@mark.unit_testing
def test_string_datetime_value_object_rejects_human_readable_datetime() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<May 20, 2000 08:30:00>>> is not a valid datetime\.',
    ):
        StringDatetimeValueObject(value='May 20, 2000 08:30:00')


@mark.unit_testing
def test_string_datetime_value_object_rejects_non_leap_century_day() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<1900-02-29T08:30:00Z>>> is not a valid datetime\.',
    ):
        StringDatetimeValueObject(value='1900-02-29T08:30:00Z')


@mark.unit_testing
def test_string_datetime_value_object_rejects_end_of_day_hour() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<2024-01-01T24:00:00Z>>> is not a valid datetime\.',
    ):
        StringDatetimeValueObject(value='2024-01-01T24:00:00Z')


@mark.unit_testing
def test_string_datetime_value_object_rejects_fractional_hour() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<2024-01-01T12\.5Z>>> is not a valid datetime\.',
    ):
        StringDatetimeValueObject(value='2024-01-01T12.5Z')


@mark.unit_testing
def test_string_datetime_value_object_rejects_fractional_minute() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<2024-01-01T12:30\.5Z>>> is not a valid datetime\.',
    ):
        StringDatetimeValueObject(value='2024-01-01T12:30.5Z')


@mark.unit_testing
def test_string_datetime_value_object_rejects_arbitrary_separator() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDatetimeValueObject value <<<2024-01-01X12:30:00Z>>> is not a valid datetime\.',
    ):
        StringDatetimeValueObject(value='2024-01-01X12:30:00Z')


@mark.unit_testing
def test_string_datetime_value_object_normalizes_compact_iso_datetime() -> None:
    assert StringDatetimeValueObject(value='20000520T083000Z').value == '2000-05-20T08:30:00+00:00'


@mark.unit_testing
def test_string_datetime_value_object_normalizes_iso_week_datetime() -> None:
    assert StringDatetimeValueObject(value='2000-W20-6T08:30:00+02:30:15.5').value == '2000-05-20T05:59:44.500000+00:00'


@mark.unit_testing
def test_string_datetime_value_object_normalizes_lowercase_separator_and_compact_offset() -> None:
    assert StringDatetimeValueObject(value='2000-05-20t08:30:00+0230').value == '2000-05-20T06:00:00+00:00'


@mark.unit_testing
def test_string_datetime_value_object_calculate_age_on_leap_day_anniversary() -> None:
    assert (
        StringDatetimeValueObject(value='2000-02-29T08:30:00Z').calculate_age(
            reference_datetime=datetime(2001, 2, 28, 8, 30, tzinfo=UTC),
        )
        == 1
    )


@mark.unit_testing
def test_string_datetime_value_object_invalid_value() -> None:
    value = StringDatetimeMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'StringDatetimeValueObject value <<<{value}>>> is not a valid datetime.'),
    ):
        StringDatetimeValueObject(value=value)


@mark.unit_testing
def test_string_datetime_value_object_is_now() -> None:
    raw_datetime = StringDatetimeMother.create()

    assert StringDatetimeValueObject(value=raw_datetime).is_now(
        reference_datetime=datetime.fromisoformat(raw_datetime),
    )


@mark.unit_testing
def test_string_datetime_value_object_is_today() -> None:
    assert StringDatetimeValueObject(value='2000-05-20T08:30:00+00:00').is_today(
        reference_datetime=datetime(year=2000, month=5, day=20, hour=23, tzinfo=UTC),
    )


@mark.unit_testing
def test_string_datetime_value_object_is_later_than() -> None:
    assert StringDatetimeValueObject(value='2026-05-20T09:00:00+00:00').is_later_than(
        reference_datetime=datetime(year=2000, month=5, day=20, hour=8, tzinfo=UTC),
    )


@mark.unit_testing
def test_string_datetime_value_object_is_in_range() -> None:
    assert StringDatetimeValueObject(value='2000-05-20T08:30:00+00:00').is_in_range(
        start_datetime=datetime(year=2000, month=1, day=1, tzinfo=UTC),
        end_datetime=datetime(year=2026, month=5, day=20, hour=9, tzinfo=UTC),
    )


@mark.unit_testing
def test_string_datetime_value_object_is_not_in_range() -> None:
    assert not StringDatetimeValueObject(value='2000-05-20T08:30:00+00:00').is_in_range(
        start_datetime=datetime(year=2026, month=1, day=1, tzinfo=UTC),
        end_datetime=datetime(year=2026, month=5, day=20, hour=9, tzinfo=UTC),
    )


@mark.unit_testing
def test_string_datetime_value_object_is_in_range_start_datetime_after_end_datetime() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(
            r'StringDatetimeValueObject start_datetime <<<2026-05-20T09:00:00\+00:00>>> must be earlier than '
            r'or equal to end_datetime <<<2000-05-20T00:00:00\+00:00>>>.'
        ),
    ):
        StringDatetimeValueObject(value='2000-05-20T08:30:00+00:00').is_in_range(
            start_datetime=datetime(year=2026, month=5, day=20, hour=9, tzinfo=UTC),
            end_datetime=datetime(year=2000, month=5, day=20, tzinfo=UTC),
        )


@mark.unit_testing
def test_string_datetime_value_object_calculate_age() -> None:
    assert (
        StringDatetimeValueObject(value='2000-05-20T08:30:00+00:00').calculate_age(
            reference_datetime=datetime(year=2026, month=5, day=20, hour=9, tzinfo=UTC),
        )
        == 26
    )


@mark.unit_testing
def test_string_datetime_value_object_calculate_age_start_datetime_after_reference_datetime() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(
            r'StringDatetimeValueObject start_datetime <<<2026-05-20T09:00:00\+00:00>>> must be earlier than '
            r'or equal to end_datetime <<<2000-05-20T08:30:00\+00:00>>>.'
        ),
    ):
        StringDatetimeValueObject(value='2026-05-20T09:00:00+00:00').calculate_age(
            reference_datetime=datetime(year=2000, month=5, day=20, hour=8, minute=30, tzinfo=UTC),
        )
