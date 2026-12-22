from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from enum import Enum
from typing import Any

from pytest import mark

from value_object_pattern import ValueObject
from value_object_pattern.models.primitive_conversion import to_display_primitive, to_primitive


class DisplayColor(Enum):
    RED = 'red'


class SelfDisplayingValueObject(ValueObject[str]):
    @override
    def _value_for_display(self) -> Any:
        return self

    @override
    def __str__(self) -> str:
        return 'self-display'


class SelfValueAttribute:
    value: SelfValueAttribute

    def __init__(self) -> None:
        self.value = self

    @override
    def __str__(self) -> str:
        return 'self-value'


class DisplayColorValueAttribute:
    value: DisplayColor

    def __init__(self) -> None:
        self.value = DisplayColor.RED


class SelfToPrimitives:
    def to_primitives(self) -> SelfToPrimitives:
        return self

    @override
    def __str__(self) -> str:
        return 'self-to-primitives'


class SelfValueObject(ValueObject[Any]):
    def __init__(self) -> None:
        super().__init__(value=self)

    @override
    def __str__(self) -> str:
        return 'self-value-object'


@mark.unit_testing
def test_to_primitive_uses_raw_value_when_display_value_points_to_self() -> None:
    assert to_primitive(value=SelfDisplayingValueObject(value='visible')) == 'visible'


@mark.unit_testing
def test_to_primitive_returns_string_when_value_object_value_points_to_self() -> None:
    assert to_primitive(value=SelfValueObject()) == 'self-value-object'


@mark.unit_testing
def test_to_display_primitive_returns_string_when_value_object_display_value_points_to_self() -> None:
    assert to_display_primitive(value=SelfDisplayingValueObject(value='visible')) == 'self-display'


@mark.unit_testing
def test_to_primitive_returns_string_when_value_attribute_points_to_self() -> None:
    assert to_primitive(value=SelfValueAttribute()) == 'self-value'


@mark.unit_testing
def test_to_primitive_converts_enum_value_attributes() -> None:
    assert to_primitive(value=DisplayColorValueAttribute()) == 'red'


@mark.unit_testing
def test_to_display_primitive_recursively_converts_collections() -> None:
    value = {
        'list': [DisplayColor.RED],
        'tuple': (DisplayColor.RED,),
        'set': {DisplayColor.RED},
        'frozenset': frozenset({DisplayColor.RED}),
    }

    assert to_display_primitive(value=value) == {
        'list': ['red'],
        'tuple': ('red',),
        'set': {'red'},
        'frozenset': frozenset({'red'}),
    }


@mark.unit_testing
def test_to_display_primitive_converts_value_attributes_and_unknown_objects() -> None:
    assert to_display_primitive(value=DisplayColorValueAttribute()) == 'red'
    assert to_display_primitive(value=object()).startswith('<object object at ')


@mark.unit_testing
def test_to_display_primitive_returns_string_when_to_primitives_is_available() -> None:
    assert to_display_primitive(value=SelfToPrimitives()) == 'self-to-primitives'
