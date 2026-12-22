from object_mother_pattern import StringMother
from object_mother_pattern.mothers.identifiers import (
    StringUuidMother,
    StringUuidV4Mother,
)
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers.uuid import StringUuidV4ValueObject


@mark.unit_testing
def test_string_uuid4_value_object_happy_path() -> None:
    uuid_value = StringUuidV4ValueObject(value=StringUuidV4Mother.create())

    assert type(uuid_value.value) is str
    assert uuid_value.value.islower()


@mark.unit_testing
def test_string_uuid4_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringUuidV4ValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        StringUuidV4ValueObject(value=StringUuidV4Mother.invalid_type())


@mark.unit_testing
def test_string_uuid4_value_object_empty_string() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidV4ValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        StringUuidV4ValueObject(value=StringMother.empty())


@mark.unit_testing
def test_string_uuid4_value_object_invalid_uuid() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidV4ValueObject value <<<.*>>> is not a valid UUID.',
    ):
        StringUuidV4ValueObject(value=StringMother.create())


@mark.unit_testing
def test_string_uuid4_value_object_invalid_version() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'StringUuidV4ValueObject value <<<.*>>> must be a UUID version 4. Got version <<<.*>>>.',
    ):
        StringUuidV4ValueObject(value=StringUuidMother.create(exclude_versions={4}))
