from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

import typing
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Generic, TypeVar

from pytest import MonkeyPatch, mark, raises as assert_raises

from value_object_pattern import BaseModel, UnionValueObject, ValueObject
from value_object_pattern.models.collections import DictValueObject, ListValueObject
from value_object_pattern.models.primitive_conversion import from_primitive, to_primitive


class SelfToPrimitives:
    def to_primitives(self) -> SelfToPrimitives:
        return self

    @override
    def __str__(self) -> str:
        return 'self-to-primitives'


class SelfValueAttribute:
    def __init__(self) -> None:
        self.value = self

    @override
    def __str__(self) -> str:
        return 'self-value-attribute'


@mark.unit_testing
def test_to_primitive_returns_string_when_to_primitives_returns_self() -> None:
    assert to_primitive(value=SelfToPrimitives()) == 'self-to-primitives'


@mark.unit_testing
def test_to_primitive_returns_string_when_value_attribute_points_to_self() -> None:
    assert to_primitive(value=SelfValueAttribute()) == 'self-value-attribute'


@mark.unit_testing
def test_to_primitive_converts_set_values() -> None:
    assert to_primitive(value={1, 2, 3}) == {1, 2, 3}


@mark.unit_testing
def test_to_primitive_converts_frozenset_values() -> None:
    assert to_primitive(value=frozenset({1, 2, 3})) == frozenset({1, 2, 3})


class FakeTypeAlias:
    def __init__(self, value: Any) -> None:
        self.__value__ = value


class Number(ValueObject[int]):
    pass


class NumberList(ListValueObject[Number]):
    pass


T = TypeVar('T')


class GenericModel(BaseModel, Generic[T]):  # noqa: UP046
    def __init__(self, *, name: str, content: T) -> None:
        self.name = name
        self.content = content


class GenericModelContainer(BaseModel):
    def __init__(self, *, items: list[GenericModel[Any]] | None = None) -> None:
        self.items = items


class NumberMatrix(ListValueObject[list[Number]]):
    pass


class NestedNumberMap(DictValueObject[str, dict[str, Number]]):
    pass


class Status(Enum):
    ON = 'on'
    OFF = 'off'


class Tag(BaseModel):
    def __init__(self, name: str) -> None:
        self.name = name


class TagOrStatus(UnionValueObject[Tag | Status]):
    pass


class IntOrTagModel(BaseModel):
    def __init__(self, payload: int | Tag) -> None:
        self.payload = payload


class IntOrStrModel(BaseModel):
    def __init__(self, mode: int | str) -> None:
        self.mode = mode


class SecondaryStatus(Enum):
    UP = 'up'
    DOWN = 'down'


class ClassWithValueAttribute:
    _value: str

    def __init__(self, value: str) -> None:
        self._value = value

    @property
    def value(self) -> str:
        return self._value


class ClassWithStrictFromPrimitives:
    raw: dict[str, int]

    def __init__(self, raw: dict[str, int]) -> None:
        self.raw = raw

    @classmethod
    def from_primitives(cls, value: dict[str, int]) -> ClassWithStrictFromPrimitives:
        if 'ok' not in value:
            raise ValueError('Missing key "ok".')

        return cls(raw=value)


class ToPrimitivesInvalidPayload:
    def to_primitives(self) -> dict[str, int]:
        return {'bad': 1}


class LeafModel(BaseModel):
    def __init__(self, code: Number) -> None:
        self.code = code


class RootModel(BaseModel):
    def __init__(
        self,
        leaf: LeafModel,
        leaf_list: list[LeafModel],
        leaf_map: dict[str, LeafModel],
        nested_number_lists: list[NumberList],
    ) -> None:
        self.leaf = leaf
        self.leaf_list = leaf_list
        self.leaf_map = leaf_map
        self.nested_number_lists = nested_number_lists


class Depth3Level3(BaseModel):
    def __init__(self, code: Number) -> None:
        self.code = code


class Depth3Level2(BaseModel):
    def __init__(self, level3: Depth3Level3) -> None:
        self.level3 = level3


class Depth3Root(BaseModel):
    def __init__(self, level2: Depth3Level2) -> None:
        self.level2 = level2


class Depth4Level4(BaseModel):
    def __init__(self, code: Number) -> None:
        self.code = code


class Depth4Level3(BaseModel):
    def __init__(self, level4: Depth4Level4) -> None:
        self.level4 = level4


class Depth4Level2(BaseModel):
    def __init__(self, level3: Depth4Level3) -> None:
        self.level3 = level3


class Depth4Root(BaseModel):
    def __init__(self, level2: Depth4Level2) -> None:
        self.level2 = level2


@mark.unit_testing
def test_base_model_to_primitives_recursively_converts_nested_models_and_value_objects() -> None:
    model = RootModel(
        leaf=LeafModel(code=Number(value=1)),
        leaf_list=[LeafModel(code=Number(value=2)), LeafModel(code=Number(value=3))],
        leaf_map={'a': LeafModel(code=Number(value=4))},
        nested_number_lists=[
            NumberList(value=[Number(value=5), Number(value=6)]),
            NumberList(value=[Number(value=7)]),
        ],
    )

    assert model.to_primitives() == {
        'leaf': {'code': 1},
        'leaf_list': [{'code': 2}, {'code': 3}],
        'leaf_map': {'a': {'code': 4}},
        'nested_number_lists': [[5, 6], [7]],
    }


@mark.unit_testing
def test_base_model_from_primitives_recursively_converts_nested_models_and_value_objects() -> None:
    primitives = {
        'leaf': {'code': 1},
        'leaf_list': [{'code': 2}, {'code': 3}],
        'leaf_map': {'a': {'code': 4}},
        'nested_number_lists': [[5, 6], [7]],
    }

    model = RootModel.from_primitives(primitives=primitives)

    assert isinstance(model.leaf, LeafModel)
    assert isinstance(model.leaf.code, Number)
    assert [item.code.value for item in model.leaf_list] == [2, 3]
    assert isinstance(model.leaf_map['a'], LeafModel)
    assert isinstance(model.leaf_map['a'].code, Number)
    assert all(isinstance(item, NumberList) for item in model.nested_number_lists)
    assert [[number.value for number in number_list] for number_list in model.nested_number_lists] == [[5, 6], [7]]
    assert model.to_primitives() == primitives


@mark.unit_testing
def test_base_model_roundtrip_with_three_nested_levels() -> None:
    primitives = {'level2': {'level3': {'code': 31}}}

    model = Depth3Root.from_primitives(primitives=primitives)

    assert isinstance(model.level2, Depth3Level2)
    assert isinstance(model.level2.level3, Depth3Level3)
    assert isinstance(model.level2.level3.code, Number)
    assert model.level2.level3.code.value == 31
    assert model.to_primitives() == primitives


@mark.unit_testing
def test_base_model_roundtrip_with_four_nested_levels() -> None:
    primitives = {'level2': {'level3': {'level4': {'code': 41}}}}

    model = Depth4Root.from_primitives(primitives=primitives)

    assert isinstance(model.level2, Depth4Level2)
    assert isinstance(model.level2.level3, Depth4Level3)
    assert isinstance(model.level2.level3.level4, Depth4Level4)
    assert isinstance(model.level2.level3.level4.code, Number)
    assert model.level2.level3.level4.code.value == 41
    assert model.to_primitives() == primitives


@mark.unit_testing
def test_from_primitive_recursively_converts_nested_list_annotation() -> None:
    converted = from_primitive(value=[[1, 2], [3]], expected_type=list[list[Number]])

    assert all(isinstance(item, list) for item in converted)
    assert [[number.value for number in inner] for inner in converted] == [[1, 2], [3]]


@mark.unit_testing
def test_from_primitive_recursively_converts_nested_dict_annotation() -> None:
    converted = from_primitive(value={'group': {'a': 1, 'b': 2}}, expected_type=dict[str, dict[str, Number]])

    assert isinstance(converted['group']['a'], Number)
    assert {key: item.value for key, item in converted['group'].items()} == {'a': 1, 'b': 2}


@mark.unit_testing
def test_list_value_object_from_primitives_recursively_converts_nested_inner_types() -> None:
    matrix = NumberMatrix.from_primitives(value=[[1, 2], [3]])

    assert all(isinstance(number, Number) for row in matrix.value for number in row)
    assert matrix.to_primitives() == [[1, 2], [3]]


@mark.unit_testing
def test_dict_value_object_from_primitives_recursively_converts_nested_inner_types() -> None:
    mapping = NestedNumberMap.from_primitives(value={'group': {'a': 1, 'b': 2}})

    assert isinstance(mapping.value['group']['a'], Number)
    assert mapping.to_primitives() == {'group': {'a': 1, 'b': 2}}


@mark.unit_testing
def test_union_value_object_from_primitives_builds_base_model_candidate() -> None:
    union = TagOrStatus.from_primitives(value={'name': 'feature'})

    assert isinstance(union.value, Tag)
    assert union.value.name == 'feature'


@mark.unit_testing
def test_union_value_object_from_primitives_builds_enum_candidate() -> None:
    union = TagOrStatus.from_primitives(value='on')

    assert union.value is Status.ON


@mark.unit_testing
def test_from_primitive_union_tries_next_candidate_when_previous_candidate_does_not_match() -> None:
    converted = from_primitive(value={'name': 'feature'}, expected_type=int | Tag)

    assert isinstance(converted, Tag)
    assert converted.name == 'feature'


@mark.unit_testing
def test_base_model_from_primitives_converts_union_field_to_matching_candidate() -> None:
    model = IntOrTagModel.from_primitives(primitives={'payload': {'name': 'fix'}})

    assert isinstance(model.payload, Tag)
    assert model.payload.name == 'fix'


@mark.unit_testing
def test_base_model_from_primitives_raises_when_union_field_matches_no_candidate() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntOrStrModel parameter <<<mode>>> value <<<1\.5>>> must be of type <<<int \| str>>> type\. Got <<<float>>> type\.',  # noqa: E501
    ):
        IntOrStrModel.from_primitives(primitives={'mode': 1.5})


@mark.unit_testing
def test_from_primitive_union_returns_raw_value_when_all_candidates_fail() -> None:
    converted = from_primitive(value='invalid', expected_type=Status | SecondaryStatus)

    assert converted == 'invalid'


@mark.unit_testing
def test_from_primitive_returns_raw_value_for_unsupported_origin() -> None:
    converted = from_primitive(value='x', expected_type=type[int])

    assert converted == 'x'


@mark.unit_testing
def test_from_primitive_list_returns_raw_value_when_input_is_not_list() -> None:
    converted = from_primitive(value='x', expected_type=list[int])

    assert converted == 'x'


@mark.unit_testing
def test_from_primitive_tuple_returns_raw_value_when_input_is_not_sequence() -> None:
    converted = from_primitive(value='x', expected_type=tuple[int, ...])

    assert converted == 'x'


@mark.unit_testing
def test_from_primitive_tuple_handles_ellipsis_annotation() -> None:
    converted = from_primitive(value=[1, 2, 3], expected_type=tuple[int, ...])

    assert converted == (1, 2, 3)


@mark.unit_testing
def test_from_primitive_tuple_returns_sequence_when_length_mismatch() -> None:
    converted = from_primitive(value=[1, 2], expected_type=tuple[int, str, bool])

    assert converted == (1, 2)


@mark.unit_testing
def test_from_primitive_tuple_converts_fixed_length_tuple() -> None:
    converted = from_primitive(value=[1, 'x'], expected_type=tuple[int, str])

    assert converted == (1, 'x')


@mark.unit_testing
def test_from_primitive_set_converts_supported_sequence_inputs() -> None:
    converted = from_primitive(value=[1, 2, 2], expected_type=set[int])

    assert converted == {1, 2}


@mark.unit_testing
def test_from_primitive_set_returns_raw_value_for_unsupported_input_type() -> None:
    converted = from_primitive(value='not-a-sequence', expected_type=set[int])

    assert converted == 'not-a-sequence'


@mark.unit_testing
def test_from_primitive_frozenset_converts_supported_sequence_inputs() -> None:
    converted = from_primitive(value=[1, 2, 2], expected_type=frozenset[int])

    assert converted == frozenset({1, 2})


@mark.unit_testing
def test_from_primitive_frozenset_returns_raw_value_for_unsupported_input_type() -> None:
    converted = from_primitive(value='not-a-sequence', expected_type=frozenset[int])

    assert converted == 'not-a-sequence'


@mark.unit_testing
def test_from_primitive_dict_returns_raw_value_when_input_is_not_dict() -> None:
    converted = from_primitive(value=['not', 'a', 'dict'], expected_type=dict[str, int])

    assert converted == ['not', 'a', 'dict']


@mark.unit_testing
def test_from_primitive_type_none_branch_handles_none_and_non_none_values() -> None:
    assert from_primitive(value=None, expected_type=type(None)) is None
    assert from_primitive(value='x', expected_type=type(None)) == 'x'


@mark.unit_testing
def test_from_primitive_converts_iso_string_to_datetime() -> None:
    converted = from_primitive(value='2024-01-02T03:04:05+00:00', expected_type=datetime)

    assert converted == datetime(year=2024, month=1, day=2, hour=3, minute=4, second=5, tzinfo=UTC)


@mark.unit_testing
def test_from_primitive_keeps_existing_datetime_value() -> None:
    value = datetime(year=2024, month=1, day=2, hour=3, minute=4, second=5, tzinfo=UTC)

    assert from_primitive(value=value, expected_type=datetime) is value


@mark.unit_testing
def test_from_primitive_resolves_type_aliases(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(typing, 'TypeAliasType', FakeTypeAlias, raising=False)

    converted = from_primitive(value=[1, 2], expected_type=FakeTypeAlias(value=list[Number]))

    assert converted == [Number(value=1), Number(value=2)]


@mark.unit_testing
def test_from_primitive_non_class_expected_type_returns_raw_value() -> None:
    converted = from_primitive(value='x', expected_type='not-a-class')

    assert converted == 'x'


@mark.unit_testing
def test_from_primitive_class_with_value_attribute_handles_instance_and_raw_value() -> None:
    instance = ClassWithValueAttribute(value='ok')

    assert from_primitive(value=instance, expected_type=ClassWithValueAttribute) is instance
    converted = from_primitive(value='raw', expected_type=ClassWithValueAttribute)
    assert isinstance(converted, ClassWithValueAttribute)
    assert converted.value == 'raw'


@mark.unit_testing
def test_from_primitive_enum_branch_returns_existing_member() -> None:
    assert from_primitive(value=Status.ON, expected_type=Status) is Status.ON


@mark.unit_testing
def test_from_primitive_value_object_branch_returns_existing_instance() -> None:
    number = Number(value=7)

    assert from_primitive(value=number, expected_type=Number) is number


@mark.unit_testing
def test_from_primitive_to_primitives_fallback_returns_raw_value_when_conversion_fails() -> None:
    source = ToPrimitivesInvalidPayload()

    assert from_primitive(value=source, expected_type=ClassWithStrictFromPrimitives) is source


class ClassWithValueAttributeChild(ClassWithValueAttribute):
    pass


class BaseEnumWithoutMembers(Enum):
    pass


class ChildEnum(BaseEnumWithoutMembers):
    ACTIVE = 'active'


class EvenNumber(Number):
    pass


class ClassWithStrictFromPrimitivesChild(ClassWithStrictFromPrimitives):
    pass


@mark.unit_testing
def test_from_primitive_returns_subclass_instance_of_value_attribute_class() -> None:
    value = ClassWithValueAttributeChild(value='a')

    assert from_primitive(value=value, expected_type=ClassWithValueAttribute) is value


@mark.unit_testing
def test_from_primitive_returns_subclass_member_of_enum_class() -> None:
    assert from_primitive(value=ChildEnum.ACTIVE, expected_type=BaseEnumWithoutMembers) is ChildEnum.ACTIVE


@mark.unit_testing
def test_from_primitive_returns_subclass_instance_of_value_object_class() -> None:
    value = EvenNumber(value=2)

    assert from_primitive(value=value, expected_type=Number) is value


@mark.unit_testing
def test_from_primitive_returns_subclass_instance_of_from_primitives_class() -> None:
    value = ClassWithStrictFromPrimitivesChild(raw={'ok': 1})

    assert from_primitive(value=value, expected_type=ClassWithStrictFromPrimitives) is value


@mark.unit_testing
def test_from_primitive_converts_dictionary_to_parameterized_generic_model() -> None:
    converted = from_primitive(value={'name': 'a', 'content': 1}, expected_type=GenericModel[int])

    assert converted == GenericModel(name='a', content=1)


@mark.unit_testing
def test_from_primitive_returns_existing_parameterized_generic_model_instance() -> None:
    value = GenericModel(name='a', content=1)

    assert from_primitive(value=value, expected_type=GenericModel[int]) is value


@mark.unit_testing
def test_from_primitive_returns_raw_value_when_parameterized_generic_model_does_not_accept_it() -> None:
    assert from_primitive(value=3, expected_type=GenericModel[int]) == 3


@mark.unit_testing
def test_base_model_round_trips_optional_list_of_parameterized_generic_models() -> None:
    container = GenericModelContainer(items=[GenericModel(name='a', content=1), GenericModel(name='b', content='x')])

    assert GenericModelContainer.from_primitives(primitives=container.to_primitives()) == container


@mark.unit_testing
def test_from_primitive_returns_raw_value_for_parameterized_value_object() -> None:
    assert from_primitive(value=1, expected_type=ValueObject[int]) == 1
