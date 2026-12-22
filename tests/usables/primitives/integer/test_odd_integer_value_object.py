from object_mother_pattern import IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import OddIntegerValueObject


@mark.unit_testing
def test_odd_integer_value_object_happy_path() -> None:
    integer_value = OddIntegerValueObject(value=IntegerMother.create() * 2 + 1)

    assert type(integer_value.value) is int


@mark.unit_testing
def test_odd_integer_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'OddIntegerValueObject value <<<.*>>> must be an odd number.',
    ):
        OddIntegerValueObject(value=IntegerMother.create() * 2)


@mark.unit_testing
def test_odd_integer_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerValueObject value <<<.*>>> must be an integer. Got <<<.*>>> type.',
    ):
        OddIntegerValueObject(value=IntegerMother.invalid_type())
