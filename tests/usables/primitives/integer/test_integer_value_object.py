from object_mother_pattern import BooleanMother, IntegerMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import IntegerValueObject


@mark.unit_testing
def test_integer_value_object_happy_path() -> None:
    integer_value = IntegerValueObject(value=IntegerMother.create())

    assert type(integer_value.value) is int


@mark.unit_testing
def test_integer_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerValueObject value <<<.*>>> must be an integer. Got <<<.*>>> type.',
    ):
        IntegerValueObject(value=IntegerMother.invalid_type())


@mark.unit_testing
def test_integer_value_object_rejects_bool_values() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerValueObject value <<<.*>>> must be an integer. Got <<<bool>>> type.',
    ):
        IntegerValueObject(value=BooleanMother.create())


@mark.unit_testing
def test_integer_value_object_operators() -> None:
    lower = IntegerValueObject(value=2)
    higher = IntegerValueObject(value=10)

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
