from datetime import timedelta
from typing import Any

from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import DurationValueObject


@mark.unit_testing
def test_duration_value_object_accepts_positive_duration() -> None:
    value = timedelta(days=2, seconds=30, microseconds=5)

    assert DurationValueObject(value=value).value == value


@mark.unit_testing
def test_duration_value_object_accepts_zero() -> None:
    value = timedelta()

    assert DurationValueObject(value=value).value == value


@mark.unit_testing
def test_duration_value_object_accepts_negative_duration() -> None:
    value = timedelta(microseconds=-1)

    assert DurationValueObject(value=value).value == value


@mark.unit_testing
def test_duration_value_object_rejects_invalid_type() -> None:
    value: Any = IntegerMother.create(value=30)

    with assert_raises(
        expected_exception=TypeError,
        match=r'DurationValueObject value <<<30>>> must be a timedelta. Got <<<int>>> type.',
    ):
        DurationValueObject(value=value)


@mark.unit_testing
def test_duration_value_object_from_seconds() -> None:
    seconds = IntegerMother.positive()
    duration = DurationValueObject.from_seconds(seconds=seconds)

    assert duration.value == timedelta(seconds=seconds)


@mark.unit_testing
def test_duration_value_object_from_minutes() -> None:
    minutes = IntegerMother.positive()
    duration = DurationValueObject.from_minutes(minutes=minutes)

    assert duration.value == timedelta(minutes=minutes)


@mark.unit_testing
def test_duration_value_object_from_hours() -> None:
    hours = IntegerMother.positive()
    duration = DurationValueObject.from_hours(hours=hours)

    assert duration.value == timedelta(hours=hours)


@mark.unit_testing
def test_duration_value_object_from_days() -> None:
    days = IntegerMother.positive()
    duration = DurationValueObject.from_days(days=days)

    assert duration.value == timedelta(days=days)


@mark.unit_testing
def test_duration_value_object_converts_to_complete_units() -> None:
    duration = DurationValueObject(value=timedelta(days=1, hours=2, minutes=30, seconds=15))

    assert duration.to_seconds() == 95_415.0
    assert duration.to_minutes() == 1_590.25
    assert duration.to_hours() == 26.504166666666666
    assert duration.to_days() == 1.1043402777777778


@mark.unit_testing
def test_duration_value_object_conversions_preserve_negative_sign() -> None:
    duration = DurationValueObject(value=timedelta(minutes=-90))

    assert duration.to_seconds() == -5_400.0
    assert duration.to_minutes() == -90.0
    assert duration.to_hours() == -1.5
    assert duration.to_days() == -0.0625


@mark.unit_testing
def test_duration_value_object_factory_preserves_metadata() -> None:
    duration = DurationValueObject.from_seconds(seconds=30, title='Timeout', parameter='ttl')

    assert duration.title == 'Timeout'
    assert duration.parameter == 'ttl'


@mark.unit_testing
def test_duration_value_object_factory_rejects_non_integer_units() -> None:
    value: Any = 30.5

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerValueObject seconds <<<30\.5>>> must be an integer. Got <<<float>>> type.',
    ):
        DurationValueObject.from_seconds(seconds=value)


@mark.unit_testing
def test_duration_value_object_factory_accepts_negative_units() -> None:
    duration = DurationValueObject.from_seconds(seconds=-1)

    assert duration.value == timedelta(seconds=-1)


@mark.unit_testing
def test_duration_value_object_operators() -> None:
    lower = DurationValueObject(value=timedelta(seconds=-1))
    higher = DurationValueObject(value=timedelta(seconds=1))

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
