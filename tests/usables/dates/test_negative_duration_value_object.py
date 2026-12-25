from datetime import timedelta
from typing import Any

from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.dates import NegativeDurationValueObject


@mark.unit_testing
def test_negative_duration_value_object_happy_path() -> None:
    value = timedelta(days=-2, seconds=-30)

    duration = NegativeDurationValueObject(value=value)

    assert type(duration.value) is timedelta
    assert duration.value == value


@mark.unit_testing
def test_negative_duration_value_object_upper_bound() -> None:
    value = timedelta(microseconds=-1)

    assert NegativeDurationValueObject(value=value).value == value


@mark.unit_testing
def test_negative_duration_value_object_zero_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NegativeDurationValueObject value <<<0:00:00>>> must be a negative duration\.',
    ):
        NegativeDurationValueObject(value=timedelta())


@mark.unit_testing
def test_negative_duration_value_object_opposite_sign_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NegativeDurationValueObject value <<<0:00:00\.000001>>> must be a negative duration\.',
    ):
        NegativeDurationValueObject(value=timedelta(microseconds=1))


@mark.unit_testing
def test_negative_duration_value_object_invalid_type() -> None:
    value: Any = IntegerMother.create()

    with assert_raises(
        expected_exception=TypeError,
        match=rf'NegativeDurationValueObject value <<<{value}>>> must be a timedelta\. Got <<<int>>> type\.',
    ):
        NegativeDurationValueObject(value=value)


@mark.unit_testing
def test_negative_duration_value_object_inherits_factories() -> None:
    duration = NegativeDurationValueObject.from_minutes(minutes=-5)

    assert type(duration) is NegativeDurationValueObject
    assert duration.value == timedelta(minutes=-5)


@mark.unit_testing
def test_negative_duration_value_object_factory_applies_sign_validation() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'NegativeDurationValueObject value <<<0:00:01>>> must be a negative duration\.',
    ):
        NegativeDurationValueObject.from_seconds(seconds=1)


@mark.unit_testing
def test_negative_duration_value_object_uses_custom_error_metadata() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Timeout ttl <<<0:00:00\.000001>>> must be a negative duration\.',
    ):
        NegativeDurationValueObject(value=timedelta(microseconds=1), title='Timeout', parameter='ttl')
