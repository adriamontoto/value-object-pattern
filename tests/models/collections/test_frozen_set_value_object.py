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


class IntegerFrozenSet(FrozenSetValueObject[int]):
    pass


class AgeFrozenSet(FrozenSetValueObject[Age]):
    pass


class CustomFrozenSetError(Exception):
    pass


@mark.unit_testing
def test_frozen_set_value_object_accepts_frozen_set() -> None:
    assert IntegerFrozenSet(value=frozenset({1, 2})).value == frozenset({1, 2})


@mark.unit_testing
def test_frozen_set_value_object_rejects_set_outer_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerFrozenSet value <<<\{1, 2\}>>> must be a frozenset\. Got <<<set>>> type\.',
    ):
        IntegerFrozenSet(value={1, 2})


@mark.unit_testing
def test_frozen_set_value_object_preserves_outer_type_error_hook() -> None:
    class CustomOuterFrozenSet(FrozenSetValueObject[int]):
        @override
        def _raise_value_is_not_frozen_set(self, value: Any) -> NoReturn:
            raise CustomFrozenSetError(f'custom frozen-set outer value: {value}')

    with assert_raises(
        expected_exception=CustomFrozenSetError,
        match=r'custom frozen-set outer value: \{1\}',
    ):
        CustomOuterFrozenSet(value={1})


@mark.unit_testing
def test_frozen_set_value_object_preserves_immutable_value() -> None:
    value = IntegerFrozenSet(value=frozenset({1, 2}))

    assert value.value == frozenset({1, 2})
    assert type(value.value) is frozenset


@mark.unit_testing
def test_frozen_set_value_object_rejects_invalid_item_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerFrozenSet item <<<invalid>>> must be of type <<<int>>>\. Got <<<str>>> type\.',
    ):
        IntegerFrozenSet(value=frozenset({1, 'invalid'}))


@mark.unit_testing
def test_frozen_set_value_object_supports_any_items() -> None:
    assert FrozenSetValueObject[Any](value=frozenset({1, 'two'})).value == frozenset({1, 'two'})


@mark.unit_testing
def test_frozen_set_value_object_supports_union_items() -> None:
    assert FrozenSetValueObject[int | str](value=frozenset({1, 'two'})).value == frozenset({1, 'two'})


@mark.unit_testing
def test_frozen_set_value_object_union_rejects_bool_item() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'FrozenSetValueObject\[int \| str\] item <<<True>>> must be of type <<<int \| str>>>\. Got <<<bool>>> type\.',  # noqa: E501
    ):
        FrozenSetValueObject[int | str](value=frozenset({True}))


@mark.unit_testing
def test_frozen_set_value_object_supports_named_and_inline_construction() -> None:
    first = FrozenSetValueObject[int](value=frozenset({1, 2}))
    second = FrozenSetValueObject[int](value=frozenset({2, 1}))

    assert first == second
    assert first.__class__ is second.__class__
    assert IntegerFrozenSet(value=frozenset({1, 2})).value == frozenset({1, 2})


@mark.unit_testing
def test_frozen_set_constructor_converts_primitive_and_preserves_typed_items() -> None:
    typed_age = Age(value=20)

    value = FrozenSetValueObject[Age](value=frozenset({10, typed_age}))

    assert value.value == frozenset({Age(value=10), typed_age})
    assert any(item is typed_age for item in value)


@mark.unit_testing
def test_frozen_set_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'FrozenSetValueObject must be parameterized, e\.g\. `FrozenSetValueObject\[int\]`\.',
    ):

        class InvalidFrozenSet(FrozenSetValueObject):  # type: ignore[ty:missing-type-argument]
            pass


@mark.unit_testing
def test_frozen_set_value_object_rejects_excessive_type_arguments() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'FrozenSetValueObject must be parameterized as `FrozenSetValueObject\[T\]`\.',
    ):
        cast(Any, FrozenSetValueObject)[int, str]


@mark.unit_testing
def test_frozen_set_value_object_rejects_non_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'FrozenSetValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        cast(Any, FrozenSetValueObject)[1]


@mark.unit_testing
def test_frozen_set_value_object_allows_typevar_parameterization() -> None:
    item_type = TypeVar('item_type')

    class GenericFrozenSet(FrozenSetValueObject[item_type], Generic[item_type]):
        pass

    class ConcreteFrozenSet(GenericFrozenSet[int]):
        pass

    assert ConcreteFrozenSet(value=frozenset({1, 2})).value == frozenset({1, 2})


@mark.unit_testing
def test_frozen_set_value_object_exposes_basic_collection_protocols() -> None:
    value = IntegerFrozenSet(value=frozenset({1, 2}))

    assert 1 in value
    assert set(value) == {1, 2}
    assert len(value) == 2
    assert not value.is_empty()
    assert IntegerFrozenSet(value=frozenset()).is_empty()


@mark.unit_testing
def test_frozen_set_value_object_converts_primitives_in_membership_and_updates() -> None:
    value = AgeFrozenSet(value=frozenset({Age(value=10)}))

    assert 10 in value
    assert value.add(item=20).to_primitives() == frozenset({10, 20})
    assert value.update(items={20, 30}).to_primitives() == frozenset({10, 20, 30})
    assert value.remove(item=10).is_empty()
    assert value.discard(item=10).is_empty()


@mark.unit_testing
def test_frozen_set_value_object_persistent_updates_preserve_original() -> None:
    original = IntegerFrozenSet(value=frozenset({1, 2}))

    assert original.add(item=3).value == frozenset({1, 2, 3})
    assert original.update(items={2, 3}).value == frozenset({1, 2, 3})
    assert original.remove(item=1).value == frozenset({2})
    assert original.discard(item=9).value == frozenset({1, 2})
    assert original.value == frozenset({1, 2})


@mark.unit_testing
def test_frozen_set_value_object_remove_raises_key_error_for_missing_item() -> None:
    original = IntegerFrozenSet(value=frozenset({1, 2}))

    with assert_raises(
        expected_exception=KeyError,
        match=r'9',
    ):
        original.remove(item=9)


@mark.unit_testing
def test_frozen_set_value_object_set_algebra_methods() -> None:
    value = IntegerFrozenSet(value=frozenset({1, 2}))
    wrapped = SetValueObject[int](value={2, 3})

    assert value.union(values={2, 3}).value == frozenset({1, 2, 3})
    assert value.intersection(values=wrapped).value == frozenset({2})
    assert value.difference(values={2, 3}).value == frozenset({1})
    assert value.symmetric_difference(values=wrapped).value == frozenset({1, 3})
    assert value.isdisjoint(values={3, 4})
    assert value.issubset(values={1, 2, 3})
    assert value.issuperset(values={1})


@mark.unit_testing
def test_frozen_set_value_object_set_algebra_operators() -> None:
    value = IntegerFrozenSet(value=frozenset({1, 2}))

    assert (value | {2, 3}).value == frozenset({1, 2, 3})
    assert (value & {2, 3}).value == frozenset({2})
    assert (value - {2, 3}).value == frozenset({1})
    assert (value ^ {2, 3}).value == frozenset({1, 3})
    assert value < {1, 2, 3}
    assert value <= {1, 2}
    assert IntegerFrozenSet(value=frozenset({1, 2, 3})) > {1, 2}
    assert value >= {1}


@mark.unit_testing
def test_frozen_set_value_object_operators_return_not_implemented_for_invalid_operands() -> None:
    value = IntegerFrozenSet(value=frozenset({1, 2}))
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
def test_frozen_set_value_object_methods_reject_invalid_operands() -> None:
    value = IntegerFrozenSet(value=frozenset({1, 2}))
    invalid: Any = [2, 3]

    with assert_raises(
        expected_exception=TypeError,
        match=r'FrozenSetValueObject operand <<<\[2, 3\]>>> must be a set or frozen set\. Got <<<list>>> type\.',
    ):
        value.union(values=invalid)


@mark.unit_testing
def test_frozen_set_value_object_primitive_conversion_preserves_frozen_set_shape() -> None:
    value = AgeFrozenSet.from_primitives(value=frozenset({10, 20}))

    assert all(isinstance(item, Age) for item in value)
    assert value.to_primitives() == frozenset({10, 20})
    assert type(value.to_primitives()) is frozenset


@mark.unit_testing
def test_frozen_set_value_object_from_primitives_rejects_set_outer_type() -> None:
    invalid_frozen_set: Any = {1}

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerFrozenSet value <<<\{1\}>>> must be a frozenset\. Got <<<set>>> type\.',
    ):
        IntegerFrozenSet.from_primitives(value=invalid_frozen_set)


@mark.unit_testing
def test_frozen_set_value_object_hashes_by_contents() -> None:
    first = IntegerFrozenSet(value=frozenset({1, 2}))
    second = IntegerFrozenSet(value=frozenset({2, 1}))

    assert hash(first) == hash(second)
    assert hash(first) == hash(frozenset({1, 2}))


@mark.unit_testing
def test_frozen_set_value_object_delegates_invalid_type_argument_count_error() -> None:
    class CustomParameterFrozenSet(FrozenSetValueObject[int]):
        @classmethod
        @override
        def _raise_invalid_type_argument_count(cls) -> NoReturn:
            raise CustomFrozenSetError('custom frozen-set argument count')

    with assert_raises(
        expected_exception=CustomFrozenSetError,
        match=r'custom frozen-set argument count',
    ):
        cast(Any, CustomParameterFrozenSet)[int, str]


@mark.unit_testing
def test_frozen_set_value_object_delegates_missing_parameterization_error() -> None:
    with assert_raises(
        expected_exception=CustomFrozenSetError,
        match=r'custom missing frozen-set parameterization',
    ):

        class InvalidFrozenSetValueObject(FrozenSetValueObject):  # type: ignore[ty:missing-type-argument]
            @classmethod
            @override
            def _raise_missing_type_arguments(cls) -> NoReturn:
                raise CustomFrozenSetError('custom missing frozen-set parameterization')


@mark.unit_testing
def test_frozen_set_value_object_delegates_invalid_type_argument_error() -> None:
    class CustomTypeArgumentFrozenSet(FrozenSetValueObject[int]):
        @classmethod
        @override
        def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
            raise CustomFrozenSetError(f'custom frozen-set type argument: {value}')

    with assert_raises(
        expected_exception=CustomFrozenSetError,
        match=r'custom frozen-set type argument: 1',
    ):
        invalid_frozen_set_value_object = cast(Any, CustomTypeArgumentFrozenSet)[1]
        invalid_frozen_set_value_object(value=frozenset({1}))


@mark.unit_testing
def test_frozen_set_value_object_delegates_invalid_operand_error() -> None:
    class CustomOperandFrozenSet(FrozenSetValueObject[int]):
        @override
        def _raise_operand_is_not_set(self, *, values: object) -> NoReturn:
            raise CustomFrozenSetError(f'custom frozen-set operand: {values}')

    invalid: Any = [2]

    with assert_raises(
        expected_exception=CustomFrozenSetError,
        match=r'custom frozen-set operand: \[2\]',
    ):
        CustomOperandFrozenSet(value=frozenset({1})).union(values=invalid)


@mark.unit_testing
def test_frozen_set_value_object_delegates_missing_item_error() -> None:
    class CustomRemoveFrozenSet(FrozenSetValueObject[int]):
        @override
        def _raise_item_not_found(self, *, item: Any, error: KeyError) -> NoReturn:
            raise CustomFrozenSetError(f'custom frozen-set item: {item}')

    with assert_raises(
        expected_exception=CustomFrozenSetError,
        match=r'custom frozen-set item: 2',
    ):
        CustomRemoveFrozenSet(value=frozenset({1})).remove(item=2)
