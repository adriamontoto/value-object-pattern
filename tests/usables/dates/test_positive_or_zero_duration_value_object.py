from datetime import timedelta
from typing import Any

from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import PositiveOrZeroDurationValueObject


@mark.unit_testing
def test_positive_or_zero_duration_value_object_happy_path() -> None:
    value = timedelta(days=2, seconds=30)

    duration = PositiveOrZeroDurationValueObject(value=value)

    assert type(duration.value) is timedelta
    assert duration.value == value


@mark.unit_testing
def test_positive_or_zero_duration_value_object_zero() -> None:
    value = timedelta()

    assert PositiveOrZeroDurationValueObject(value=value).value == value


@mark.unit_testing
def test_positive_or_zero_duration_value_object_negative_bound_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PositiveOrZeroDurationValueObject value <<<-1 day, 23:59:59\.999999>>> '
        r'must be a positive or zero duration\.',
    ):
        PositiveOrZeroDurationValueObject(value=timedelta(microseconds=-1))


@mark.unit_testing
def test_positive_or_zero_duration_value_object_opposite_sign_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PositiveOrZeroDurationValueObject value <<<-2 days, 0:00:00>>> must be a positive or zero duration\.',
    ):
        PositiveOrZeroDurationValueObject(value=timedelta(days=-2))


@mark.unit_testing
def test_positive_or_zero_duration_value_object_invalid_type() -> None:
    value: Any = IntegerMother.create()

    with assert_raises(
        expected_exception=TypeError,
        match=rf'PositiveOrZeroDurationValueObject value <<<{value}>>> must be a timedelta\. Got <<<int>>> type\.',
    ):
        PositiveOrZeroDurationValueObject(value=value)


@mark.unit_testing
def test_positive_or_zero_duration_value_object_inherits_factories() -> None:
    duration = PositiveOrZeroDurationValueObject.from_minutes(minutes=0)

    assert type(duration) is PositiveOrZeroDurationValueObject
    assert duration.value == timedelta(minutes=0)


@mark.unit_testing
def test_positive_or_zero_duration_value_object_factory_applies_sign_validation() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'PositiveOrZeroDurationValueObject value <<<-1 day, 23:59:59>>> must be a positive or zero duration\.',
    ):
        PositiveOrZeroDurationValueObject.from_seconds(seconds=-1)


@mark.unit_testing
def test_positive_or_zero_duration_value_object_uses_custom_error_metadata() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Timeout ttl <<<-2 days, 0:00:00>>> must be a positive or zero duration\.',
    ):
        PositiveOrZeroDurationValueObject(value=timedelta(days=-2), title='Timeout', parameter='ttl')
