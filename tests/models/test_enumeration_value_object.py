from enum import Enum

from object_mother_pattern.models import EnumerationMother
from object_mother_pattern.mothers import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern import EnumerationValueObject


class Color(Enum):
    RED = 'red'
    GREEN = 'green'
    BLUE = 'blue'


class ColorValueObject(EnumerationValueObject[Color]):
    pass


class ColorMother(EnumerationMother[Color]):
    pass


@mark.unit_testing
def test_enumeration_value_object_accepts_enum_member() -> None:
    color = ColorMother.create()
    value_object = ColorValueObject(value=color)

    assert value_object.value is color


@mark.unit_testing
def test_enumeration_value_object_processes_raw_value_to_enum() -> None:
    color = ColorMother.create().value
    value_object = ColorValueObject(value=color)

    assert value_object.value.value is color


@mark.unit_testing
def test_enumeration_value_object_processes_raw_name_to_enum() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ColorValueObject value <<<.*>>> must be from the enumeration <<<Color>>>. Got <<<.*>>> type\.',
    ):
        ColorValueObject(value=ColorMother.create().name)


@mark.unit_testing
def test_enumeration_value_object_raises_type_error_for_invalid_value() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ColorValueObject value <<<.*>>> must be from the enumeration <<<Color>>>. Got <<<.*>>> type\.',
    ):
        ColorValueObject(value=StringMother.create())


@mark.unit_testing
def test_enumeration_value_object_raises_type_error_for_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ColorValueObject value <<<.*>>> must be from the enumeration <<<Color>>>. Got <<<.*>>> type\.',
    ):
        ColorValueObject(value=ColorMother.invalid_type())


@mark.unit_testing
def test_enumeration_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'EnumerationValueObject must be parameterized, e\.g\. "class ColorValueObject\(EnumerationValueObject\[ColorEnumeration\]\)".',  # noqa: E501
    ):

        class _InvalidEnumerationValueObject(EnumerationValueObject):  # type: ignore[ty:missing-type-argument]  # pragma: no cover
            pass


@mark.unit_testing
def test_enumeration_value_object_requires_enum_subclass() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"EnumerationValueObject\[\.\.\.\] <<<<class 'int'>>>> must be an Enum subclass\. Got <<<type>>> type\.",
    ):

        class _InvalidTypeEnumerationValueObject(EnumerationValueObject[int]):  # type: ignore[ty:invalid-type-arguments]  # pragma: no cover
            pass
