from object_mother_pattern import FloatMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import FloatValueObject


@mark.unit_testing
def test_float_value_object_happy_path() -> None:
    float_value = FloatValueObject(value=FloatMother.create())

    assert type(float_value.value) is float


@mark.unit_testing
def test_float_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'FloatValueObject value <<<.*>>> must be a float. Got <<<.*>>> type.',
    ):
        FloatValueObject(value=FloatMother.invalid_type())
