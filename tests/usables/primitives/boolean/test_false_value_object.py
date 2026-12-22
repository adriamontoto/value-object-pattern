from object_mother_pattern import BooleanMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import FalseValueObject


@mark.unit_testing
def test_false_value_object_happy_path() -> None:
    boolean_value = FalseValueObject(value=BooleanMother.false())

    assert type(boolean_value.value) is bool
    assert not boolean_value.value


@mark.unit_testing
def test_false_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match='FalseValueObject value <<<True>>> must be false.',
    ):
        FalseValueObject(value=BooleanMother.true())


@mark.unit_testing
def test_false_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'FalseValueObject value <<<.*>>> must be a boolean. Got <<<.*>>> type.',
    ):
        FalseValueObject(value=BooleanMother.invalid_type())
