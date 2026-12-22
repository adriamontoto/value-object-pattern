from object_mother_pattern import BooleanMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import TrueValueObject


@mark.unit_testing
def test_true_value_object_happy_path() -> None:
    boolean_value = TrueValueObject(value=BooleanMother.true())

    assert type(boolean_value.value) is bool
    assert boolean_value.value


@mark.unit_testing
def test_true_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match='TrueValueObject value <<<False>>> must be true.',
    ):
        TrueValueObject(value=BooleanMother.false())


@mark.unit_testing
def test_true_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'TrueValueObject value <<<.*>>> must be a boolean. Got <<<.*>>> type.',
    ):
        TrueValueObject(value=BooleanMother.invalid_type())
