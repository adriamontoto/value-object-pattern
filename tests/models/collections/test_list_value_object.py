from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from enum import Enum
from typing import Any, ForwardRef, NoReturn, TypeVar, cast

from object_mother_pattern import IntegerMother
from object_mother_pattern.models import BaseMother
from pytest import mark, raises as assert_raises

from value_object_pattern import BaseModel, ValueObject
from value_object_pattern.models.collections import ListValueObject


class IntListValueObject(ListValueObject[int]):
    pass


class CustomListTypeError(TypeError):
    pass


class CustomErrorListValueObject(ListValueObject[int]):
    @override
    def _raise_value_is_not_list(self, value: Any) -> NoReturn:
        raise CustomListTypeError(value)


class Age(ValueObject[int]):
    pass


class AgeListValueObject(ListValueObject[Age]):
    pass


class IntStrListValueObject(ListValueObject[int | str]):
    pass


class AnyOrIntListValueObject(ListValueObject[int | Any]):
    pass


class ObjOrIntListValueObject(ListValueObject[int | object]):
    pass


class Tag(BaseModel):
    def __init__(self, name: str) -> None:
        self.name = name


class TagListValueObject(ListValueObject[Tag]):
    pass


class TagStatus(Enum):
    OPEN = 'open'
    CLOSED = 'closed'


class TagOrStatusListValueObject(ListValueObject[Tag | TagStatus]):
    pass


class AnyListValueObject(ListValueObject[Any]):
    pass


class Color(Enum):
    RED = 'red'
    BLUE = 'blue'


class Holder:
    def __init__(self, value: Enum) -> None:
        self.value = value


class PlainObject:
    @override
    def __str__(self) -> str:
        return 'PlainObjectStr'

    @override
    def __repr__(self) -> str:
        return 'PlainObjectRepr'


class CustomObj:
    @override
    def __repr__(self) -> str:
        return 'custom-object'


class CustomObjectList(ListValueObject[CustomObj]):
    pass


class NestedListValueObject(ListValueObject[list[int]]):
    pass


class MixedValueObjectList(ListValueObject[int | Age | Tag]):
    pass


class NoneableListValueObject(ListValueObject[int | None]):
    pass


class BytesListValueObject(ListValueObject[bytes]):
    pass


class EnumList(ListValueObject[Color]):
    pass


class BoolListValueObject(ListValueObject[bool]):
    pass


class FloatListValueObject(ListValueObject[float]):
    pass


class StrListValueObject(ListValueObject[str]):
    pass


@mark.unit_testing
def test_list_value_object_contains_existing_item() -> None:
    values = [IntegerMother.create()]

    assert values[0] in IntListValueObject(value=values)


@mark.unit_testing
def test_list_value_object_contains_converts_primitive_item() -> None:
    sequence = AgeListValueObject(value=[Age(value=10)])

    assert 10 in sequence


@mark.unit_testing
def test_list_value_object_getitem_returns_item_for_index() -> None:
    sequence = IntListValueObject(value=[1, 2, 3])

    assert sequence[1] == 2


@mark.unit_testing
def test_list_value_object_getitem_returns_items_for_slice() -> None:
    sequence = IntListValueObject(value=[1, 2, 3])

    assert sequence[1:] == [2, 3]


@mark.unit_testing
def test_list_value_object_value_is_defensively_copied() -> None:
    values = [1, 2]
    sequence = IntListValueObject(value=values)
    values.append(3)
    exposed_values = sequence.value
    exposed_values.append(4)

    assert sequence.value == [1, 2]
    assert sequence.value is not values
    assert exposed_values is not sequence.value


@mark.unit_testing
def test_list_value_object_count_converts_primitive_item() -> None:
    sequence = AgeListValueObject(value=[Age(value=10), Age(value=20), Age(value=10)])

    assert sequence.count(10) == 2


@mark.unit_testing
def test_list_value_object_index_converts_primitive_item() -> None:
    sequence = AgeListValueObject(value=[Age(value=10), Age(value=20), Age(value=10)])

    assert sequence.index(10) == 0


@mark.unit_testing
def test_list_value_object_index_honors_start_and_stop() -> None:
    sequence = IntListValueObject(value=[1, 2, 1, 3])

    assert sequence.index(1, start=1, stop=3) == 2


@mark.unit_testing
def test_list_value_object_iter_returns_items() -> None:
    values = [IntegerMother.create(), IntegerMother.create()]

    assert list(IntListValueObject(value=values)) == values


@mark.unit_testing
def test_list_value_object_len_counts_items() -> None:
    values = [IntegerMother.create(), IntegerMother.create(), IntegerMother.create()]

    assert len(IntListValueObject(value=values)) == 3


@mark.unit_testing
def test_list_value_object_reversed_returns_reversed_items() -> None:
    values = [1, 2, 3]

    assert list(reversed(IntListValueObject(value=values))) == [3, 2, 1]


@mark.unit_testing
def test_list_value_object_str_matches_underlying_list() -> None:
    values = [1, 2, 3]

    assert str(IntListValueObject(value=values)) == str(values)


@mark.unit_testing
def test_list_value_object_repr_matches_underlying_list() -> None:
    values = [1, 2]

    assert repr(IntListValueObject(value=values)) == repr(values)


@mark.unit_testing
def test_list_value_object_is_empty_returns_true_for_empty_list() -> None:
    assert IntListValueObject(value=[]).is_empty()


@mark.unit_testing
def test_list_value_object_is_empty_returns_false_for_non_empty_list() -> None:
    assert not IntListValueObject(value=[IntegerMother.create(value=1)]).is_empty()


@mark.unit_testing
def test_list_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject must be parameterized, e\.g\. "class InIntListValueObject\(ListValueObject\[int\]\)".',
    ):

        class _InvalidListValueObject(ListValueObject):  # type: ignore[ty:missing-type-argument]  # pragma: no cover
            pass


@mark.unit_testing
def test_list_value_object_requires_type_argument_to_be_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):

        class _InvalidTypeListValueObject(ListValueObject[1]):  # type: ignore[ty:invalid-type-form]  # pragma: no cover
            pass


@mark.unit_testing
def test_list_value_object_allows_typevar_parameterization() -> None:
    TItem = TypeVar('TItem')

    class _GenericListValueObject(ListValueObject[TItem]):  # pragma: no cover
        pass

    assert getattr(_GenericListValueObject, '_type') is TItem  # noqa: B009


@mark.unit_testing
def test_list_value_object_raises_type_error_when_value_is_not_list() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<\(1,\)>>> must be a list\. Got <<<tuple>>> type\.',
    ):
        IntListValueObject(value=cast(Any, (1,)))


@mark.unit_testing
def test_list_value_object_raises_type_error_when_item_has_wrong_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<wrong>>> must be of type <<<int>>> type\. Got <<<str>>> type\.',
    ):
        IntListValueObject(value=[1, 'wrong'])


@mark.unit_testing
def test_list_value_object_repr_cover_all_item_kinds() -> None:
    sequence = AnyListValueObject(
        value=[
            Tag(name='bug'),
            Color.RED,
            Age(value=42),
            Holder(value=Color.BLUE),
            'x',
            (1, 2),
            PlainObject(),
        ]
    )

    assert repr(sequence) == str(["Tag(name='bug')", 'red', '42', "'blue'", 'x', '(1, 2)', 'PlainObjectRepr'])


@mark.unit_testing
def test_list_value_object_str_cover_all_item_kinds() -> None:
    sequence = AnyListValueObject(
        value=[
            Tag(name='bug'),
            Color.RED,
            Age(value=42),
            Holder(value=Color.BLUE),
            'x',
            (1, 2),
            PlainObject(),
        ]
    )

    assert str(sequence) == str(['Tag(name=bug)', 'red', '42', 'blue', 'x', '(1, 2)', 'PlainObjectStr'])


@mark.unit_testing
def test_list_value_object_accepts_union_type() -> None:
    sequence = IntStrListValueObject(value=[1, 'a', 2])

    assert list(sequence) == [1, 'a', 2]


@mark.unit_testing
def test_list_value_object_union_add_and_extend_updates_values() -> None:
    sequence = IntStrListValueObject(value=[1])

    updated = sequence.add(item='a').extend(items=[2, 'b'])

    assert updated.value == [1, 'a', 2, 'b']


@mark.unit_testing
def test_list_value_object_union_add_and_extend_preserves_original_value() -> None:
    sequence = IntStrListValueObject(value=[1])
    sequence.add(item='a').extend(items=[2])

    assert sequence.value == [1]


@mark.unit_testing
def test_list_value_object_union_rejects_out_of_union_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<1\.5>>> must be of type <<<int \| str>>> type\. Got <<<float>>> type\.',
    ):
        IntStrListValueObject(value=[1, 1.5])


@mark.unit_testing
def test_list_value_object_union_rejects_bool_when_union_contains_int() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<True>>> must be of type <<<int \| str>>> type\. Got <<<bool>>> type\.',
    ):
        IntStrListValueObject(value=[1, True])


@mark.unit_testing
def test_list_value_object_union_with_any_allows_anything() -> None:
    value = BaseMother.invalid_type(remove_types=(int, bool))
    instance = AnyOrIntListValueObject(value=[value, 1])

    assert value in instance


@mark.unit_testing
def test_list_value_object_add_with_union_returns_unmatched_value_unchanged() -> None:
    value = BaseMother.invalid_type(remove_types=(int, bool))
    sequence = ObjOrIntListValueObject(value=[1])

    assert sequence.add(item=value).value[-1] is value


@mark.unit_testing
def test_list_value_object_from_primitives_converts_union_items_to_matching_candidates() -> None:
    sequence = TagOrStatusListValueObject.from_primitives(value=[{'name': 'feature'}, 'open'])

    assert isinstance(sequence.value[0], Tag)
    assert sequence.value[0].name == 'feature'
    assert sequence.value[1] is TagStatus.OPEN


@mark.unit_testing
def test_list_value_object_type_label_formats_union_with_any() -> None:
    label = AnyOrIntListValueObject(value=[1])._type_label()

    assert label == 'int | Any'


@mark.unit_testing
def test_list_value_object_format_single_type_handles_forward_ref() -> None:
    assert AnyListValueObject._format_single_type(type=ForwardRef('SomeType')) == "ForwardRef('SomeType')"


@mark.unit_testing
def test_list_value_object_add_appends_item_to_new_instance_value() -> None:
    updated_sequence = IntListValueObject(value=[1, 2]).add(item=3)

    assert updated_sequence.value == [1, 2, 3]


@mark.unit_testing
def test_list_value_object_add_does_not_mutate_original_value() -> None:
    sequence = IntListValueObject(value=[1, 2])
    sequence.add(item=3)

    assert sequence.value == [1, 2]


@mark.unit_testing
def test_list_value_object_add_returns_different_instance() -> None:
    sequence = IntListValueObject(value=[1, 2])

    assert sequence.add(item=3) is not sequence


@mark.unit_testing
def test_list_value_object_add_converts_value_object_values() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])

    assert [age.value for age in age_list.add(item=20)] == [10, 20]


@mark.unit_testing
def test_list_value_object_add_with_primitive_preserves_original_value() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])
    age_list.add(item=20)

    assert [age.value for age in age_list] == [10]


@mark.unit_testing
def test_list_value_object_add_raises_type_error_on_wrong_item_type() -> None:
    sequence = IntListValueObject(value=[1])

    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<1\.5>>> must be of type <<<int>>> type\. Got <<<float>>> type\.',
    ):
        sequence.add(item=1.5)


@mark.unit_testing
def test_list_value_object_add_with_any_type_adds_value() -> None:
    updated_sequence = AnyListValueObject(value=[]).add(item={'k': 1})

    assert updated_sequence.value == [{'k': 1}]


@mark.unit_testing
def test_list_value_object_add_with_any_type_preserves_original_value() -> None:
    sequence = AnyListValueObject(value=[])
    sequence.add(item={'k': 1})

    assert sequence.value == []


@mark.unit_testing
def test_list_value_object_extend_appends_items() -> None:
    extended_sequence = IntListValueObject(value=[1]).extend(items=[2, 3])

    assert extended_sequence.value == [1, 2, 3]


@mark.unit_testing
def test_list_value_object_extend_does_not_mutate_original_value() -> None:
    sequence = IntListValueObject(value=[1])
    sequence.extend(items=[2, 3])

    assert sequence.value == [1]


@mark.unit_testing
def test_list_value_object_extend_returns_new_instance() -> None:
    sequence = IntListValueObject(value=[1])

    assert sequence.extend(items=[2]) is not sequence


@mark.unit_testing
def test_list_value_object_extend_converts_value_object_values() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])

    assert [age.value for age in age_list.extend(items=[20, 30])] == [10, 20, 30]


@mark.unit_testing
def test_list_value_object_extend_with_primitives_preserves_original_value() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])
    age_list.extend(items=[20, 30])

    assert [age.value for age in age_list] == [10]


@mark.unit_testing
def test_list_value_object_extend_with_primitives_returns_new_instance() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])

    assert age_list.extend(items=[20]) is not age_list


@mark.unit_testing
def test_list_value_object_extend_converts_base_model_values() -> None:
    tag_list = TagListValueObject(value=[Tag(name='feature')])

    assert [tag.name for tag in tag_list.extend(items=[{'name': 'bug'}, {'name': 'chore'}])] == [
        'feature',
        'bug',
        'chore',
    ]


@mark.unit_testing
def test_list_value_object_extend_with_base_model_primitives_preserves_original() -> None:
    tag_list = TagListValueObject(value=[Tag(name='feature')])
    tag_list.extend(items=[{'name': 'bug'}])

    assert [tag.name for tag in tag_list] == ['feature']


@mark.unit_testing
def test_list_value_object_extend_with_base_model_primitives_returns_new_instance() -> None:
    tag_list = TagListValueObject(value=[Tag(name='feature')])

    assert tag_list.extend(items=[{'name': 'bug'}]) is not tag_list


@mark.unit_testing
def test_list_value_object_extend_raises_type_error_on_wrong_item_type() -> None:
    sequence = IntListValueObject(value=[1])

    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<1\.5>>> must be of type <<<int>>> type\. Got <<<float>>> type\.',
    ):
        sequence.extend(items=[2, 1.5])


@mark.unit_testing
def test_list_value_object_insert_converts_item_and_preserves_original() -> None:
    sequence = AgeListValueObject(value=[Age(value=10), Age(value=30)])

    updated_sequence = sequence.insert(1, 20)

    assert [age.value for age in updated_sequence] == [10, 20, 30]
    assert [age.value for age in sequence] == [10, 30]


@mark.unit_testing
def test_list_value_object_replace_converts_item_and_preserves_original() -> None:
    sequence = AgeListValueObject(value=[Age(value=10), Age(value=20)])

    updated_sequence = sequence.replace(1, 30)

    assert [age.value for age in updated_sequence] == [10, 30]
    assert [age.value for age in sequence] == [10, 20]


@mark.unit_testing
def test_list_value_object_remove_at_removes_index_and_preserves_original() -> None:
    sequence = IntListValueObject(value=[1, 2, 3])

    updated_sequence = sequence.remove_at(1)

    assert updated_sequence.value == [1, 3]
    assert sequence.value == [1, 2, 3]


@mark.unit_testing
def test_list_value_object_delete_removes_first_occurrence() -> None:
    updated_sequence = IntListValueObject(value=[1, 2, 2, 3]).delete(item=2)

    assert updated_sequence.value == [1, 2, 3]


@mark.unit_testing
def test_list_value_object_delete_does_not_mutate_original_value() -> None:
    sequence = IntListValueObject(value=[1, 2, 2, 3])
    sequence.delete(item=2)

    assert sequence.value == [1, 2, 2, 3]


@mark.unit_testing
def test_list_value_object_delete_raises_when_item_missing() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ListValueObject item <<<3>>> not found in the list when attempting to delete it\.',
    ):
        IntListValueObject(value=[1, 2]).delete(item=3)


@mark.unit_testing
def test_list_value_object_delete_converts_primitive_item() -> None:
    age_list = AgeListValueObject(value=[Age(value=10), Age(value=20), Age(value=10)])

    assert [age.value for age in age_list.delete(item=10)] == [20, 10]


@mark.unit_testing
def test_list_value_object_delete_with_primitive_preserves_original_value() -> None:
    age_list = AgeListValueObject(value=[Age(value=10), Age(value=20), Age(value=10)])
    age_list.delete(item=10)

    assert [age.value for age in age_list] == [10, 20, 10]


@mark.unit_testing
def test_list_value_object_delete_with_primitive_returns_new_instance() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])

    assert age_list.delete(item=10) is not age_list


@mark.unit_testing
def test_list_value_object_delete_with_primitive_raises_when_item_missing() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ListValueObject item <<<20>>> not found in the list when attempting to delete it\.',
    ):
        AgeListValueObject(value=[Age(value=10)]).delete(item=20)


@mark.unit_testing
def test_list_value_object_delete_all_removes_all_occurrences() -> None:
    updated_sequence = IntListValueObject(value=[1, 2, 3, 2, 4]).delete_all(items=[2, 4])

    assert updated_sequence.value == [1, 3]


@mark.unit_testing
def test_list_value_object_delete_all_preserves_original_value() -> None:
    sequence = IntListValueObject(value=[1, 2, 3, 2, 4])
    sequence.delete_all(items=[2])

    assert sequence.value == [1, 2, 3, 2, 4]


@mark.unit_testing
def test_list_value_object_delete_all_raises_when_missing_items() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ListValueObject item <<<3>>> not found in the list when attempting to delete it\.',
    ):
        IntListValueObject(value=[1, 2]).delete_all(items=[1, 3])


@mark.unit_testing
def test_list_value_object_delete_all_converts_primitive_items() -> None:
    updated_age_list = AgeListValueObject(
        value=[
            Age(value=10),
            Age(value=20),
            Age(value=30),
            Age(value=20),
            Age(value=40),
        ]
    ).delete_all(items=[20, 30])

    assert [age.value for age in updated_age_list] == [10, 40]


@mark.unit_testing
def test_list_value_object_delete_all_with_primitives_preserves_original_values() -> None:
    age_list = AgeListValueObject(
        value=[
            Age(value=10),
            Age(value=20),
            Age(value=30),
            Age(value=20),
            Age(value=40),
        ]
    )
    age_list.delete_all(items=[20])

    assert [age.value for age in age_list] == [10, 20, 30, 20, 40]


@mark.unit_testing
def test_list_value_object_delete_all_with_primitives_returns_new_instance() -> None:
    age_list = AgeListValueObject(value=[Age(value=10)])

    assert age_list.delete_all(items=[10]) is not age_list


@mark.unit_testing
def test_list_value_object_delete_all_with_primitives_raises_when_missing_items() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ListValueObject item <<<20>>> not found in the list when attempting to delete it\.',
    ):
        AgeListValueObject(value=[Age(value=10)]).delete_all(items=[10, 20])


@mark.unit_testing
def test_list_value_object_from_primitives_builds_value_object_list() -> None:
    age_list = AgeListValueObject.from_primitives(value=[10, 20])

    assert [age.value for age in age_list] == [10, 20]


@mark.unit_testing
def test_list_value_object_from_primitives_rejects_non_list() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject value <<<invalid>>> must be a list\. Got <<<str>>> type\.',
    ):
        IntListValueObject.from_primitives(value=cast(Any, 'invalid'))


@mark.unit_testing
def test_list_value_object_from_primitives_delegates_to_custom_error_hook() -> None:
    with assert_raises(
        expected_exception=CustomListTypeError,
        match=r'invalid',
    ):
        CustomErrorListValueObject.from_primitives(value=cast(Any, 'invalid'))


@mark.unit_testing
def test_list_value_object_from_primitives_creates_value_object_instances() -> None:
    age_list = AgeListValueObject.from_primitives(value=[10, 20])

    assert all(isinstance(age, Age) for age in age_list)


@mark.unit_testing
def test_list_value_object_from_primitives_builds_base_model_list() -> None:
    tag_list = TagListValueObject.from_primitives(value=[{'name': 'feature'}, {'name': 'bug'}])

    assert [tag.name for tag in tag_list] == ['feature', 'bug']


@mark.unit_testing
def test_list_value_object_from_primitives_creates_base_model_instances() -> None:
    tag_list = TagListValueObject.from_primitives(value=[{'name': 'feature'}])

    assert all(isinstance(tag, Tag) for tag in tag_list)


@mark.unit_testing
def test_list_value_object_from_primitives_with_any_type_returns_values_unchanged() -> None:
    values = [1, 'a', {True: 2}]

    assert AnyListValueObject.from_primitives(value=values).value == values


@mark.unit_testing
def test_list_value_object_to_primitives_with_primitive_types() -> None:
    list_vo = IntListValueObject(value=[1, 2, 3, 4, 5])

    primitives = list_vo.to_primitives()

    assert primitives == [1, 2, 3, 4, 5]
    assert isinstance(primitives, list)


@mark.unit_testing
def test_list_value_object_to_primitives_with_value_objects() -> None:
    list_vo = AgeListValueObject(value=[Age(value=10), Age(value=20), Age(value=30)])

    primitives = list_vo.to_primitives()

    assert primitives == [10, 20, 30]


@mark.unit_testing
def test_list_value_object_to_primitives_with_base_models() -> None:
    list_vo = TagListValueObject(value=[Tag(name='feature'), Tag(name='bugfix'), Tag(name='hotfix')])

    primitives = list_vo.to_primitives()

    assert primitives == [{'name': 'feature'}, {'name': 'bugfix'}, {'name': 'hotfix'}]


@mark.unit_testing
def test_list_value_object_to_primitives_with_custom_objects() -> None:
    list_vo = CustomObjectList(value=[CustomObj(), CustomObj()])

    primitives = list_vo.to_primitives()

    assert primitives == ['custom-object', 'custom-object']


@mark.unit_testing
def test_list_value_object_to_primitives_with_nested_collections() -> None:
    list_vo = NestedListValueObject(value=[[1, 2], [3, 4], [5, 6]])

    primitives = list_vo.to_primitives()

    assert primitives == [[1, 2], [3, 4], [5, 6]]


@mark.unit_testing
def test_list_value_object_to_primitives_recursively_converts_nested_value_objects_in_collections() -> None:
    list_vo = AnyListValueObject(value=[[Age(value=1), Age(value=2)], {'age': Age(value=3)}])

    assert list_vo.to_primitives() == [[1, 2], {'age': 3}]


@mark.unit_testing
def test_list_value_object_to_primitives_with_mixed_types() -> None:
    list_vo = MixedValueObjectList(value=[1, Age(value=2), Tag(name='test')])

    primitives = list_vo.to_primitives()

    assert primitives == [1, 2, {'name': 'test'}]


@mark.unit_testing
def test_list_value_object_to_primitives_with_empty_list() -> None:
    list_vo = IntListValueObject(value=[])

    primitives = list_vo.to_primitives()

    assert primitives == []
    assert isinstance(primitives, list)


@mark.unit_testing
def test_list_value_object_to_primitives_with_none_values() -> None:
    list_vo = NoneableListValueObject(value=[1, None, 3, None, 5])

    primitives = list_vo.to_primitives()

    assert primitives == [1, None, 3, None, 5]


@mark.unit_testing
def test_list_value_object_to_primitives_with_bytes() -> None:
    list_vo = BytesListValueObject(value=[b'hello', b'world'])

    primitives = list_vo.to_primitives()

    assert primitives == [b'hello', b'world']


@mark.unit_testing
def test_list_value_object_to_primitives_preserves_order() -> None:
    list_vo = IntListValueObject(value=[5, 3, 1, 4, 2])

    primitives = list_vo.to_primitives()

    assert primitives == [5, 3, 1, 4, 2]


@mark.unit_testing
def test_list_value_object_to_primitives_with_enums() -> None:
    list_vo = EnumList(value=[Color.RED, Color.BLUE, Color.RED])

    primitives = list_vo.to_primitives()

    assert primitives == ['red', 'blue', 'red']


@mark.unit_testing
def test_list_value_object_to_primitives_with_booleans() -> None:
    list_vo = BoolListValueObject(value=[True, False, True, True, False])

    primitives = list_vo.to_primitives()

    assert primitives == [True, False, True, True, False]


@mark.unit_testing
def test_list_value_object_to_primitives_with_floats() -> None:
    list_vo = FloatListValueObject(value=[1.1, 2.2, 3.3, 4.4])

    primitives = list_vo.to_primitives()

    assert primitives == [1.1, 2.2, 3.3, 4.4]


@mark.unit_testing
def test_list_value_object_to_primitives_with_strings() -> None:
    list_vo = StrListValueObject(value=['hello', 'world', 'test'])

    primitives = list_vo.to_primitives()

    assert primitives == ['hello', 'world', 'test']


@mark.unit_testing
def test_list_value_object_inline_constructor_stores_items() -> None:
    value = ListValueObject[int](value=[1, 2])

    assert value.value == [1, 2]


@mark.unit_testing
def test_list_value_object_constructor_converts_primitive_and_preserves_typed_items() -> None:
    typed_age = Age(value=20)

    value = ListValueObject[Age](value=[10, typed_age])

    assert value.value == [Age(value=10), typed_age]
    assert value[1] is typed_age


@mark.unit_testing
def test_list_value_object_inline_constructor_supports_union_item_type() -> None:
    value = ListValueObject[int | str](value=[1, 'name'])

    assert value.value == [1, 'name']


@mark.unit_testing
def test_list_value_object_inline_constructor_reuses_runtime_class_for_equality() -> None:
    first = ListValueObject[int](value=[1])
    second = ListValueObject[int](value=[1])

    assert first == second


@mark.unit_testing
def test_list_value_object_inline_from_primitives_converts_items() -> None:
    value = ListValueObject[Age].from_primitives(value=[1, 2])

    assert [item.value for item in value] == [1, 2]
    assert all(isinstance(item, Age) for item in value)


@mark.unit_testing
def test_list_value_object_inline_add_converts_primitive_item() -> None:
    value = ListValueObject[Age].from_primitives(value=[1])
    updated = value.add(item=2)

    assert [item.value for item in updated] == [1, 2]
    assert [item.value for item in value] == [1]


@mark.unit_testing
def test_list_value_object_inline_constructor_rejects_invalid_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        invalid_list_value_object = cast(Any, ListValueObject)[1]
        invalid_list_value_object(value=[1])


@mark.unit_testing
def test_list_value_object_inline_constructor_rejects_invalid_value() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ListValueObject\[int\] value <<<name>>> must be of type <<<int>>> type\. Got <<<str>>> type\.',
    ):
        ListValueObject[int](value=cast(Any, ['name']))


@mark.unit_testing
def test_list_value_object_inline_constructor_allows_any() -> None:
    payload = object()
    value = ListValueObject[Any](value=[payload])

    assert value.value == [payload]


@mark.unit_testing
def test_list_value_object_delegates_missing_parameterization_error() -> None:
    with assert_raises(
        expected_exception=CustomListTypeError,
        match=r'custom missing list parameterization',
    ):

        class InvalidListValueObject(ListValueObject):  # type: ignore[ty:missing-type-argument]
            @classmethod
            @override
            def _raise_missing_type_arguments(cls) -> NoReturn:
                raise CustomListTypeError('custom missing list parameterization')


@mark.unit_testing
def test_list_value_object_delegates_invalid_type_argument_error() -> None:
    class CustomTypeArgumentListValueObject(ListValueObject[int]):
        @classmethod
        @override
        def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
            raise CustomListTypeError(f'custom list type argument: {value}')

    with assert_raises(
        expected_exception=CustomListTypeError,
        match=r'custom list type argument: 1',
    ):
        invalid_list_value_object = cast(Any, CustomTypeArgumentListValueObject)[1]
        invalid_list_value_object(value=[1])


@mark.unit_testing
def test_list_value_object_delegates_index_error() -> None:
    class CustomIndexListValueObject(ListValueObject[int]):
        @override
        def _raise_index_error(self, *, index: int | slice, error: IndexError) -> NoReturn:
            raise CustomListTypeError(f'custom list index: {index}')

    with assert_raises(
        expected_exception=CustomListTypeError,
        match=r'custom list index: 5',
    ):
        CustomIndexListValueObject(value=[1])[5]


@mark.unit_testing
def test_list_value_object_delegates_missing_index_item_error() -> None:
    class CustomIndexListValueObject(ListValueObject[int]):
        @override
        def _raise_value_not_found_when_indexing(self, *, value: Any, error: ValueError) -> NoReturn:
            raise CustomListTypeError(f'custom list index item: {value}')

    with assert_raises(
        expected_exception=CustomListTypeError,
        match=r'custom list index item: 2',
    ):
        CustomIndexListValueObject(value=[1]).index(2)


@mark.unit_testing
def test_list_value_object_getitem_raises_complete_index_error() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'list index out of range',
    ):
        ListValueObject[int](value=[1])[5]


@mark.unit_testing
def test_list_value_object_replace_raises_complete_index_error() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'list assignment index out of range',
    ):
        ListValueObject[int](value=[1]).replace(5, 2)


@mark.unit_testing
def test_list_value_object_remove_at_raises_complete_index_error() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'list assignment index out of range',
    ):
        ListValueObject[int](value=[1]).remove_at(5)


@mark.unit_testing
def test_list_value_object_index_raises_complete_value_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'(?:2 is not in list|list\.index\(x\): x not in list)',
    ):
        ListValueObject[int](value=[1]).index(2)


@mark.unit_testing
def test_list_value_object_hashes_by_contents() -> None:
    first = IntListValueObject(value=[1, 2])
    second = IntListValueObject(value=[1, 2])

    assert hash(first) == hash(second)
    assert hash(first) == hash((1, 2))


@mark.unit_testing
def test_list_value_object_hash_rejects_cyclic_items() -> None:
    cyclic: list[Any] = [1]
    cyclic.append(cyclic)
    value = ListValueObject[Any](value=cyclic)

    with assert_raises(
        expected_exception=TypeError,
        match=r'Cannot hash cyclic collections\.',
    ):
        hash(value)
