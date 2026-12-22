from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, Generic, NoReturn, TypeVar, cast

from pytest import mark, raises as assert_raises

from value_object_pattern import ValueObject
from value_object_pattern.models.collections import FrozenSetValueObject, SetValueObject


class Age(ValueObject[int]):
    pass


class IntegerSet(SetValueObject[int]):
    pass


class AgeSet(SetValueObject[Age]):
    pass


class CustomSetError(Exception):
    pass


@mark.unit_testing
def test_set_value_object_accepts_set() -> None:
    assert IntegerSet(value={1, 2}).value == {1, 2}


@mark.unit_testing
def test_set_value_object_rejects_frozen_set_outer_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSet value <<<frozenset\(\{1, 2\}\)>>> must be a set\. Got <<<frozenset>>> type\.',
    ):
        IntegerSet(value=frozenset({1, 2}))


@mark.unit_testing
def test_set_value_object_preserves_outer_type_error_hook() -> None:
    class CustomOuterSet(SetValueObject[int]):
        @override
        def _raise_value_is_not_set(self, value: Any) -> NoReturn:
            raise CustomSetError(f'custom set outer value: {value}')

    with assert_raises(
        expected_exception=CustomSetError,
        match=r'custom set outer value: frozenset\(\{1\}\)',
    ):
        CustomOuterSet(value=frozenset({1}))


@mark.unit_testing
def test_set_value_object_exposes_defensive_copy() -> None:
    source = {1, 2}
    value = IntegerSet(value=source)
    exposed = value.value

    source.add(3)
    exposed.add(4)

    assert value.value == {1, 2}
    assert type(value.value) is set


@mark.unit_testing
def test_set_value_object_rejects_invalid_item_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSet item <<<invalid>>> must be of type <<<int>>>\. Got <<<str>>> type\.',
    ):
        IntegerSet(value={1, 'invalid'})


@mark.unit_testing
def test_set_value_object_supports_any_items() -> None:
    assert SetValueObject[Any](value={1, 'two'}).value == {1, 'two'}


@mark.unit_testing
def test_set_value_object_supports_union_items() -> None:
    assert SetValueObject[int | str](value={1, 'two'}).value == {1, 'two'}


@mark.unit_testing
def test_set_value_object_union_rejects_bool_item() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SetValueObject\[int \| str\] item <<<True>>> must be of type <<<int \| str>>>\. Got <<<bool>>> type\.',
    ):
        SetValueObject[int | str](value={True})


@mark.unit_testing
def test_set_value_object_supports_named_and_inline_construction() -> None:
    first = SetValueObject[int](value={1, 2})
    second = SetValueObject[int](value={2, 1})

    assert first == second
    assert first.__class__ is second.__class__
    assert IntegerSet(value={1, 2}).value == {1, 2}


@mark.unit_testing
def test_set_constructor_converts_primitive_and_preserves_typed_items() -> None:
    typed_age = Age(value=20)

    value = SetValueObject[Age](value={10, typed_age})

    assert value.value == {Age(value=10), typed_age}
    assert any(item is typed_age for item in value)


@mark.unit_testing
def test_set_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SetValueObject must be parameterized, e\.g\. `SetValueObject\[int\]`\.',
    ):

        class InvalidSet(SetValueObject):  # type: ignore[ty:missing-type-argument]
            pass


@mark.unit_testing
def test_set_value_object_rejects_excessive_type_arguments() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SetValueObject must be parameterized as `SetValueObject\[T\]`\.',
    ):
        cast(Any, SetValueObject)[int, str]


@mark.unit_testing
def test_set_value_object_rejects_non_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SetValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        cast(Any, SetValueObject)[1]


@mark.unit_testing
def test_set_value_object_allows_typevar_parameterization() -> None:
    item_type = TypeVar('item_type')

    class GenericSet(SetValueObject[item_type], Generic[item_type]):
        pass

    class ConcreteSet(GenericSet[int]):
        pass

    assert ConcreteSet(value={1, 2}).value == {1, 2}


@mark.unit_testing
def test_set_value_object_exposes_basic_collection_protocols() -> None:
    value = IntegerSet(value={1, 2})

    assert 1 in value
    assert set(value) == {1, 2}
    assert len(value) == 2
    assert not value.is_empty()
    assert IntegerSet(value=set()).is_empty()


@mark.unit_testing
def test_set_value_object_converts_primitives_in_membership_and_updates() -> None:
    value = AgeSet(value={Age(value=10)})

    assert 10 in value
    assert value.add(item=20).to_primitives() == {10, 20}
    assert value.update(items={20, 30}).to_primitives() == {10, 20, 30}
    assert value.remove(item=10).is_empty()
    assert value.discard(item=10).is_empty()


@mark.unit_testing
def test_set_value_object_persistent_updates_preserve_original() -> None:
    original = IntegerSet(value={1, 2})

    assert original.add(item=3).value == {1, 2, 3}
    assert original.update(items=frozenset({2, 3})).value == {1, 2, 3}
    assert original.remove(item=1).value == {2}
    assert original.discard(item=9).value == {1, 2}
    assert original.value == {1, 2}


@mark.unit_testing
def test_set_value_object_remove_raises_key_error_for_missing_item() -> None:
    original = IntegerSet(value={1, 2})

    with assert_raises(
        expected_exception=KeyError,
        match=r'9',
    ):
        original.remove(item=9)


@mark.unit_testing
def test_set_value_object_set_algebra_methods() -> None:
    value = IntegerSet(value={1, 2})
    wrapped = FrozenSetValueObject[int](value=frozenset({2, 3}))

    assert value.union(values={2, 3}).value == {1, 2, 3}
    assert value.intersection(values=wrapped).value == {2}
    assert value.difference(values={2, 3}).value == {1}
    assert value.symmetric_difference(values=wrapped).value == {1, 3}
    assert value.isdisjoint(values={3, 4})
    assert value.issubset(values={1, 2, 3})
    assert value.issuperset(values={1})


@mark.unit_testing
def test_set_value_object_set_algebra_operators() -> None:
    value = IntegerSet(value={1, 2})

    assert (value | {2, 3}).value == {1, 2, 3}
    assert (value & {2, 3}).value == {2}
    assert (value - {2, 3}).value == {1}
    assert (value ^ {2, 3}).value == {1, 3}
    assert value < {1, 2, 3}
    assert value <= {1, 2}
    assert IntegerSet(value={1, 2, 3}) > {1, 2}
    assert value >= {1}


@mark.unit_testing
def test_set_value_object_operators_return_not_implemented_for_invalid_operands() -> None:
    value = IntegerSet(value={1, 2})
    invalid = [2, 3]

    assert value.__or__(invalid) is NotImplemented
    assert value.__and__(invalid) is NotImplemented
    assert value.__sub__(invalid) is NotImplemented
    assert value.__xor__(invalid) is NotImplemented
    assert value.__lt__(invalid) is NotImplemented
    assert value.__le__(invalid) is NotImplemented
    assert value.__gt__(invalid) is NotImplemented
    assert value.__ge__(invalid) is NotImplemented


@mark.unit_testing
def test_set_value_object_methods_reject_invalid_operands() -> None:
    value = IntegerSet(value={1, 2})
    invalid: Any = [2, 3]

    with assert_raises(
        expected_exception=TypeError,
        match=r'SetValueObject operand <<<\[2, 3\]>>> must be a set or frozen set\. Got <<<list>>> type\.',
    ):
        value.union(values=invalid)


@mark.unit_testing
def test_set_value_object_primitive_conversion_preserves_set_shape() -> None:
    value = AgeSet.from_primitives(value={10, 20})

    assert all(isinstance(item, Age) for item in value)
    assert value.to_primitives() == {10, 20}
    assert type(value.to_primitives()) is set


@mark.unit_testing
def test_set_value_object_from_primitives_rejects_frozen_set_outer_type() -> None:
    invalid_set: Any = frozenset({1})

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSet value <<<frozenset\(\{1\}\)>>> must be a set\. Got <<<frozenset>>> type\.',
    ):
        IntegerSet.from_primitives(value=invalid_set)


@mark.unit_testing
def test_set_value_object_hashes_by_contents() -> None:
    first = IntegerSet(value={1, 2})
    second = IntegerSet(value={2, 1})

    assert hash(first) == hash(second)
    assert hash(first) == hash(frozenset({1, 2}))


@mark.unit_testing
def test_set_value_object_delegates_invalid_type_argument_count_error() -> None:
    class CustomParameterSet(SetValueObject[int]):
        @classmethod
        @override
        def _raise_invalid_type_argument_count(cls) -> NoReturn:
            raise CustomSetError('custom set argument count')

    with assert_raises(
        expected_exception=CustomSetError,
        match=r'custom set argument count',
    ):
        cast(Any, CustomParameterSet)[int, str]


@mark.unit_testing
def test_set_value_object_delegates_missing_parameterization_error() -> None:
    with assert_raises(
        expected_exception=CustomSetError,
        match=r'custom missing set parameterization',
    ):

        class InvalidSetValueObject(SetValueObject):  # type: ignore[ty:missing-type-argument]
            @classmethod
            @override
            def _raise_missing_type_arguments(cls) -> NoReturn:
                raise CustomSetError('custom missing set parameterization')


@mark.unit_testing
def test_set_value_object_delegates_invalid_type_argument_error() -> None:
    class CustomTypeArgumentSet(SetValueObject[int]):
        @classmethod
        @override
        def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
            raise CustomSetError(f'custom set type argument: {value}')

    with assert_raises(
        expected_exception=CustomSetError,
        match=r'custom set type argument: 1',
    ):
        invalid_set_value_object = cast(Any, CustomTypeArgumentSet)[1]
        invalid_set_value_object(value={1})


@mark.unit_testing
def test_set_value_object_delegates_invalid_operand_error() -> None:
    class CustomOperandSet(SetValueObject[int]):
        @override
        def _raise_operand_is_not_set(self, *, values: object) -> NoReturn:
            raise CustomSetError(f'custom set operand: {values}')

    invalid: Any = [2]

    with assert_raises(
        expected_exception=CustomSetError,
        match=r'custom set operand: \[2\]',
    ):
        CustomOperandSet(value={1}).union(values=invalid)


@mark.unit_testing
def test_set_value_object_delegates_missing_item_error() -> None:
    class CustomRemoveSet(SetValueObject[int]):
        @override
        def _raise_item_not_found(self, *, item: Any, error: KeyError) -> NoReturn:
            raise CustomSetError(f'custom set item: {item}')

    with assert_raises(
        expected_exception=CustomSetError,
        match=r'custom set item: 2',
    ):
        CustomRemoveSet(value={1}).remove(item=2)
