from typing import Any

from object_mother_pattern import BooleanMother, FloatMother, IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import NumberValueObject


@mark.unit_testing
def test_number_value_object_normalizes_integer_to_float() -> None:
    value = IntegerMother.create(value=-2)

    number = NumberValueObject(value=value)

    assert type(number.value) is float
    assert number.value == -2.0


@mark.unit_testing
def test_number_value_object_accepts_float() -> None:
    value = FloatMother.create(value=-2.5)

    assert NumberValueObject(value=value).value == value


@mark.unit_testing
def test_number_value_object_normalizes_negative_zero() -> None:
    value = FloatMother.create(value=-0.0)

    number = NumberValueObject(value=value)

    assert number.value == 0.0
    assert str(number.value) == '0.0'


@mark.unit_testing
def test_number_value_object_rejects_invalid_type() -> None:
    value: Any = FloatMother.invalid_type()

    with assert_raises(
        expected_exception=TypeError,
        match=r'NumberValueObject value <<<.*>>> must be an integer or float. Got <<<.*>>> type.',
    ):
        NumberValueObject(value=value)


@mark.unit_testing
def test_number_value_object_rejects_boolean() -> None:
    value: Any = BooleanMother.true()

    with assert_raises(
        expected_exception=TypeError,
        match=r'NumberValueObject value <<<True>>> must be an integer or float. Got <<<bool>>> type.',
    ):
        NumberValueObject(value=value)


@mark.unit_testing
def test_number_value_object_rejects_non_finite_float() -> None:
    values = (
        FloatMother.create(value=float('nan')),
        FloatMother.create(value=float('inf')),
        FloatMother.create(value=float('-inf')),
    )

    for value in values:
        with assert_raises(
            expected_exception=ValueError,
            match=r'NumberValueObject value <<<.*>>> must be finite and representable as a float.',
        ):
            NumberValueObject(value=value)


@mark.unit_testing
def test_number_value_object_rejects_integer_that_overflows_float() -> None:
    value = IntegerMother.create(value=10**1000)

    with assert_raises(
        expected_exception=ValueError,
        match=r'NumberValueObject value <<<.*>>> must be finite and representable as a float.',
    ):
        NumberValueObject(value=value)


@mark.unit_testing
def test_number_value_object_operators() -> None:
    lower = NumberValueObject(value=2)
    higher = NumberValueObject(value=10.5)

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
