from uuid import UUID

from object_mother_pattern.mothers.identifiers import UuidMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers import UuidValueObject


@mark.unit_testing
def test_uuid_value_object_happy_path() -> None:
    uuid_value = UuidValueObject(value=UuidMother.create())

    assert isinstance(uuid_value.value, UUID)


@mark.unit_testing
def test_uuid_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'UuidValueObject value <<<.*>>> must be a UUID. Got <<<.*>>> type.',
    ):
        UuidValueObject(value=UuidMother.invalid_type())


@mark.unit_testing
def test_uuid_value_object_operators() -> None:
    lower = UuidValueObject(value=UUID('00000000-0000-4000-8000-000000000001'))
    higher = UuidValueObject(value=UUID('00000000-0000-4000-8000-000000000002'))

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
