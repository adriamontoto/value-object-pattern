from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from datetime import UTC, date, datetime, timedelta, timezone, tzinfo
from typing import Any, NoReturn

from object_mother_pattern import DatetimeMother
from pytest import mark, raises as assert_raises

from value_object_pattern import BaseModel
from value_object_pattern.usables.dates import UtcDatetimeValueObject


class TimezoneWithoutOffset(tzinfo):
    @override
    def utcoffset(self, dt: datetime | None, /) -> None:
        return None

    @override
    def dst(self, dt: datetime | None, /) -> None:
        return None

    @override
    def tzname(self, dt: datetime | None, /) -> None:
        return None


class NaiveDatetimeError(ValueError):
    pass


class CreatedDatetime(UtcDatetimeValueObject):
    @override
    def _raise_value_is_not_timezone_aware(self, value: datetime) -> NoReturn:
        raise NaiveDatetimeError(f'Created datetime {value.isoformat()} needs a timezone.')


@mark.unit_testing
def test_utc_datetime_value_object_keeps_utc_datetime() -> None:
    raw_datetime = DatetimeMother.create()

    datetime_value = UtcDatetimeValueObject(value=raw_datetime)

    assert datetime_value.value == raw_datetime
    assert datetime_value.value.tzinfo is UTC


@mark.unit_testing
def test_utc_datetime_value_object_converts_offset_datetime_to_utc() -> None:
    raw_datetime = datetime(year=2000, month=5, day=20, hour=1, tzinfo=timezone(offset=timedelta(hours=2)))

    datetime_value = UtcDatetimeValueObject(value=raw_datetime)

    assert datetime_value.value.isoformat() == '2000-05-19T23:00:00+00:00'
    assert datetime_value.value.tzinfo is UTC


@mark.unit_testing
def test_utc_datetime_value_object_raises_when_value_is_not_datetime() -> None:
    invalid_value: Any = date(year=2026, month=5, day=20)

    with assert_raises(
        expected_exception=TypeError,
        match=r'^UtcDatetimeValueObject value <<<2026-05-20>>> must be a datetime\. Got <<<date>>> type\.$',
    ):
        UtcDatetimeValueObject(value=invalid_value)


@mark.unit_testing
def test_utc_datetime_value_object_raises_when_value_is_naive() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^UtcDatetimeValueObject value <<<2000-05-20T08:30:00>>> must be timezone-aware\.$',
    ):
        UtcDatetimeValueObject(value=datetime(year=2000, month=5, day=20, hour=8, minute=30))  # noqa: DTZ001


@mark.unit_testing
def test_utc_datetime_value_object_raises_when_timezone_has_no_offset() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^UtcDatetimeValueObject value <<<2000-05-20T00:00:00>>> must be timezone-aware\.$',
    ):
        UtcDatetimeValueObject(value=datetime(year=2000, month=5, day=20, tzinfo=TimezoneWithoutOffset()))


@mark.unit_testing
def test_utc_datetime_value_object_can_raise_custom_error() -> None:
    with assert_raises(
        expected_exception=NaiveDatetimeError,
        match=r'^Created datetime 2000-05-20T00:00:00 needs a timezone\.$',
    ):
        CreatedDatetime(value=datetime(year=2000, month=5, day=20))  # noqa: DTZ001


@mark.unit_testing
def test_utc_datetime_value_object_converts_datetime_in_model() -> None:
    class Policy(BaseModel):
        def __init__(self, created_datetime: UtcDatetimeValueObject) -> None:
            self.created_datetime = created_datetime

    raw_datetime = datetime(year=2000, month=5, day=20, hour=8, tzinfo=timezone(offset=timedelta(hours=2)))
    policy = Policy.from_primitives(primitives={'created_datetime': raw_datetime})

    assert policy.created_datetime.value == datetime(year=2000, month=5, day=20, hour=6, tzinfo=UTC)
