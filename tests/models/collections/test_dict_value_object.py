from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from enum import Enum
from typing import Any, ForwardRef, NoReturn, TypeVar, cast

from pytest import mark, raises as assert_raises

from value_object_pattern import BaseModel, EnumerationValueObject, ValueObject
from value_object_pattern.models.collections import DictValueObject


class StrIntDictValueObject(DictValueObject[str, int]):
    pass


class CustomDictTypeError(TypeError):
    pass


class AnyKeyDictValueObject(DictValueObject[Any, int]):
    pass


class AnyValueDictValueObject(DictValueObject[str, Any]):
    pass


class AnyDictValueObject(DictValueObject[Any, Any]):
    pass


class IntOrStrKeyDictValueObject(DictValueObject[int | str, int]):
    pass


class StrIntOrStrValueDictValueObject(DictValueObject[str, int | str]):
    pass


class AnyOrIntKeyDictValueObject(DictValueObject[int | Any, int]):
    pass


class StrIntOrAnyValueDictValueObject(DictValueObject[str, int | Any]):
    pass


class IntOrStrIntOrStrDictValueObject(DictValueObject[int | str, int | str]):
    pass


class SimpleValueObject(ValueObject[int]):
    pass


class StrValueObjectDict(DictValueObject[str, SimpleValueObject]):
    pass


class NestedModel(BaseModel):
    def __init__(self, code: int) -> None:
        self.code = code


class StrNestedModelDict(DictValueObject[str, NestedModel]):
    pass


class CustomObject:
    @override
    def __repr__(self) -> str:
        return 'custom-object'


class StrCustomObjectDict(DictValueObject[str, CustomObject]):
    pass


class ValueObjectIntDict(DictValueObject[SimpleValueObject, int]):
    pass


class DummyEnum(Enum):
    ADMIN = 'admin'
    USER = 'user'


class EnumIntDict(DictValueObject[DummyEnum, int]):
    pass


class Status(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class StrEnumDict(DictValueObject[str, Status]):
    pass


class CustomKeyWithToPrimitives:
    def __init__(self, value: str) -> None:
        self.value = value

    def to_primitives(self) -> str:
        return f'custom-{self.value}'

    @override
    def __hash__(self) -> int:
        return hash(self.value)

    @override
    def __eq__(self, other: object) -> bool:
        return isinstance(other, CustomKeyWithToPrimitives) and self.value == other.value


class CustomKeyWithToPrimitivesIntDict(DictValueObject[CustomKeyWithToPrimitives, int]):
    pass


class CustomValueWithToPrimitives:
    def __init__(self, data: str) -> None:
        self.data = data

    def to_primitives(self) -> str:
        return f'custom-{self.data}'


class StrCustomValueDict(DictValueObject[str, CustomValueWithToPrimitives]):
    pass


class StatusValueObject(ValueObject[Status]):
    pass


class StatusValueObjectIntDict(DictValueObject[StatusValueObject, int]):
    pass


class CustomKey:
    def __init__(self, name: str) -> None:
        self.name = name

    @override
    def __repr__(self) -> str:
        return f'CustomKey({self.name})'

    @override
    def __hash__(self) -> int:
        return hash(self.name)

    @override
    def __eq__(self, other: object) -> bool:
        return isinstance(other, CustomKey) and self.name == other.name


class CustomKeyIntDict(DictValueObject[CustomKey, int]):
    pass


class ModelValue(BaseModel):
    def __init__(self, name: str) -> None:
        self.name = name


class StatusEnumValueObject(EnumerationValueObject[Status]):
    pass


class StrModelValueDict(DictValueObject[str, ModelValue]):
    pass


class StrModelValueOrStatusDict(DictValueObject[str, ModelValue | Status]):
    pass


class StatusEnumValueObjectDict(DictValueObject[StatusEnumValueObject, StatusEnumValueObject]):
    pass


@mark.unit_testing
def test_dict_value_object_contains_existing_key() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    assert 'a' in mapping


@mark.unit_testing
def test_dict_value_object_contains_converts_primitive_key() -> None:
    mapping = ValueObjectIntDict(value={SimpleValueObject(value=1): 10})

    assert 1 in mapping


@mark.unit_testing
def test_dict_value_object_iter_returns_keys() -> None:
    mapping = StrIntDictValueObject(value={'a': 1, 'b': 2})

    assert list(mapping) == ['a', 'b']


@mark.unit_testing
def test_dict_value_object_len_counts_items() -> None:
    mapping = StrIntDictValueObject(value={'a': 1, 'b': 2})

    assert len(mapping) == 2


@mark.unit_testing
def test_dict_value_object_reversed_returns_reversed_keys() -> None:
    mapping = StrIntDictValueObject(value={'a': 1, 'b': 2})

    assert list(reversed(mapping)) == ['b', 'a']


@mark.unit_testing
def test_dict_value_object_getitem_returns_value_for_key() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    assert mapping['a'] == 1


@mark.unit_testing
def test_dict_value_object_getitem_converts_primitive_key() -> None:
    mapping = ValueObjectIntDict(value={SimpleValueObject(value=1): 10})

    assert mapping[1] == 10


@mark.unit_testing
def test_dict_value_object_items_view_matches_pairs() -> None:
    mapping = StrIntDictValueObject(value={'a': 1, 'b': 2})

    assert list(mapping.items()) == [('a', 1), ('b', 2)]


@mark.unit_testing
def test_dict_value_object_keys_view_matches_keys() -> None:
    mapping = StrIntDictValueObject(value={'a': 1, 'b': 2})

    assert list(mapping.keys()) == ['a', 'b']


@mark.unit_testing
def test_dict_value_object_values_view_matches_values() -> None:
    mapping = StrIntDictValueObject(value={'a': 1, 'b': 2})

    assert list(mapping.values()) == [1, 2]


@mark.unit_testing
def test_dict_value_object_str_matches_underlying_dict() -> None:
    values = {'a': 1, 'b': 2}

    assert str(StrIntDictValueObject(value=values)) == str(values)


@mark.unit_testing
def test_dict_value_object_repr_includes_class_and_value() -> None:
    values = {'a': 1}

    assert repr(StrIntDictValueObject(value=values)) == f'StrIntDictValueObject(value={values!r})'


@mark.unit_testing
def test_dict_value_object_value_is_defensively_copied() -> None:
    values = {'a': 1}
    mapping = StrIntDictValueObject(value=values)
    values['b'] = 2
    exposed_values = mapping.value
    exposed_values['c'] = 3

    assert mapping.value == {'a': 1}
    assert mapping.value is not values
    assert exposed_values is not mapping.value


@mark.unit_testing
def test_dict_value_object_is_empty_returns_true_for_empty_dict() -> None:
    assert StrIntDictValueObject(value={}).is_empty()


@mark.unit_testing
def test_dict_value_object_is_empty_returns_false_for_non_empty_dict() -> None:
    assert not StrIntDictValueObject(value={'a': 1}).is_empty()


@mark.unit_testing
def test_dict_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject must be parameterised, e\.g\. `class StrIntDict\(DictValueObject\[str, int\]\)`.',
    ):

        class _InvalidDictValueObject(DictValueObject):  # type: ignore[ty:missing-type-argument]  # pragma: no cover
            pass


@mark.unit_testing
def test_dict_value_object_requires_key_type_argument_to_be_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):

        class _InvalidKeyDictValueObject(DictValueObject[1, int]):  # type: ignore[ty:invalid-type-form]  # pragma: no cover
            pass


@mark.unit_testing
def test_dict_value_object_requires_value_type_argument_to_be_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):

        class _InvalidValueDictValueObject(DictValueObject[str, 1]):  # type: ignore[ty:invalid-type-form]  # pragma: no cover
            pass


@mark.unit_testing
def test_dict_value_object_allows_typevar_parameterization() -> None:
    TKey = TypeVar('TKey')
    TValue = TypeVar('TValue')

    class _GenericDictValueObject(DictValueObject[TKey, TValue]):  # pragma: no cover
        pass

    assert getattr(_GenericDictValueObject, '_key_type') is TKey  # noqa: B009
    assert getattr(_GenericDictValueObject, '_value_type') is TValue  # noqa: B009


@mark.unit_testing
def test_dict_value_object_raises_type_error_when_value_is_not_dict() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<\[\]>>> must be a dict\. Got <<<list>>> type\.',
    ):
        StrIntDictValueObject(value=cast(Any, []))


@mark.unit_testing
def test_dict_value_object_raises_type_error_when_key_has_wrong_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<1>>> must be of type <<<str>>> type\. Got <<<int>>> type\.',
    ):
        StrIntDictValueObject(value={1: 2})


@mark.unit_testing
def test_dict_value_object_raises_type_error_when_value_has_wrong_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<wrong>>> must be of type <<<int>>> type\. Got <<<str>>> type\.',
    ):
        StrIntDictValueObject(value={'a': 'wrong'})


@mark.unit_testing
def test_dict_value_object_get_returns_default_when_missing_key() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    assert mapping.get(key='b', default=2) == 2


@mark.unit_testing
def test_dict_value_object_get_returns_none_when_key_missing_and_no_default() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    assert mapping.get(key='b') is None


@mark.unit_testing
def test_dict_value_object_get_converts_primitive_key() -> None:
    mapping = ValueObjectIntDict(value={SimpleValueObject(value=1): 10})

    assert mapping.get(key=1) == 10


@mark.unit_testing
def test_dict_value_object_set_converts_primitive_key_and_value() -> None:
    mapping = StrValueObjectDict(value={'a': SimpleValueObject(value=1)})

    updated_mapping = mapping.set(key='b', value=2)

    assert updated_mapping['b'] == SimpleValueObject(value=2)
    assert mapping.value == {'a': SimpleValueObject(value=1)}


@mark.unit_testing
def test_dict_value_object_set_replaces_existing_key() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    updated_mapping = mapping.set(key='a', value=2)

    assert updated_mapping['a'] == 2
    assert mapping['a'] == 1


@mark.unit_testing
def test_dict_value_object_merge_converts_values_and_preserves_original() -> None:
    mapping = StrValueObjectDict(value={'a': SimpleValueObject(value=1)})

    updated_mapping = mapping.merge(values={'a': 2, 'b': 3})

    assert updated_mapping.to_primitives() == {'a': 2, 'b': 3}
    assert mapping.to_primitives() == {'a': 1}


@mark.unit_testing
def test_dict_value_object_merge_converts_primitive_keys() -> None:
    mapping = ValueObjectIntDict(value={SimpleValueObject(value=1): 10})

    updated_mapping = mapping.merge(values={2: 20})

    assert updated_mapping[2] == 20


@mark.unit_testing
def test_dict_value_object_merge_rejects_non_dict_values() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"DictValueObject value <<<\['b', 2\]>>> must be a dict\. Got <<<list>>> type\.",
    ):
        StrIntDictValueObject(value={'a': 1}).merge(values=cast(Any, ['b', 2]))


@mark.unit_testing
def test_dict_value_object_delete_converts_primitive_key() -> None:
    mapping = ValueObjectIntDict(value={SimpleValueObject(value=1): 10, SimpleValueObject(value=2): 20})

    updated_mapping = mapping.delete(key=1)

    assert 1 not in updated_mapping
    assert 2 in updated_mapping
    assert 1 in mapping


@mark.unit_testing
def test_dict_value_object_delete_raises_key_error_for_missing_key() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    with assert_raises(
        expected_exception=KeyError,
        match=r"'b'",
    ):
        mapping.delete(key='b')


@mark.unit_testing
def test_dict_value_object_get_raises_type_error_when_default_has_wrong_type() -> None:
    mapping = StrIntDictValueObject(value={'a': 1})

    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<1\.5>>> must be of type <<<int>>> type\. Got <<<float>>> type\.',
    ):
        mapping.get(key='b', default=cast(Any, 1.5))


@mark.unit_testing
def test_dict_value_object_any_accepts_mixed_entries() -> None:
    mapping = AnyDictValueObject(value={1: 'one', 'b': 2, ('tuple',): object()})

    assert len(mapping) == 3


@mark.unit_testing
def test_dict_value_object_any_retains_values() -> None:
    mapping = AnyDictValueObject(value={'b': 2})

    assert mapping['b'] == 2


@mark.unit_testing
def test_dict_value_object_any_key_allows_mixed_key_types() -> None:
    mapping = AnyKeyDictValueObject(value={1: 1, 'b': 2})

    assert set(mapping.keys()) == {1, 'b'}


@mark.unit_testing
def test_dict_value_object_any_value_allows_mixed_value_types() -> None:
    mapping = AnyValueDictValueObject(value={'a': 1, 'b': 'two'})

    assert list(mapping.values()) == [1, 'two']


@mark.unit_testing
def test_dict_value_object_get_allows_default_when_value_type_is_any() -> None:
    mapping = AnyValueDictValueObject(value={'a': 1})
    sentinel = object()

    assert mapping.get(key='missing', default=sentinel) is sentinel


@mark.unit_testing
def test_dict_value_object_get_allows_default_when_value_union_contains_any() -> None:
    mapping = StrIntOrAnyValueDictValueObject(value={'a': 1})
    sentinel = object()

    assert mapping.get(key='missing', default=sentinel) is sentinel


@mark.unit_testing
def test_dict_value_object_get_rejects_default_outside_union_value_types() -> None:
    mapping = StrIntOrStrValueDictValueObject(value={'a': 1})

    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<1\.5>>> must be of type <<<int \| str>>> type\. Got <<<float>>> type\.',
    ):
        mapping.get(key='missing', default=cast(Any, 1.5))


@mark.unit_testing
def test_dict_value_object_get_rejects_bool_default_when_union_contains_int() -> None:
    mapping = StrIntOrStrValueDictValueObject(value={'a': 1})

    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<True>>> must be of type <<<int \| str>>> type\. Got <<<bool>>> type\.',
    ):
        mapping.get(key='missing', default=True)


@mark.unit_testing
def test_dict_value_object_get_accepts_default_inside_union_value_types() -> None:
    mapping = StrIntOrStrValueDictValueObject(value={'a': 1})

    assert mapping.get(key='missing', default='fallback') == 'fallback'


@mark.unit_testing
def test_dict_value_object_format_single_type_handles_forward_ref() -> None:
    assert DictValueObject._format_single_type(type=ForwardRef('SomeType')) == "ForwardRef('SomeType')"


@mark.unit_testing
def test_dict_value_object_accepts_union_key_types() -> None:
    mapping = IntOrStrKeyDictValueObject(value={1: 10, 'b': 20})

    assert set(mapping.keys()) == {1, 'b'}


@mark.unit_testing
def test_dict_value_object_union_key_rejects_out_of_union_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<1\.5>>> must be of type <<<int \| str>>> type\. Got <<<float>>> type\.',
    ):
        IntOrStrKeyDictValueObject(value={1.5: 1})


@mark.unit_testing
def test_dict_value_object_union_key_rejects_bool_when_union_contains_int() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<True>>> must be of type <<<int \| str>>> type\. Got <<<bool>>> type\.',
    ):
        IntOrStrKeyDictValueObject(value={True: 1})


@mark.unit_testing
def test_dict_value_object_accepts_union_value_types() -> None:
    mapping = StrIntOrStrValueDictValueObject(value={'a': 1, 'b': 'two'})

    assert list(mapping.values()) == [1, 'two']


@mark.unit_testing
def test_dict_value_object_union_value_rejects_out_of_union_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<2\.5>>> must be of type <<<int \| str>>> type\. Got <<<float>>> type\.',
    ):
        StrIntOrStrValueDictValueObject(value={'a': 1, 'b': 2.5})


@mark.unit_testing
def test_dict_value_object_union_value_rejects_bool_when_union_contains_int() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<True>>> must be of type <<<int \| str>>> type\. Got <<<bool>>> type\.',
    ):
        StrIntOrStrValueDictValueObject(value={'a': True})


@mark.unit_testing
def test_dict_value_object_union_with_any_key_allows_anything() -> None:
    mapping = AnyOrIntKeyDictValueObject(value={1: 1, 'b': 2, 1.5: 3})

    assert len(mapping) == 3


@mark.unit_testing
def test_dict_value_object_union_with_any_value_allows_anything() -> None:
    mapping = StrIntOrAnyValueDictValueObject(value={'a': 1, 'b': 2.5})

    assert mapping['b'] == 2.5


@mark.unit_testing
def test_dict_value_object_type_label_formats_union_with_any_for_keys() -> None:
    mapping = AnyOrIntKeyDictValueObject(value={1: 1})

    assert mapping._type_label(type=mapping._key_type) == 'int | Any'


@mark.unit_testing
def test_dict_value_object_type_label_formats_union_with_any_for_values() -> None:
    mapping = StrIntOrAnyValueDictValueObject(value={'a': 1})

    assert mapping._type_label(type=mapping._value_type) == 'int | Any'


@mark.unit_testing
def test_dict_value_object_from_primitives_with_primitive_types_keeps_values() -> None:
    mapping = StrIntDictValueObject.from_primitives(value={'a': 1, 'b': 2})

    assert mapping.value == {'a': 1, 'b': 2}


@mark.unit_testing
def test_dict_value_object_from_primitives_with_invalid_type_raises_type_error() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject value <<<None>>> must be a dict\. Got <<<NoneType>>> type\.',
    ):
        StrIntDictValueObject.from_primitives(value=cast(Any, None))


@mark.unit_testing
def test_dict_value_object_from_primitives_with_any_types_keeps_values() -> None:
    raw = {'a': [1, 2], 3: {'nested': 'value'}}

    mapping = AnyDictValueObject.from_primitives(value=raw)

    assert mapping.value == raw


@mark.unit_testing
def test_dict_value_object_from_primitives_with_value_object_values_builds_instances() -> None:
    mapping = StrValueObjectDict.from_primitives(value={'x': 10, 'y': 20})

    assert all(isinstance(item, SimpleValueObject) for item in mapping.values())
    assert {key: item.value for key, item in mapping.items()} == {'x': 10, 'y': 20}


@mark.unit_testing
def test_dict_value_object_from_primitives_with_value_object_keys_builds_instances() -> None:
    mapping = ValueObjectIntDict.from_primitives(value={1: 10, 2: 20})

    assert all(isinstance(key, SimpleValueObject) for key in mapping)
    assert {key.value: value for key, value in mapping.items()} == {1: 10, 2: 20}


@mark.unit_testing
def test_dict_value_object_from_primitives_with_base_model_values_builds_instances() -> None:
    mapping = StrModelValueDict.from_primitives(value={'user': {'name': 'alice'}})

    value = next(iter(mapping.values()))

    assert isinstance(value, ModelValue)
    assert value.name == 'alice'


@mark.unit_testing
def test_dict_value_object_from_primitives_with_enum_keys_builds_members() -> None:
    mapping = EnumIntDict.from_primitives(value={'admin': 1, 'user': 2})

    assert mapping.value == {DummyEnum.ADMIN: 1, DummyEnum.USER: 2}


@mark.unit_testing
def test_dict_value_object_from_primitives_with_enum_values_builds_members() -> None:
    mapping = StrEnumDict.from_primitives(value={'u1': 'active', 'u2': 'inactive'})

    assert mapping.value == {'u1': Status.ACTIVE, 'u2': Status.INACTIVE}


@mark.unit_testing
def test_dict_value_object_from_primitives_with_union_value_candidates_builds_matching_types() -> None:
    mapping = StrModelValueOrStatusDict.from_primitives(value={'m': {'name': 'alice'}, 's': 'active'})

    assert isinstance(mapping.value['m'], ModelValue)
    assert mapping.value['m'].name == 'alice'
    assert mapping.value['s'] is Status.ACTIVE


@mark.unit_testing
def test_dict_value_object_from_primitives_with_enumeration_value_object_builds_instances() -> None:
    mapping = StatusEnumValueObjectDict.from_primitives(value={'active': 'inactive'})

    key = next(iter(mapping.keys()))
    value = next(iter(mapping.values()))

    assert isinstance(key, StatusEnumValueObject)
    assert isinstance(value, StatusEnumValueObject)
    assert key.value == Status.ACTIVE
    assert value.value == Status.INACTIVE


@mark.unit_testing
def test_dict_value_object_from_primitives_with_union_key_and_value_returns_raw_items() -> None:
    mapping = IntOrStrIntOrStrDictValueObject.from_primitives(value={1: 'a', 'b': 2})

    assert mapping.value == {1: 'a', 'b': 2}


@mark.unit_testing
def test_dict_value_object_from_primitives_with_invalid_enum_key_raises_value_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r"'unknown' is not a valid DummyEnum",
    ):
        EnumIntDict.from_primitives(value={'unknown': 1})


@mark.unit_testing
def test_dict_value_object_from_primitives_with_invalid_enum_value_raises_value_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r"'unknown' is not a valid Status",
    ):
        StrEnumDict.from_primitives(value={'u1': 'unknown'})


@mark.unit_testing
def test_dict_value_object_to_primitives_with_primitive_types() -> None:
    dict_value_object = StrIntDictValueObject(value={'a': 1, 'b': 2, 'c': 3})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'a': 1, 'b': 2, 'c': 3}
    assert isinstance(primitives, dict)


@mark.unit_testing
def test_dict_value_object_to_primitives_with_value_object_values() -> None:
    dict_value_object = StrValueObjectDict(value={'x': SimpleValueObject(value=10), 'y': SimpleValueObject(value=20)})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'x': 10, 'y': 20}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_base_model_values() -> None:
    dict_value_object = StrNestedModelDict(value={'first': NestedModel(code=1), 'second': NestedModel(code=2)})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'first': {'code': 1}, 'second': {'code': 2}}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_custom_object_values() -> None:
    dict_value_object = StrCustomObjectDict(value={'obj1': CustomObject(), 'obj2': CustomObject()})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'obj1': 'custom-object', 'obj2': 'custom-object'}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_value_object_keys() -> None:
    dict_value_object = ValueObjectIntDict(value={SimpleValueObject(value=1): 10, SimpleValueObject(value=2): 20})

    primitives = dict_value_object.to_primitives()

    assert primitives == {1: 10, 2: 20}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_enum_keys() -> None:
    dict_value_object = EnumIntDict(value={DummyEnum.ADMIN: 1, DummyEnum.USER: 2})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'admin': 1, 'user': 2}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_enum_values() -> None:
    dict_value_object = StrEnumDict(value={'user1': Status.ACTIVE, 'user2': Status.INACTIVE})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'user1': 'active', 'user2': 'inactive'}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_nested_collections() -> None:
    dict_value_object = AnyValueDictValueObject(value={'nums1': [1, 2, 3], 'nums2': [4, 5, 6]})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'nums1': [1, 2, 3], 'nums2': [4, 5, 6]}


@mark.unit_testing
def test_dict_value_object_to_primitives_recursively_converts_nested_value_objects_in_collections() -> None:
    dict_value_object = AnyValueDictValueObject(
        value={
            'nums': [SimpleValueObject(value=1), SimpleValueObject(value=2)],
            'nested': {'value': SimpleValueObject(value=3)},
        }
    )

    primitives = dict_value_object.to_primitives()

    assert primitives == {'nums': [1, 2], 'nested': {'value': 3}}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_empty_dict() -> None:
    dict_value_object = StrIntDictValueObject(value={})

    primitives = dict_value_object.to_primitives()

    assert primitives == {}
    assert isinstance(primitives, dict)


@mark.unit_testing
def test_dict_value_object_to_primitives_with_none_values() -> None:
    dict_value_object = AnyValueDictValueObject(value={'a': 1, 'b': None, 'c': 3})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'a': 1, 'b': None, 'c': 3}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_bytes_values() -> None:
    dict_value_object = AnyValueDictValueObject(value={'data1': b'hello', 'data2': b'world'})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'data1': b'hello', 'data2': b'world'}


@mark.unit_testing
def test_dict_value_object_to_primitives_preserves_all_entries() -> None:
    dict_value_object = StrIntDictValueObject(value={'z': 26, 'a': 1, 'm': 13})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'z': 26, 'a': 1, 'm': 13}
    assert len(primitives) == 3


@mark.unit_testing
def test_dict_value_object_to_primitives_with_boolean_values() -> None:
    dict_value_object = AnyValueDictValueObject(value={'active': True, 'deleted': False, 'enabled': True})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'active': True, 'deleted': False, 'enabled': True}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_float_values() -> None:
    dict_value_object = AnyValueDictValueObject(value={'pi': 3.14, 'e': 2.71, 'phi': 1.61})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'pi': 3.14, 'e': 2.71, 'phi': 1.61}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_string_keys_and_values() -> None:
    dict_value_object = AnyValueDictValueObject(value={'hello': 'world', 'foo': 'bar', 'key': 'value'})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'hello': 'world', 'foo': 'bar', 'key': 'value'}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_integer_keys() -> None:
    dict_value_object = AnyDictValueObject(value={1: 'one', 2: 'two', 3: 'three'})

    primitives = dict_value_object.to_primitives()

    assert primitives == {1: 'one', 2: 'two', 3: 'three'}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_non_base_model_having_to_primitives_as_key() -> None:
    key1 = CustomKeyWithToPrimitives(value='a')
    key2 = CustomKeyWithToPrimitives(value='b')
    dict_value_object = CustomKeyWithToPrimitivesIntDict(value={key1: 1, key2: 2})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'custom-a': 1, 'custom-b': 2}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_non_base_model_having_to_primitives_as_value() -> None:
    dict_value_object = StrCustomValueDict(
        value={'a': CustomValueWithToPrimitives(data='x'), 'b': CustomValueWithToPrimitives(data='y')}
    )

    primitives = dict_value_object.to_primitives()

    assert primitives == {'a': 'custom-x', 'b': 'custom-y'}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_value_object_key_containing_enum() -> None:
    dict_value_object = StatusValueObjectIntDict(
        value={StatusValueObject(value=Status.ACTIVE): 1, StatusValueObject(value=Status.INACTIVE): 2}
    )

    primitives = dict_value_object.to_primitives()

    assert primitives == {'active': 1, 'inactive': 2}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_value_object_value_containing_enum() -> None:
    # Reuse Status enum with ValueObject inline
    status_vo1 = StatusValueObject(value=Status.ACTIVE)
    status_vo2 = StatusValueObject(value=Status.INACTIVE)
    dict_value_object = AnyValueDictValueObject(value={'task1': status_vo1, 'task2': status_vo2})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'task1': 'active', 'task2': 'inactive'}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_collection_keys() -> None:
    dict_value_object = AnyKeyDictValueObject(value={(1, 2): 10, (3, 4): 20})

    primitives = dict_value_object.to_primitives()

    assert primitives == {(1, 2): 10, (3, 4): 20}


@mark.unit_testing
def test_dict_value_object_to_primitives_with_custom_object_keys() -> None:
    key1 = CustomKey(name='alpha')
    key2 = CustomKey(name='beta')
    dict_value_object = CustomKeyIntDict(value={key1: 1, key2: 2})

    primitives = dict_value_object.to_primitives()

    assert primitives == {'CustomKey(alpha)': 1, 'CustomKey(beta)': 2}


@mark.unit_testing
def test_dict_value_object_inline_constructor_stores_items() -> None:
    value = DictValueObject[str, int](value={'quantity': 1})

    assert value.value == {'quantity': 1}


@mark.unit_testing
def test_dict_value_object_constructor_converts_primitive_and_preserves_typed_entries() -> None:
    typed_key = SimpleValueObject(value=2)
    typed_value = SimpleValueObject(value=20)

    value = DictValueObject[SimpleValueObject, SimpleValueObject](value={1: 10, typed_key: typed_value})

    assert value[1] == SimpleValueObject(value=10)
    assert value[2] is typed_value
    assert any(key is typed_key for key in value)


@mark.unit_testing
def test_dict_value_object_inline_constructor_supports_union_key_type() -> None:
    value = DictValueObject[int | str, int](value={1: 10, 'two': 20})

    assert value.value == {1: 10, 'two': 20}


@mark.unit_testing
def test_dict_value_object_inline_constructor_supports_union_value_type() -> None:
    value = DictValueObject[str, int | str](value={'one': 1, 'two': 'second'})

    assert value.value == {'one': 1, 'two': 'second'}


@mark.unit_testing
def test_dict_value_object_inline_constructor_reuses_runtime_class_for_equality() -> None:
    first = DictValueObject[str, int](value={'quantity': 1})
    second = DictValueObject[str, int](value={'quantity': 1})

    assert first == second


@mark.unit_testing
def test_dict_value_object_inline_from_primitives_converts_values() -> None:
    value = DictValueObject[str, SimpleValueObject].from_primitives(value={'quantity': 1})

    assert isinstance(value['quantity'], SimpleValueObject)
    assert value['quantity'].value == 1


@mark.unit_testing
def test_dict_value_object_inline_constructor_rejects_invalid_key_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        invalid_dict_value_object = cast(Any, DictValueObject)[1, int]
        invalid_dict_value_object(value={1: 1})


@mark.unit_testing
def test_dict_value_object_inline_constructor_rejects_invalid_value_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        invalid_dict_value_object = cast(Any, DictValueObject)[str, 1]
        invalid_dict_value_object(value={'quantity': 1})


@mark.unit_testing
def test_dict_value_object_inline_constructor_rejects_missing_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject must be parameterised, e\.g\. `class StrIntDict\(DictValueObject\[str, int\]\)`\.',
    ):
        cast(Any, DictValueObject)[str]


@mark.unit_testing
def test_dict_value_object_inline_constructor_rejects_extra_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject must be parameterised, e\.g\. `class StrIntDict\(DictValueObject\[str, int\]\)`\.',
    ):
        cast(Any, DictValueObject)[str, int, bool]


@mark.unit_testing
def test_dict_value_object_inline_constructor_rejects_invalid_key() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject\[str, int\] value <<<1>>> must be of type <<<str>>> type\. Got <<<int>>> type\.',
    ):
        DictValueObject[str, int](value=cast(Any, {1: 1}))


@mark.unit_testing
def test_dict_value_object_inline_constructor_rejects_invalid_value() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'DictValueObject\[str, int\] value <<<quantity>>> must be of type <<<int>>> type\. Got <<<str>>> type\.',
    ):
        DictValueObject[str, int](value=cast(Any, {'quantity': 'quantity'}))


@mark.unit_testing
def test_dict_value_object_inline_constructor_allows_any() -> None:
    key = object()
    payload = object()
    value = DictValueObject[Any, Any](value={key: payload})

    assert value.value == {key: payload}


@mark.unit_testing
def test_dict_value_object_delegates_invalid_type_argument_count_error() -> None:
    class CustomParameterDictValueObject(DictValueObject[str, int]):
        @classmethod
        @override
        def _raise_invalid_type_argument_count(cls) -> NoReturn:
            raise CustomDictTypeError('custom dictionary argument count')

    with assert_raises(
        expected_exception=CustomDictTypeError,
        match=r'custom dictionary argument count',
    ):
        cast(Any, CustomParameterDictValueObject)[str]


@mark.unit_testing
def test_dict_value_object_delegates_missing_parameterization_error() -> None:
    with assert_raises(
        expected_exception=CustomDictTypeError,
        match=r'custom missing dictionary parameterization',
    ):

        class InvalidDictValueObject(DictValueObject):  # type: ignore[ty:missing-type-argument]
            @classmethod
            @override
            def _raise_missing_type_arguments(cls) -> NoReturn:
                raise CustomDictTypeError('custom missing dictionary parameterization')


@mark.unit_testing
def test_dict_value_object_delegates_invalid_type_argument_error() -> None:
    class CustomTypeArgumentDictValueObject(DictValueObject[str, int]):
        @classmethod
        @override
        def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
            raise CustomDictTypeError(f'custom dictionary type argument: {value}')

    with assert_raises(
        expected_exception=CustomDictTypeError,
        match=r'custom dictionary type argument: 1',
    ):
        invalid_dict_value_object = cast(Any, CustomTypeArgumentDictValueObject)[str, 1]
        invalid_dict_value_object(value={'a': 1})


@mark.unit_testing
def test_dict_value_object_delegates_missing_key_error() -> None:
    class CustomKeyDictValueObject(DictValueObject[str, int]):
        @override
        def _raise_key_not_found(self, *, key: Any, error: KeyError) -> NoReturn:
            raise CustomDictTypeError(f'custom dictionary key: {key}')

    with assert_raises(
        expected_exception=CustomDictTypeError,
        match=r'custom dictionary key: missing',
    ):
        CustomKeyDictValueObject(value={'a': 1})['missing']
