from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables import Base64StringValueObject
from value_object_pattern.usables.primitives import (
    Base64StringValueObject as PrimitiveBase64StringValueObject,
)
from value_object_pattern.usables.primitives.string import (
    Base64StringValueObject as StringBase64StringValueObject,
    StringValueObject,
    TrimmedStringValueObject,
)


@mark.unit_testing
def test_base64_string_value_object_happy_path() -> None:
    value = StringMother.base64()
    string_value = Base64StringValueObject(value=value)

    assert type(string_value.value) is str
    assert string_value.value == value


@mark.unit_testing
def test_base64_string_value_object_canonical_values() -> None:
    for value in ('Zg==', 'Zm8=', 'Zm9v'):
        assert Base64StringValueObject(value=value).value == value


@mark.unit_testing
def test_base64_string_value_object_empty_value() -> None:
    assert Base64StringValueObject(value='').value == ''


@mark.unit_testing
def test_base64_string_value_object_invalid_value() -> None:
    for value in ('Zm9v!', 'Zg=', '-_8=', 'Zm 9v', 'é==='):
        with assert_raises(
            expected_exception=ValueError,
            match=r'Base64StringValueObject value <<<.*>>> must be canonical standard Base64.',
        ):
            Base64StringValueObject(value=value)


@mark.unit_testing
def test_base64_string_value_object_non_canonical_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Base64StringValueObject value <<<ZE==>>> must be canonical standard Base64.',
    ):
        Base64StringValueObject(value='ZE==')


@mark.unit_testing
def test_base64_string_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'.* value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',
    ):
        Base64StringValueObject(value=' Zm9v ')


@mark.unit_testing
def test_base64_string_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        Base64StringValueObject(value=StringMother.invalid_type())


@mark.unit_testing
def test_base64_string_value_object_public_exports_and_bases() -> None:
    assert PrimitiveBase64StringValueObject is Base64StringValueObject
    assert StringBase64StringValueObject is Base64StringValueObject
    assert issubclass(Base64StringValueObject, TrimmedStringValueObject)
    assert issubclass(Base64StringValueObject, StringValueObject)
