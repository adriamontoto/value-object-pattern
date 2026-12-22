from enum import Enum
from typing import Any

from pytest import mark

from value_object_pattern import ValueObject
from value_object_pattern.models.collections import ListValueObject


class DisplayColor(Enum):
    RED = 'red'


class DisplayColorValueObject(ValueObject[DisplayColor]):
    pass


class DisplayColorValueObjectList(ListValueObject[DisplayColorValueObject]):
    pass


class AnyDisplayListValueObject(ListValueObject[Any]):
    pass


class DisplayColorValueAttribute:
    value: DisplayColor

    def __init__(self) -> None:
        self.value = DisplayColor.RED


class NumberValueAttribute:
    value: int

    def __init__(self) -> None:
        self.value = 42


@mark.unit_testing
def test_list_value_object_repr_handles_enum_display_values_inside_value_objects() -> None:
    sequence = DisplayColorValueObjectList(value=[DisplayColorValueObject(value=DisplayColor.RED)])

    assert repr(sequence) == '["\'red\'"]'


@mark.unit_testing
def test_list_value_object_str_handles_enum_display_values_inside_value_objects() -> None:
    sequence = DisplayColorValueObjectList(value=[DisplayColorValueObject(value=DisplayColor.RED)])

    assert str(sequence) == "['red']"


@mark.unit_testing
def test_list_value_object_repr_handles_enum_value_attributes() -> None:
    sequence = AnyDisplayListValueObject(value=[DisplayColorValueAttribute()])

    assert repr(sequence) == '["\'red\'"]'


@mark.unit_testing
def test_list_value_object_str_handles_enum_value_attributes() -> None:
    sequence = AnyDisplayListValueObject(value=[DisplayColorValueAttribute()])

    assert str(sequence) == "['red']"


@mark.unit_testing
def test_list_value_object_repr_handles_primitive_value_attributes() -> None:
    sequence = AnyDisplayListValueObject(value=[NumberValueAttribute()])

    assert repr(sequence) == "['42']"


@mark.unit_testing
def test_list_value_object_str_handles_primitive_value_attributes() -> None:
    sequence = AnyDisplayListValueObject(value=[NumberValueAttribute()])

    assert str(sequence) == "['42']"
