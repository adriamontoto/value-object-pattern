from object_mother_pattern import StringMother
from object_mother_pattern.mothers.identifiers import StringUuidMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers import StringUuidValueObject


@mark.unit_testing
def test_uuid_value_object_happy_path() -> None:
    uuid_value = StringUuidValueObject(value=StringUuidMother.create())

    assert type(uuid_value.value) is str
    assert uuid_value.value.islower()


@mark.unit_testing
def test_uuid_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        StringUuidValueObject(value=StringMother.empty())


@mark.unit_testing
def test_uuid_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidValueObject value <<<.*>>> is not a valid UUID.',
    ):
        StringUuidValueObject(value=StringMother.create())


@mark.unit_testing
def test_uuid_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringUuidValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        StringUuidValueObject(value=StringUuidMother.invalid_type())


@mark.unit_testing
def test_string_uuid_value_object_operators() -> None:
    lower = StringUuidValueObject(value='00000000000040008000000000000001')
    higher = StringUuidValueObject(value='00000000-0000-4000-8000-000000000002')

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
