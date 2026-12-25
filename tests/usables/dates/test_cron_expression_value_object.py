from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from copy import deepcopy
from datetime import UTC, datetime, timedelta, timezone
from pickle import dumps, loads
from typing import Any, NoReturn

from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import CronExpressionValueObject


class InvalidScheduleError(ValueError):
    pass


class InvalidReferenceError(TypeError):
    pass


class Schedule(CronExpressionValueObject):
    @override
    def _raise_value_is_not_cron_expression(self, value: str) -> NoReturn:
        raise InvalidScheduleError(f'Invalid schedule {value}.')

    @override
    def _raise_reference_datetime_is_not_datetime(self, reference_datetime: Any) -> NoReturn:
        raise InvalidReferenceError(f'Invalid reference {reference_datetime}.')


class SpanishCron(CronExpressionValueObject):
    _WEEKDAY_NAMES = ('DOM', 'LUN', 'MAR', 'MIE', 'JUE', 'VIE', 'SAB')


@mark.unit_testing
def test_cron_expression_value_object_keeps_standard_format() -> None:
    assert CronExpressionValueObject(value='*/15 9-17/2 1,15 * 1-5').value == '*/15 9-17/2 1,15 * 1-5'


@mark.unit_testing
def test_cron_expression_value_object_stores_one_space_between_fields() -> None:
    assert CronExpressionValueObject(value='0 \t 9   * * *').value == '0 9 * * *'


@mark.unit_testing
def test_cron_expression_value_object_stores_numbers_without_leading_zeros() -> None:
    assert CronExpressionValueObject(value='05 08-09/02 01 * *').value == '5 8-9/2 1 * *'


@mark.unit_testing
def test_cron_expression_value_object_stores_names_as_numbers() -> None:
    assert CronExpressionValueObject(value='0 0 1 jan,JUL-Sep MON-fri').value == '0 0 1 1,7-9 1-5'


@mark.unit_testing
def test_cron_expression_value_object_stores_single_sunday_as_zero() -> None:
    assert CronExpressionValueObject(value='0 0 * * 6,7').value == '0 0 * * 6,0'


@mark.unit_testing
def test_cron_expression_value_object_keeps_sunday_at_the_end_of_a_range() -> None:
    assert CronExpressionValueObject(value='0 0 * * 5-7').value == '0 0 * * 5-7'


@mark.unit_testing
def test_cron_expression_value_object_keeps_seven_in_other_fields() -> None:
    assert CronExpressionValueObject(value='7 7 7 7 *').value == '7 7 7 7 *'


@mark.unit_testing
def test_cron_expression_value_object_removes_step_of_one() -> None:
    assert CronExpressionValueObject(value='*/1 9-17/01 * * *').value == '* 9-17 * * *'


@mark.unit_testing
def test_cron_expression_value_object_keeps_list_order() -> None:
    assert CronExpressionValueObject(value='0 0 1,*/2 * FRI').value == '0 0 1,*/2 * 5'


@mark.unit_testing
def test_cron_expression_value_object_equal_when_standard_format_is_equal() -> None:
    cron = CronExpressionValueObject(value='00  9 * * MON-FRI')
    other_cron = CronExpressionValueObject(value='0 9 * * 1-5')

    assert cron == other_cron
    assert hash(cron) == hash(other_cron)


@mark.unit_testing
def test_cron_expression_value_object_expands_wildcards() -> None:
    cron = CronExpressionValueObject(value='* * * * *')

    assert cron.minutes == tuple(range(60))
    assert cron.hours == tuple(range(24))
    assert cron.days_of_month == tuple(range(1, 32))
    assert cron.months == tuple(range(1, 13))
    assert cron.days_of_week == tuple(range(7))


@mark.unit_testing
def test_cron_expression_value_object_accepts_tabs() -> None:
    assert CronExpressionValueObject(value='5\t4 * * *').hours == (4,)


@mark.unit_testing
def test_cron_expression_value_object_expands_step() -> None:
    assert CronExpressionValueObject(value='*/15 * * * *').minutes == (0, 15, 30, 45)


@mark.unit_testing
def test_cron_expression_value_object_expands_range_with_step() -> None:
    assert CronExpressionValueObject(value='10-20/5 * * * *').minutes == (10, 15, 20)


@mark.unit_testing
def test_cron_expression_value_object_sorts_list_without_duplicates() -> None:
    assert CronExpressionValueObject(value='30,5,1-5/2,5 * * * *').minutes == (1, 3, 5, 30)


@mark.unit_testing
def test_cron_expression_value_object_accepts_leading_zero() -> None:
    assert CronExpressionValueObject(value='05 * * * *').minutes == (5,)


@mark.unit_testing
def test_cron_expression_value_object_day_step_starts_at_one() -> None:
    assert CronExpressionValueObject(value='0 0 */10 * *').days_of_month == (1, 11, 21, 31)


@mark.unit_testing
def test_cron_expression_value_object_accepts_month_names() -> None:
    assert CronExpressionValueObject(value='0 0 1 jan,JUL-Sep *').months == (1, 7, 8, 9)


@mark.unit_testing
def test_cron_expression_value_object_accepts_weekday_names() -> None:
    assert CronExpressionValueObject(value='0 0 * * MON-FRI').days_of_week == (1, 2, 3, 4, 5)


@mark.unit_testing
def test_cron_expression_value_object_normalizes_sunday() -> None:
    assert CronExpressionValueObject(value='0 0 * * 7').days_of_week == (0,)


@mark.unit_testing
def test_cron_expression_value_object_accepts_range_that_ends_on_sunday() -> None:
    assert CronExpressionValueObject(value='0 0 * * 5-7').days_of_week == (0, 5, 6)


@mark.unit_testing
def test_cron_expression_value_object_rejects_missing_field() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='* * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_seconds_field() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 * * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_macro() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='@daily')


@mark.unit_testing
def test_cron_expression_value_object_rejects_minute_out_of_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='60 * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_hour_out_of_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 24 * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_day_zero() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0 0 * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_month_out_of_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0 1 13 *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_weekday_out_of_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0 * * 8')


@mark.unit_testing
def test_cron_expression_value_object_rejects_reversed_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 17-9 * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_zero_step() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='*/0 * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_step_out_of_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='*/90 * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_step_without_range() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='5/15 * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_empty_list_item() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='1,,2 * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_unknown_name() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0 * * ABC')


@mark.unit_testing
def test_cron_expression_value_object_rejects_name_in_numeric_field() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='MON * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_non_ascii_digit() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='\u0663 * * * *')


@mark.unit_testing
def test_cron_expression_value_object_rejects_non_ascii_name() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0 * * \u017fun')


@mark.unit_testing
def test_cron_expression_value_object_rejects_quartz_symbol() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0 ? * MON')


@mark.unit_testing
def test_cron_expression_value_object_rejects_newline_separator() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^CronExpressionValueObject value <<<(?s:.*)>>> is not a valid cron expression with minute, hour, '
        r'day of month, month, and day of week fields\.$',
    ):
        CronExpressionValueObject(value='0 0\n* * *')


@mark.unit_testing
def test_cron_expression_value_object_raises_when_value_is_not_trimmed() -> None:
    with assert_raises(expected_exception=ValueError, match=r'contains leading or trailing whitespaces'):
        CronExpressionValueObject(value=' * * * * *')


@mark.unit_testing
def test_cron_expression_value_object_raises_when_value_is_empty() -> None:
    with assert_raises(expected_exception=ValueError, match=r'is an empty string'):
        CronExpressionValueObject(value='')


@mark.unit_testing
def test_cron_expression_value_object_raises_when_value_is_not_string() -> None:
    invalid_value: Any = 5

    with assert_raises(
        expected_exception=TypeError,
        match=r'^CronExpressionValueObject value <<<5>>> must be a string\. Got <<<int>>> type\.$',
    ):
        CronExpressionValueObject(value=invalid_value)


@mark.unit_testing
def test_cron_expression_value_object_custom_error_hook() -> None:
    with assert_raises(expected_exception=InvalidScheduleError, match=r'^Invalid schedule @daily\.$'):
        Schedule(value='@daily')


@mark.unit_testing
def test_cron_expression_value_object_matches_datetime() -> None:
    cron = CronExpressionValueObject(value='30 8 19 5 *')

    assert cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=8, minute=30, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_does_not_match_other_minute() -> None:
    cron = CronExpressionValueObject(value='30 8 * * *')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=8, minute=31, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_does_not_match_other_hour() -> None:
    cron = CronExpressionValueObject(value='30 8 * * *')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=9, minute=30, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_does_not_match_other_month() -> None:
    cron = CronExpressionValueObject(value='30 8 * 6 *')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=8, minute=30, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_matches_sunday() -> None:
    cron = CronExpressionValueObject(value='0 0 * * 0')

    assert cron.matches(reference_datetime=datetime(year=2000, month=5, day=21, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_does_not_match_other_weekday() -> None:
    cron = CronExpressionValueObject(value='0 0 * * MON')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=21, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_does_not_match_other_day_of_month() -> None:
    cron = CronExpressionValueObject(value='0 0 13 * *')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=21, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_matches_weekday_when_both_days_are_restricted() -> None:
    cron = CronExpressionValueObject(value='0 0 13 * FRI')

    assert cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_matches_day_of_month_when_both_days_are_restricted() -> None:
    cron = CronExpressionValueObject(value='0 0 13 * FRI')

    assert cron.matches(reference_datetime=datetime(year=2000, month=5, day=13, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_does_not_match_when_both_restricted_days_differ() -> None:
    cron = CronExpressionValueObject(value='0 0 13 * FRI')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=14, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_requires_both_days_when_one_starts_with_wildcard() -> None:
    cron = CronExpressionValueObject(value='0 0 */2 * FRI')

    assert not cron.matches(reference_datetime=datetime(year=2000, month=5, day=26, hour=0, minute=0, tzinfo=UTC))


@mark.unit_testing
def test_cron_expression_value_object_matches_ignores_seconds() -> None:
    cron = CronExpressionValueObject(value='30 8 * * *')
    reference_datetime = datetime(year=2000, month=5, day=19, hour=8, minute=30, second=59, tzinfo=UTC)

    assert cron.matches(reference_datetime=reference_datetime)


@mark.unit_testing
def test_cron_expression_value_object_matches_uses_clock_time_of_aware_datetime() -> None:
    cron = CronExpressionValueObject(value='30 8 * * *')
    madrid = timezone(offset=timedelta(hours=2))

    assert cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=8, minute=30, tzinfo=madrid))


@mark.unit_testing
def test_cron_expression_value_object_matches_raises_when_reference_is_not_datetime() -> None:
    cron = CronExpressionValueObject(value='* * * * *')
    invalid_reference: Any = '2000-05-19'

    with assert_raises(
        expected_exception=TypeError,
        match=r'^CronExpressionValueObject reference_datetime <<<2000-05-19>>> must be a datetime\. '
        r'Got <<<str>>> type\.$',
    ):
        cron.matches(reference_datetime=invalid_reference)


@mark.unit_testing
def test_cron_expression_value_object_fields_are_parsed_once() -> None:
    cron = CronExpressionValueObject(value='1,2 * * * *')

    assert cron.minutes is cron.minutes


@mark.unit_testing
def test_cron_expression_value_object_copy_and_pickle_after_use() -> None:
    cron = CronExpressionValueObject(value='5 * * * *')
    assert cron.minutes == (5,)

    assert deepcopy(cron) == cron
    assert loads(dumps(cron)) == cron  # noqa: S301
    assert loads(dumps(cron)).minutes == (5,)  # noqa: S301


@mark.unit_testing
def test_cron_expression_value_object_custom_reference_datetime_error_hook() -> None:
    invalid_reference: Any = '2000-05-19'

    with assert_raises(expected_exception=InvalidReferenceError, match=r'^Invalid reference 2000-05-19\.$'):
        Schedule(value='* * * * *').matches(reference_datetime=invalid_reference)


@mark.unit_testing
def test_cron_expression_value_object_subclass_accepts_own_weekday_names() -> None:
    cron = SpanishCron(value='0 0 * * LUN-VIE')

    assert cron.value == '0 0 * * 1-5'
    assert cron.days_of_week == (1, 2, 3, 4, 5)
