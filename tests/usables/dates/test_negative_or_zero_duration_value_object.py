from datetime import timedelta
from typing import Any

from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import NegativeOrZeroDurationValueObject


@mark.unit_testing
def test_negative_or_zero_duration_value_object_happy_path() -> None:
    value = timedelta(days=-2, seconds=-30)

    duration = NegativeOrZeroDurationValueObject(value=value)

    assert type(duration.value) is timedelta
    assert duration.value == value


@mark.unit_testing
def test_negative_or_zero_duration_value_object_zero() -> None:
    value = timedelta()

    assert NegativeOrZeroDurationValueObject(value=value).value == value


@mark.unit_testing
def test_negative_or_zero_duration_value_object_positive_bound_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NegativeOrZeroDurationValueObject value <<<0:00:00\.000001>>> must be a negative or zero duration\.',
    ):
        NegativeOrZeroDurationValueObject(value=timedelta(microseconds=1))


@mark.unit_testing
def test_negative_or_zero_duration_value_object_opposite_sign_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NegativeOrZeroDurationValueObject value <<<2 days, 0:00:00>>> must be a negative or zero duration\.',
    ):
        NegativeOrZeroDurationValueObject(value=timedelta(days=2))


@mark.unit_testing
def test_negative_or_zero_duration_value_object_invalid_type() -> None:
    value: Any = IntegerMother.create()

    with assert_raises(
        expected_exception=TypeError,
        match=rf'NegativeOrZeroDurationValueObject value <<<{value}>>> must be a timedelta\. Got <<<int>>> type\.',
    ):
        NegativeOrZeroDurationValueObject(value=value)


@mark.unit_testing
def test_negative_or_zero_duration_value_object_inherits_factories() -> None:
    duration = NegativeOrZeroDurationValueObject.from_minutes(minutes=0)

    assert type(duration) is NegativeOrZeroDurationValueObject
    assert duration.value == timedelta(minutes=0)


@mark.unit_testing
def test_negative_or_zero_duration_value_object_factory_applies_sign_validation() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NegativeOrZeroDurationValueObject value <<<0:00:01>>> must be a negative or zero duration\.',
    ):
        NegativeOrZeroDurationValueObject.from_seconds(seconds=1)


@mark.unit_testing
def test_negative_or_zero_duration_value_object_uses_custom_error_metadata() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Timeout ttl <<<2 days, 0:00:00>>> must be a negative or zero duration\.',
    ):
        NegativeOrZeroDurationValueObject(value=timedelta(days=2), title='Timeout', parameter='ttl')
