from typing import ForwardRef

from pytest import mark

from value_object_pattern.models.collections import (
    FrozenSetValueObject,
    MappingValueObject,
    SequenceValueObject,
    SetValueObject,
    TupleValueObject,
)


@mark.unit_testing
def test_mapping_value_object_formats_fallback_type_labels() -> None:
    assert MappingValueObject._format_type_argument(type_argument=ForwardRef('Item')) == "ForwardRef('Item')"


@mark.unit_testing
def test_sequence_value_object_formats_fallback_type_labels() -> None:
    assert SequenceValueObject._format_type_argument(type_argument=ForwardRef('Item')) == "ForwardRef('Item')"


@mark.unit_testing
def test_set_value_object_formats_fallback_type_labels() -> None:
    assert SetValueObject._format_type_argument(type_argument=ForwardRef('Item')) == "ForwardRef('Item')"


@mark.unit_testing
def test_frozen_set_value_object_formats_fallback_type_labels() -> None:
    assert FrozenSetValueObject._format_type_argument(type_argument=ForwardRef('Item')) == "ForwardRef('Item')"


@mark.unit_testing
def test_tuple_value_object_formats_fallback_type_labels() -> None:
    assert TupleValueObject._format_type_argument(type_argument=ForwardRef('Item')) == "ForwardRef('Item')"
