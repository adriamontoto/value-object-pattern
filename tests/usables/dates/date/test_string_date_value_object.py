from datetime import date
from re import escape

from object_mother_pattern import StringDateMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import StringDateValueObject


@mark.unit_testing
def test_string_date_value_object_happy_path() -> None:
    raw_date = StringDateMother.create()

    date_value = StringDateValueObject(value=raw_date)

    assert type(date_value.value) is str
    assert date_value.value == raw_date


@mark.unit_testing
def test_string_date_value_object_rejects_surrounding_whitespace() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDateValueObject value <<<  2000-05-20  >>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.',  # noqa: E501
    ):
        StringDateValueObject(value='  2000-05-20  ')


@mark.unit_testing
def test_string_date_value_object_normalizes_basic_iso_date() -> None:
    assert StringDateValueObject(value='20000520').value == '2000-05-20'


@mark.unit_testing
def test_string_date_value_object_normalizes_iso_week_date() -> None:
    assert StringDateValueObject(value='2000-W20-6').value == '2000-05-20'


@mark.unit_testing
def test_string_date_value_object_rejects_human_readable_date() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDateValueObject value <<<May 20, 2000>>> is not a valid date\.',
    ):
        StringDateValueObject(value='May 20, 2000')


@mark.unit_testing
def test_string_date_value_object_rejects_ambiguous_date() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDateValueObject value <<<05/06/2000>>> is not a valid date\.',
    ):
        StringDateValueObject(value='05/06/2000')


@mark.unit_testing
def test_string_date_value_object_rejects_incomplete_date() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDateValueObject value <<<2000-05>>> is not a valid date\.',
    ):
        StringDateValueObject(value='2000-05')


@mark.unit_testing
def test_string_date_value_object_rejects_datetime_input() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDateValueObject value <<<2000-05-20T08:30:00>>> is not a valid date\.',
    ):
        StringDateValueObject(value='2000-05-20T08:30:00')


@mark.unit_testing
def test_string_date_value_object_rejects_non_leap_century_day() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringDateValueObject value <<<1900-02-29>>> is not a valid date\.',
    ):
        StringDateValueObject(value='1900-02-29')


@mark.unit_testing
def test_string_date_value_object_calculate_age_on_leap_day_anniversary() -> None:
    assert StringDateValueObject(value='2000-02-29').calculate_age(reference_date=date(2001, 2, 28)) == 1


@mark.unit_testing
def test_string_date_value_object_invalid_value() -> None:
    value = StringDateMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'StringDateValueObject value <<<{value}>>> is not a valid date.'),
    ):
        StringDateValueObject(value=value)


@mark.unit_testing
def test_string_date_value_object_is_today() -> None:
    raw_date = StringDateMother.create()

    assert StringDateValueObject(value=raw_date).is_today(reference_date=date.fromisoformat(raw_date))


@mark.unit_testing
def test_string_date_value_object_is_not_today() -> None:
    assert not StringDateValueObject(value='2000-05-20').is_today(reference_date=date(year=2026, month=5, day=20))


@mark.unit_testing
def test_string_date_value_object_is_later_than() -> None:
    assert StringDateValueObject(value='2026-05-20').is_later_than(reference_date=date(year=2000, month=5, day=20))


@mark.unit_testing
def test_string_date_value_object_is_in_range() -> None:
    assert StringDateValueObject(value='2000-05-20').is_in_range(
        start_date=date(year=2000, month=1, day=1),
        end_date=date(year=2026, month=1, day=1),
    )


@mark.unit_testing
def test_string_date_value_object_is_not_in_range() -> None:
    assert not StringDateValueObject(value='2000-05-20').is_in_range(
        start_date=date(year=2026, month=1, day=1),
        end_date=date(year=2026, month=12, day=31),
    )


@mark.unit_testing
def test_string_date_value_object_is_in_range_start_date_after_end_date() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(
            r'StringDateValueObject start_date <<<2026-01-01>>> must be earlier than or equal to '
            r'end_date <<<2000-01-01>>>.'
        ),
    ):
        StringDateValueObject(value='2000-05-20').is_in_range(
            start_date=date(year=2026, month=1, day=1),
            end_date=date(year=2000, month=1, day=1),
        )


@mark.unit_testing
def test_string_date_value_object_calculate_age() -> None:
    assert (
        StringDateValueObject(value='2000-05-20').calculate_age(reference_date=date(year=2026, month=5, day=20)) == 26
    )


@mark.unit_testing
def test_string_date_value_object_calculate_age_start_date_after_reference_date() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(
            r'StringDateValueObject start_date <<<2026-05-20>>> must be earlier than or equal to '
            r'end_date <<<2000-05-20>>>.'
        ),
    ):
        StringDateValueObject(value='2026-05-20').calculate_age(reference_date=date(year=2000, month=5, day=20))
