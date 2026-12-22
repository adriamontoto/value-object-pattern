from datetime import UTC, date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from pytest import mark

from value_object_pattern.usables.dates import DateValueObject, DatetimeValueObject


@mark.unit_testing
def test_calculate_age_before_first_anniversary() -> None:
    assert DateValueObject(value=date(2000, 5, 20)).calculate_age(reference_date=date(2000, 12, 31)) == 0


@mark.unit_testing
def test_calculate_age_before_birthday() -> None:
    assert DateValueObject(value=date(2000, 5, 20)).calculate_age(reference_date=date(2026, 5, 19)) == 25


@mark.unit_testing
def test_calculate_age_clamps_leap_day_in_non_leap_year() -> None:
    assert DateValueObject(value=date(2000, 2, 29)).calculate_age(reference_date=date(2001, 2, 28)) == 1


@mark.unit_testing
def test_calculate_age_keeps_leap_day_in_leap_year() -> None:
    assert DateValueObject(value=date(2000, 2, 29)).calculate_age(reference_date=date(2004, 2, 28)) == 3


@mark.unit_testing
def test_calculate_age_handles_non_leap_century() -> None:
    assert DateValueObject(value=date(1896, 2, 29)).calculate_age(reference_date=date(1900, 2, 28)) == 4


@mark.unit_testing
def test_calculate_age_keeps_microsecond_boundary() -> None:
    assert (
        DatetimeValueObject(value=datetime(2000, 5, 20, 8, 30, microsecond=1, tzinfo=UTC)).calculate_age(
            reference_datetime=datetime(2026, 5, 20, 8, 30, tzinfo=UTC),
        )
        == 25
    )


@mark.unit_testing
def test_calculate_age_preserves_reference_calendar_month_with_different_offsets() -> None:
    assert (
        DatetimeValueObject(value=datetime(2000, 3, 1, tzinfo=timezone(timedelta(hours=14)))).calculate_age(
            reference_datetime=datetime(2001, 2, 28, 12, tzinfo=timezone(timedelta(hours=-12))),
        )
        == 0
    )


@mark.unit_testing
def test_calculate_age_handles_ordered_datetimes_with_reversed_local_months() -> None:
    assert (
        DatetimeValueObject(value=datetime(2000, 3, 1, tzinfo=timezone(timedelta(hours=14)))).calculate_age(
            reference_datetime=datetime(2000, 2, 29, 23, tzinfo=timezone(timedelta(hours=-12))),
        )
        == 0
    )


@mark.unit_testing
def test_calculate_age_preserves_daylight_saving_fold_behavior() -> None:
    assert (
        DatetimeValueObject(
            value=datetime(2019, 10, 27, 2, 30, tzinfo=ZoneInfo('Europe/Berlin'), fold=1)
        ).calculate_age(
            reference_datetime=datetime(2024, 10, 27, 1, tzinfo=UTC),
        )
        == 5
    )
