from object_mother_pattern import StringMother
from object_mother_pattern.mothers.identifiers import (
    StringUuidMother,
    StringUuidV3Mother,
)
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers.uuid import StringUuidV3ValueObject


@mark.unit_testing
def test_string_uuid3_value_object_happy_path() -> None:
    uuid_value = StringUuidV3ValueObject(value=StringUuidV3Mother.create())

    assert type(uuid_value.value) is str
    assert uuid_value.value.islower()


@mark.unit_testing
def test_string_uuid3_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringUuidV3ValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        StringUuidV3ValueObject(value=StringUuidV3Mother.invalid_type())


@mark.unit_testing
def test_string_uuid3_value_object_empty_string() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidV3ValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        StringUuidV3ValueObject(value=StringMother.empty())


@mark.unit_testing
def test_string_uuid3_value_object_invalid_uuid() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidV3ValueObject value <<<.*>>> is not a valid UUID.',
    ):
        StringUuidV3ValueObject(value=StringMother.create())


@mark.unit_testing
def test_string_uuid3_value_object_invalid_version() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidV3ValueObject value <<<.*>>> must be a UUID version 3. Got version <<<.*>>>.',
    ):
        StringUuidV3ValueObject(value=StringUuidMother.create(exclude_versions={3}))
