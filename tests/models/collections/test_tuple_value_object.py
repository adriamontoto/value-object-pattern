from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, Generic, NoReturn, TypeVar, cast

from pytest import mark, raises as assert_raises

from value_object_pattern import ValueObject
from value_object_pattern.models.collections import TupleValueObject


class Age(ValueObject[int]):
    pass


class IntegerTuple(TupleValueObject[int]):
    pass


class AgeTuple(TupleValueObject[Age]):
    pass


class CustomTupleError(Exception):
    pass


@mark.unit_testing
def test_tuple_value_object_accepts_tuple() -> None:
    value = IntegerTuple(value=(1, 2))

    assert value.value == (1, 2)
    assert type(value.value) is tuple


@mark.unit_testing
def test_tuple_value_object_rejects_list_outer_type() -> None:
    invalid: Any = [1, 2]

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerTuple value <<<\[1, 2\]>>> must be a tuple\. Got <<<list>>> type\.',
    ):
        IntegerTuple(value=invalid)


@mark.unit_testing
def test_tuple_value_object_rejects_range_outer_type() -> None:
    invalid: Any = range(1, 3)

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerTuple value <<<range\(1, 3\)>>> must be a tuple\. Got <<<range>>> type\.',
    ):
        IntegerTuple(value=invalid)


@mark.unit_testing
def test_tuple_value_object_preserves_outer_type_error_hook() -> None:
    class CustomOuterTuple(TupleValueObject[int]):
        @override
        def _raise_value_is_not_tuple(self, value: Any) -> NoReturn:
            raise CustomTupleError(f'custom tuple outer value: {value}')

    invalid: Any = [1]

    with assert_raises(
        expected_exception=CustomTupleError,
        match=r'custom tuple outer value: \[1\]',
    ):
        CustomOuterTuple(value=invalid)


@mark.unit_testing
def test_tuple_value_object_rejects_invalid_item_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerTuple item <<<invalid>>> must be of type <<<int>>>\. Got <<<str>>> type\.',
    ):
        IntegerTuple(value=(1, 'invalid'))


@mark.unit_testing
def test_tuple_value_object_supports_any_items() -> None:
    assert TupleValueObject[Any](value=(1, 'two')).value == (1, 'two')


@mark.unit_testing
def test_tuple_value_object_supports_union_items() -> None:
    assert TupleValueObject[int | str](value=(1, 'two')).value == (1, 'two')


@mark.unit_testing
def test_tuple_value_object_union_rejects_bool_item() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'TupleValueObject\[int \| str\] item <<<True>>> must be of type <<<int \| str>>>\. Got <<<bool>>> type\.',  # noqa: E501
    ):
        TupleValueObject[int | str](value=(True,))


@mark.unit_testing
def test_tuple_value_object_supports_named_and_inline_construction() -> None:
    first = TupleValueObject[int](value=(1, 2))
    second = TupleValueObject[int](value=(1, 2))

    assert first == second
    assert first.__class__ is second.__class__
    assert IntegerTuple(value=(1, 2)).value == (1, 2)


@mark.unit_testing
def test_tuple_constructor_converts_primitive_and_preserves_typed_items() -> None:
    typed_age = Age(value=20)

    value = TupleValueObject[Age](value=(10, typed_age))

    assert value.value == (Age(value=10), typed_age)
    assert value[1] is typed_age


@mark.unit_testing
def test_tuple_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'TupleValueObject must be parameterized, e\.g\. `TupleValueObject\[int\]`\.',
    ):

        class InvalidTuple(TupleValueObject):  # type: ignore[ty:missing-type-argument]
            pass


@mark.unit_testing
def test_tuple_value_object_rejects_excessive_type_arguments() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'TupleValueObject must be parameterized as `TupleValueObject\[T\]`\.',
    ):
        cast(Any, TupleValueObject)[int, str]


@mark.unit_testing
def test_tuple_value_object_rejects_non_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'TupleValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        cast(Any, TupleValueObject)[1]


@mark.unit_testing
def test_tuple_value_object_allows_typevar_parameterization() -> None:
    item_type = TypeVar('item_type')

    class GenericTuple(TupleValueObject[item_type], Generic[item_type]):
        pass

    class ConcreteTuple(GenericTuple[int]):
        pass

    assert ConcreteTuple(value=(1, 2)).value == (1, 2)


@mark.unit_testing
def test_tuple_value_object_exposes_read_protocols() -> None:
    value = IntegerTuple(value=(1, 2, 2, 3))

    assert 2 in value
    assert value[0] == 1
    assert value[1:] == (2, 2, 3)
    assert tuple(value) == (1, 2, 2, 3)
    assert tuple(reversed(value)) == (3, 2, 2, 1)
    assert len(value) == 4
    assert value.count(2) == 2
    assert value.index(2) == 1
    assert value.index(2, 2, 4) == 2
    assert not value.is_empty()
    assert IntegerTuple(value=()).is_empty()


@mark.unit_testing
def test_tuple_value_object_converts_primitives_in_read_protocols() -> None:
    value = AgeTuple(value=(Age(value=10), Age(value=20), Age(value=10)))

    assert 20 in value
    assert value.count(10) == 2
    assert value.index(20) == 1


@mark.unit_testing
def test_tuple_value_object_update_helpers_return_new_values() -> None:
    original = IntegerTuple(value=(1, 2, 2, 3))

    assert original.add(item=4).value == (1, 2, 2, 3, 4)
    assert original.extend(items=[4, 5]).value == (1, 2, 2, 3, 4, 5)
    assert original.insert(1, 9).value == (1, 9, 2, 2, 3)
    assert original.replace(0, 9).value == (9, 2, 2, 3)
    assert original.remove_at(1).value == (1, 2, 3)
    assert original.delete(item=2).value == (1, 2, 3)
    assert original.delete_all(items=[2, 3]).value == (1,)
    assert original.value == (1, 2, 2, 3)


@mark.unit_testing
def test_tuple_value_object_update_helpers_convert_primitives() -> None:
    original = AgeTuple(value=(Age(value=10),))

    assert original.add(item=20).to_primitives() == (10, 20)
    assert original.extend(items=(20, 30)).to_primitives() == (10, 20, 30)
    assert original.insert(0, 5).to_primitives() == (5, 10)
    assert original.replace(0, 5).to_primitives() == (5,)
    assert original.delete(item=10).is_empty()


@mark.unit_testing
def test_tuple_value_object_extend_rejects_scalar_items() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'TupleValueObject value <<<3>>> must be a non-scalar sequence\. Got <<<str>>> type\.',
    ):
        IntegerTuple(value=(1, 2)).extend(items='3')


@mark.unit_testing
def test_tuple_value_object_getitem_raises_index_error_for_missing_index() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'tuple index out of range',
    ):
        IntegerTuple(value=(1,))[5]


@mark.unit_testing
def test_tuple_value_object_replace_raises_index_error_for_missing_index() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'list assignment index out of range',
    ):
        IntegerTuple(value=(1, 2)).replace(5, 3)


@mark.unit_testing
def test_tuple_value_object_remove_at_raises_index_error_for_missing_index() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'list assignment index out of range',
    ):
        IntegerTuple(value=(1, 2)).remove_at(5)


@mark.unit_testing
def test_tuple_value_object_index_raises_value_error_for_missing_item() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'tuple\.index\(x\): x not in tuple',
    ):
        IntegerTuple(value=(1,)).index(2)


@mark.unit_testing
def test_tuple_value_object_delete_raises_value_error_for_missing_item() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'TupleValueObject item <<<3>>> was not found\.',
    ):
        IntegerTuple(value=(1, 2)).delete(item=3)


@mark.unit_testing
def test_tuple_value_object_delete_all_raises_value_error_for_missing_item() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'TupleValueObject item <<<3>>> was not found\.',
    ):
        IntegerTuple(value=(1, 2)).delete_all(items=(1, 3))


@mark.unit_testing
def test_tuple_value_object_primitive_conversion_preserves_tuple_shape() -> None:
    value = AgeTuple.from_primitives(value=(10, 20))

    assert all(isinstance(item, Age) for item in value)
    assert value.to_primitives() == (10, 20)
    assert type(value.to_primitives()) is tuple


@mark.unit_testing
def test_tuple_value_object_from_primitives_rejects_list_outer_type() -> None:
    invalid: Any = [10, 20]

    with assert_raises(
        expected_exception=TypeError,
        match=r'TupleValueObject\[Age\] value <<<\[10, 20\]>>> must be a tuple\. Got <<<list>>> type\.',
    ):
        TupleValueObject[Age].from_primitives(value=invalid)


@mark.unit_testing
def test_tuple_value_object_hashes_by_contents() -> None:
    first = IntegerTuple(value=(1, 2))
    second = IntegerTuple(value=(1, 2))

    assert hash(first) == hash(second)
    assert hash(first) == hash((1, 2))
