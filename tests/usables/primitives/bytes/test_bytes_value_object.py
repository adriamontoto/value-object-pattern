from object_mother_pattern import BytesMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import BytesValueObject


@mark.unit_testing
def test_bytes_value_object_happy_path() -> None:
    bytes_value = BytesValueObject(value=BytesMother.create())

    assert type(bytes_value.value) is bytes


@mark.unit_testing
def test_bytes_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'BytesValueObject value <<<.*>>> must be bytes. Got <<<.*>>> type.',
    ):
        BytesValueObject(value=BytesMother.invalid_type())
