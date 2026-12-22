from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from copy import copy, deepcopy
from types import MappingProxyType
from typing import Any, Generic, NoReturn, TypeVar, cast

from pytest import mark, raises as assert_raises

from value_object_pattern import ValueObject
from value_object_pattern.models.collections import MappingValueObject


class Code(ValueObject[str]):
    pass


class Quantity(ValueObject[int]):
    pass


class StringIntegerMapping(MappingValueObject[str, int]):
    pass


class StockMapping(MappingValueObject[Code, Quantity]):
    pass


class AnyMapping(MappingValueObject[Any, Any]):
    pass


class CustomMappingError(Exception):
    pass


@mark.unit_testing
def test_mapping_value_object_accepts_mapping_implementations() -> None:
    mapping = StringIntegerMapping(value=MappingProxyType({'a': 1}))

    assert dict(mapping.value) == {'a': 1}


@mark.unit_testing
def test_mapping_value_object_exposes_read_only_defensive_value() -> None:
    source = {'a': 1}
    mapping = StringIntegerMapping(value=source)
    exposed: Any = mapping.value

    source['b'] = 2
    with assert_raises(
        expected_exception=TypeError,
        match=r"'mappingproxy' object does not support item assignment",
    ):
        exposed['b'] = 2

    assert dict(mapping.value) == {'a': 1}
    assert type(mapping.value) is MappingProxyType


@mark.unit_testing
def test_mapping_value_object_exposes_mapping_protocols() -> None:
    mapping = StringIntegerMapping(value={'a': 1, 'b': 2})

    assert 'a' in mapping
    assert mapping['a'] == 1
    assert list(mapping) == ['a', 'b']
    assert list(mapping.keys()) == ['a', 'b']
    assert list(mapping.values()) == [1, 2]
    assert list(mapping.items()) == [('a', 1), ('b', 2)]
    assert len(mapping) == 2
    assert not mapping.is_empty()
    assert StringIntegerMapping(value={}).is_empty()


@mark.unit_testing
def test_mapping_value_object_rejects_invalid_outer_type() -> None:
    invalid_outer: Any = [('a', 1)]

    with assert_raises(
        expected_exception=TypeError,
        match=r"StringIntegerMapping value <<<\[\('a', 1\)\]>>> must be a mapping\. Got <<<list>>> type\.",
    ):
        StringIntegerMapping(value=invalid_outer)


@mark.unit_testing
def test_mapping_value_object_rejects_invalid_key_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringIntegerMapping key <<<1>>> must be of type <<<str>>>\. Got <<<int>>> type\.',
    ):
        StringIntegerMapping(value={1: 1})


@mark.unit_testing
def test_mapping_value_object_rejects_invalid_item_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'StringIntegerMapping item <<<invalid>>> must be of type <<<int>>>\. Got <<<str>>> type\.',
    ):
        StringIntegerMapping(value={'a': 'invalid'})


@mark.unit_testing
def test_mapping_value_object_supports_any_and_union_types() -> None:
    assert dict(AnyMapping(value={1: 'one', 'two': 2}).value) == {1: 'one', 'two': 2}
    assert dict(MappingValueObject[str | int, str | int](value={'a': 1, 2: 'b'}).value) == {'a': 1, 2: 'b'}


@mark.unit_testing
def test_mapping_value_object_union_rejects_bool_key() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject\[str \| int, int\] key <<<True>>> must be of type <<<str \| int>>>\. Got <<<bool>>> type\.',  # noqa: E501
    ):
        MappingValueObject[str | int, int](value={True: 1})


@mark.unit_testing
def test_mapping_value_object_union_rejects_bool_item() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject\[str, str \| int\] item <<<True>>> must be of type <<<str \| int>>>\. Got <<<bool>>> type\.',  # noqa: E501
    ):
        MappingValueObject[str, str | int](value={'a': True})


@mark.unit_testing
def test_mapping_value_object_supports_named_and_inline_construction() -> None:
    first = MappingValueObject[str, int](value={'a': 1})
    second = MappingValueObject[str, int](value=MappingProxyType({'a': 1}))

    assert first == second
    assert first.__class__ is second.__class__
    assert StringIntegerMapping(value={'a': 1})['a'] == 1


@mark.unit_testing
def test_mapping_constructor_converts_primitive_and_preserves_typed_entries() -> None:
    typed_code = Code(value='b')
    typed_quantity = Quantity(value=2)

    mapping = StockMapping(value={'a': 1, typed_code: typed_quantity})

    assert mapping['a'] == Quantity(value=1)
    assert mapping['b'] is typed_quantity
    assert any(key is typed_code for key in mapping)


@mark.unit_testing
def test_mapping_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject must be parameterized, e\.g\. `MappingValueObject\[str, int\]`\.',
    ):

        class InvalidMapping(MappingValueObject):  # type: ignore[ty:missing-type-argument]
            pass


@mark.unit_testing
def test_mapping_value_object_rejects_incomplete_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject must be parameterized as `MappingValueObject\[T, U\]`\.',
    ):
        MappingValueObject[str]  # type: ignore[ty:invalid-type-arguments]


@mark.unit_testing
def test_mapping_value_object_rejects_excessive_type_arguments() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject must be parameterized as `MappingValueObject\[T, U\]`\.',
    ):
        MappingValueObject[str, int, float]  # type: ignore[ty:invalid-type-arguments]


@mark.unit_testing
def test_mapping_value_object_rejects_non_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        MappingValueObject[str, 1](value={'a': 1})  # type: ignore[ty:invalid-type-form]


@mark.unit_testing
def test_mapping_value_object_allows_typevar_parameterization() -> None:
    key_type = TypeVar('key_type')
    value_type = TypeVar('value_type')

    class GenericMapping(MappingValueObject[key_type, value_type], Generic[key_type, value_type]):
        pass

    class ConcreteMapping(GenericMapping[str, int]):
        pass

    assert dict(ConcreteMapping(value={'a': 1}).value) == {'a': 1}


@mark.unit_testing
def test_mapping_value_object_converts_primitive_keys_and_values() -> None:
    mapping = StockMapping(value={Code(value='a'): Quantity(value=1)})

    assert 'a' in mapping
    assert mapping['a'] == Quantity(value=1)
    assert mapping.get(key='a') == Quantity(value=1)
    assert mapping.get(key='missing', default=2) == Quantity(value=2)
    assert mapping.set(key='b', value=2).to_primitives() == {'a': 1, 'b': 2}
    assert mapping.merge(values={'b': 2}).to_primitives() == {'a': 1, 'b': 2}
    assert mapping.delete(key='a').is_empty()


@mark.unit_testing
def test_mapping_value_object_get_preserves_missing_and_validation_behavior() -> None:
    mapping = StringIntegerMapping(value={'a': 1})

    assert mapping.get(key='missing') is None
    assert mapping.get(key='missing', default=2) == 2

    with assert_raises(
        expected_exception=TypeError,
        match=r'MappingValueObject item <<<invalid>>> must be of type <<<int>>>\. Got <<<str>>> type\.',
    ):
        mapping.get(key='missing', default='invalid')


@mark.unit_testing
def test_mapping_value_object_updates_preserve_original() -> None:
    original = StringIntegerMapping(value={'a': 1})

    assert dict(original.set(key='a', value=2).value) == {'a': 2}
    assert dict(original.merge(values=MappingProxyType({'b': 2})).value) == {
        'a': 1,
        'b': 2,
    }
    assert original.value == {'a': 1}


@mark.unit_testing
def test_mapping_value_object_delete_raises_key_error_for_missing_key() -> None:
    original = StringIntegerMapping(value={'a': 1})

    with assert_raises(
        expected_exception=KeyError,
        match=r"'missing'",
    ):
        original.delete(key='missing')


@mark.unit_testing
def test_mapping_value_object_merge_rejects_invalid_outer_type() -> None:
    original = StringIntegerMapping(value={'a': 1})
    invalid_merge: Any = [('b', 2)]

    with assert_raises(
        expected_exception=TypeError,
        match=r"MappingValueObject value <<<\[\('b', 2\)\]>>> must be a mapping\. Got <<<list>>> type\.",
    ):
        original.merge(values=invalid_merge)


@mark.unit_testing
def test_mapping_value_object_primitive_conversion_preserves_dict_shape() -> None:
    mapping = StockMapping.from_primitives(value={'a': 1})
    key, value = next(iter(mapping.items()))

    assert isinstance(key, Code)
    assert isinstance(value, Quantity)
    assert mapping.to_primitives() == {'a': 1}
    assert type(mapping.to_primitives()) is dict


@mark.unit_testing
def test_mapping_value_object_inline_from_primitives_delegates_through_alias() -> None:
    mapping = MappingValueObject[str, Quantity].from_primitives(value={'a': 1})

    assert isinstance(mapping['a'], Quantity)


@mark.unit_testing
def test_mapping_value_object_from_primitives_rejects_invalid_outer_value() -> None:
    invalid: Any = [('a', 1)]

    with assert_raises(
        expected_exception=TypeError,
        match=r"StockMapping value <<<\[\('a', 1\)\]>>> must be a mapping\. Got <<<list>>> type\.",
    ):
        StockMapping.from_primitives(value=invalid)


@mark.unit_testing
def test_mapping_value_object_copy_and_deepcopy_retain_snapshot_behavior() -> None:
    mapping = StringIntegerMapping(value={'a': 1})

    assert copy(mapping) == mapping
    assert copy(mapping) is not mapping
    assert deepcopy(mapping) == mapping
    assert deepcopy(mapping) is not mapping


@mark.unit_testing
def test_mapping_value_object_hashes_by_contents() -> None:
    first = StringIntegerMapping(value={'a': 1, 'b': 2})
    second = StringIntegerMapping(value={'b': 2, 'a': 1})

    assert hash(first) == hash(second)
    assert hash(first) == hash(frozenset({('a', 1), ('b', 2)}))


@mark.unit_testing
def test_mapping_value_object_delegates_invalid_type_argument_count_error() -> None:
    class CustomParameterMapping(MappingValueObject[str, int]):
        @classmethod
        @override
        def _raise_invalid_type_argument_count(cls) -> NoReturn:
            raise CustomMappingError('custom mapping argument count')

    with assert_raises(
        expected_exception=CustomMappingError,
        match=r'custom mapping argument count',
    ):
        cast(Any, CustomParameterMapping)[str]


@mark.unit_testing
def test_mapping_value_object_delegates_missing_parameterization_error() -> None:
    with assert_raises(
        expected_exception=CustomMappingError,
        match=r'custom missing mapping parameterization',
    ):

        class InvalidMappingValueObject(MappingValueObject):  # type: ignore[ty:missing-type-argument]
            @classmethod
            @override
            def _raise_missing_type_arguments(cls) -> NoReturn:
                raise CustomMappingError('custom missing mapping parameterization')


@mark.unit_testing
def test_mapping_value_object_delegates_invalid_type_argument_error() -> None:
    class CustomTypeArgumentMapping(MappingValueObject[str, int]):
        @classmethod
        @override
        def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
            raise CustomMappingError(f'custom mapping type argument: {value}')

    with assert_raises(
        expected_exception=CustomMappingError,
        match=r'custom mapping type argument: 1',
    ):
        invalid_mapping_value_object = cast(Any, CustomTypeArgumentMapping)[str, 1]
        invalid_mapping_value_object(value={'a': 1})


@mark.unit_testing
def test_mapping_value_object_delegates_missing_key_error() -> None:
    class CustomKeyMapping(MappingValueObject[str, int]):
        @override
        def _raise_key_not_found(self, *, key: Any, error: KeyError) -> NoReturn:
            raise CustomMappingError(f'custom mapping key: {key}')

    with assert_raises(
        expected_exception=CustomMappingError,
        match=r'custom mapping key: missing',
    ):
        CustomKeyMapping(value={'a': 1}).delete(key='missing')


@mark.unit_testing
def test_mapping_value_object_getitem_raises_complete_key_error() -> None:
    with assert_raises(
        expected_exception=KeyError,
        match=r"'missing'",
    ):
        MappingValueObject[str, int](value={'a': 1})['missing']
