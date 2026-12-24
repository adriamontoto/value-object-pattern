from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from datetime import date, timedelta
from typing import Any, NoReturn

from pytest import mark, raises as assert_raises

from value_object_pattern import RangeValueObject
from value_object_pattern.usables import FloatValueObject, IntegerValueObject
from value_object_pattern.usables.dates import DateValueObject, DurationValueObject


class Percentage(IntegerValueObject, RangeValueObject):
    MIN_VALUE = 0
    MAX_VALUE = 100


class PercentageMarkerFirst(RangeValueObject, IntegerValueObject):
    MIN_VALUE = 0
    MAX_VALUE = 100


class PercentageError(ValueError):
    pass


class PercentageWithCustomErrors(IntegerValueObject, RangeValueObject):
    MIN_VALUE = 0
    MAX_VALUE = 100

    @override
    def _raise_value_is_too_low(self, value: Any) -> NoReturn:
        raise PercentageError(f'Use {self.MIN_VALUE} or more.')

    @override
    def _raise_value_is_too_high(self, value: Any) -> NoReturn:
        raise PercentageError(f'Use {self.MAX_VALUE} or less.')


@mark.unit_testing
def test_range_value_object_accepts_minimum_value() -> None:
    assert Percentage(value=0).value == 0


@mark.unit_testing
def test_range_value_object_accepts_maximum_value() -> None:
    assert Percentage(value=100).value == 100


@mark.unit_testing
def test_range_value_object_exposes_limits() -> None:
    assert Percentage.MIN_VALUE == 0
    assert Percentage.MAX_VALUE == 100


@mark.unit_testing
def test_range_value_object_has_no_limits_by_default() -> None:
    class Number(IntegerValueObject, RangeValueObject):
        pass

    assert Number.MIN_VALUE is None
    assert Number.MAX_VALUE is None
    assert Number(value=-1000).value == -1000


@mark.unit_testing
def test_range_value_object_raises_when_value_is_too_low() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Percentage value <<<-1>>> must be greater than or equal to <<<0>>>\.$',
    ):
        Percentage(value=-1)


@mark.unit_testing
def test_range_value_object_raises_when_value_is_too_high() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Percentage value <<<101>>> must be lower than or equal to <<<100>>>\.$',
    ):
        Percentage(value=101)


@mark.unit_testing
def test_range_value_object_raises_when_marker_is_first_base() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^PercentageMarkerFirst value <<<101>>> must be lower than or equal to <<<100>>>\.$',
    ):
        PercentageMarkerFirst(value=101)


@mark.unit_testing
def test_range_value_object_checks_type_first_when_marker_is_first_base() -> None:
    value: Any = 'abc'

    with assert_raises(
        expected_exception=TypeError,
        match=r'^PercentageMarkerFirst value <<<abc>>> must be an integer\. Got <<<str>>> type\.$',
    ):
        PercentageMarkerFirst(value=value)


@mark.unit_testing
def test_range_value_object_can_raise_custom_error_when_value_is_too_low() -> None:
    with assert_raises(
        expected_exception=PercentageError,
        match=r'^Use 0 or more\.$',
    ):
        PercentageWithCustomErrors(value=-1)


@mark.unit_testing
def test_range_value_object_can_raise_custom_error_when_value_is_too_high() -> None:
    with assert_raises(
        expected_exception=PercentageError,
        match=r'^Use 100 or less\.$',
    ):
        PercentageWithCustomErrors(value=101)


@mark.unit_testing
def test_range_value_object_works_with_date() -> None:
    class Birthdate(DateValueObject, RangeValueObject):
        MIN_VALUE = date(year=1900, month=1, day=1)

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Birthdate value <<<1899-12-31>>> must be greater than or equal to <<<1900-01-01>>>\.$',
    ):
        Birthdate(value=date(year=1899, month=12, day=31))


@mark.unit_testing
def test_range_value_object_works_with_duration() -> None:
    class Timeout(DurationValueObject, RangeValueObject):
        MAX_VALUE = timedelta(minutes=1)

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Timeout value <<<0:01:01>>> must be lower than or equal to <<<0:01:00>>>\.$',
    ):
        Timeout(value=timedelta(seconds=61))


@mark.unit_testing
def test_range_value_object_rejects_nan_with_minimum() -> None:
    class Ratio(FloatValueObject, RangeValueObject):
        MIN_VALUE = 0.0

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Ratio value <<<nan>>> must be greater than or equal to <<<0\.0>>>\.$',
    ):
        Ratio(value=float('nan'))


@mark.unit_testing
def test_range_value_object_rejects_nan_with_maximum() -> None:
    class Ratio(FloatValueObject, RangeValueObject):
        MAX_VALUE = 1.0

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Ratio value <<<nan>>> must be lower than or equal to <<<1\.0>>>\.$',
    ):
        Ratio(value=float('nan'))


@mark.unit_testing
def test_range_value_object_raises_when_minimum_is_greater_than_maximum() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Number MIN_VALUE <<<5>>> must be lower than or equal to MAX_VALUE <<<3>>>\.$',
    ):

        class Number(IntegerValueObject, RangeValueObject):
            MIN_VALUE = 5
            MAX_VALUE = 3
