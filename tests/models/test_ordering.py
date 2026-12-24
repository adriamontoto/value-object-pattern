from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any

from pytest import mark, raises as assert_raises

from value_object_pattern.usables import FloatValueObject, IntegerValueObject, StringValueObject


class Age(IntegerValueObject):
    pass


class Price(IntegerValueObject):
    pass


class Priority(IntegerValueObject):
    @override
    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Priority):
            return NotImplemented

        return self.value > other.value


class Distance(IntegerValueObject):
    @override
    def _get_comparison_value(self) -> int:
        return abs(self.value)


@mark.unit_testing
def test_ordering_equal_values() -> None:
    assert Age(value=1) <= Age(value=1)
    assert Age(value=1) >= Age(value=1)
    assert not Age(value=1) < Age(value=1)
    assert not Age(value=1) > Age(value=1)


@mark.unit_testing
def test_ordering_supports_min_and_max() -> None:
    ages = [Age(value=10), Age(value=2), Age(value=30)]

    assert min(ages) == Age(value=2)
    assert max(ages) == Age(value=30)


@mark.unit_testing
def test_ordering_compares_class_with_its_subclass() -> None:
    integer = IntegerValueObject(value=1)
    age = Age(value=2)

    assert integer < age
    assert integer <= age
    assert age > integer
    assert age >= integer
    assert not integer > age
    assert not age < integer


@mark.unit_testing
def test_ordering_less_than_raises_for_unrelated_class() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^'<' not supported between instances of 'Age' and 'Price'$",
    ):
        _ = Age(value=1) < Price(value=2)


@mark.unit_testing
def test_ordering_less_than_or_equal_raises_for_unrelated_class() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^'<=' not supported between instances of 'Age' and 'Price'$",
    ):
        _ = Age(value=1) <= Price(value=2)


@mark.unit_testing
def test_ordering_greater_than_raises_for_unrelated_class() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^'>' not supported between instances of 'Age' and 'Price'$",
    ):
        _ = Age(value=1) > Price(value=2)


@mark.unit_testing
def test_ordering_greater_than_or_equal_raises_for_unrelated_class() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^'>=' not supported between instances of 'Age' and 'Price'$",
    ):
        _ = Age(value=1) >= Price(value=2)


@mark.unit_testing
def test_ordering_raises_for_primitive() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^'<' not supported between instances of 'Age' and 'int'$",
    ):
        _ = Age(value=1) < 2


@mark.unit_testing
def test_ordering_uses_overridden_less_than_in_every_operator() -> None:
    urgent = Priority(value=10)
    normal = Priority(value=1)

    assert urgent < normal
    assert urgent <= normal
    assert normal > urgent
    assert normal >= urgent
    assert sorted([normal, urgent]) == [urgent, normal]


@mark.unit_testing
def test_ordering_uses_overridden_comparison_value() -> None:
    assert Distance(value=1) < Distance(value=-2)
    assert Distance(value=-2) > Distance(value=1)


@mark.unit_testing
def test_ordering_nan_is_not_ordered() -> None:
    nan = FloatValueObject(value=float('nan'))
    number = FloatValueObject(value=1.0)

    assert not nan < number
    assert not nan <= number
    assert not nan > number
    assert not nan >= number


@mark.unit_testing
def test_ordering_is_not_available_for_general_text() -> None:
    first: Any = StringValueObject(value='a')
    second: Any = StringValueObject(value='b')

    with assert_raises(
        expected_exception=TypeError,
        match=r"^'<' not supported between instances of 'StringValueObject' and 'StringValueObject'$",
    ):
        _ = first < second
