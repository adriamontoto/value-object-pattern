from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, Generic, NoReturn, TypeVar, cast

from pytest import mark, raises as assert_raises

from value_object_pattern import ValueObject
from value_object_pattern.models.collections import SequenceValueObject


class Age(ValueObject[int]):
    pass


class IntegerSequence(SequenceValueObject[int]):
    pass


class AgeSequence(SequenceValueObject[Age]):
    pass


class AnySequence(SequenceValueObject[Any]):
    pass


class CustomSequenceError(Exception):
    pass


@mark.unit_testing
def test_sequence_value_object_normalizes_list_to_tuple() -> None:
    sequence = IntegerSequence(value=[1, 2])

    assert sequence.value == (1, 2)
    assert type(sequence.value) is tuple


@mark.unit_testing
def test_sequence_value_object_normalizes_tuple_to_tuple() -> None:
    sequence = IntegerSequence(value=(1, 2))

    assert sequence.value == (1, 2)
    assert type(sequence.value) is tuple


@mark.unit_testing
def test_sequence_value_object_normalizes_range_to_tuple() -> None:
    sequence = IntegerSequence(value=range(1, 3))

    assert sequence.value == (1, 2)
    assert type(sequence.value) is tuple


@mark.unit_testing
def test_sequence_value_object_rejects_string() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSequence value <<<12>>> must be a non-scalar sequence\. Got <<<str>>> type\.',
    ):
        IntegerSequence(value='12')


@mark.unit_testing
def test_sequence_value_object_rejects_bytes() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"IntegerSequence value <<<b'12'>>> must be a non-scalar sequence\. Got <<<bytes>>> type\.",
    ):
        IntegerSequence(value=b'12')


@mark.unit_testing
def test_sequence_value_object_rejects_bytearray() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"IntegerSequence value <<<bytearray\(b'12'\)>>> must be a non-scalar sequence\. Got <<<bytearray>>> type\.",  # noqa: E501
    ):
        IntegerSequence(value=bytearray(b'12'))


@mark.unit_testing
def test_sequence_value_object_rejects_memoryview() -> None:
    invalid: Any = memoryview(b'12')

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSequence value <<<<memory at 0x[0-9a-fA-F]+>>>> must be a non-scalar sequence\. Got <<<memoryview>>> type\.',  # noqa: E501
    ):
        IntegerSequence(value=invalid)


@mark.unit_testing
def test_sequence_value_object_rejects_one_shot_iterator() -> None:
    invalid: Any = iter((1, 2))

    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSequence value <<<<tuple_iterator object at 0x[0-9a-fA-F]+>>>> must be a non-scalar sequence\. Got <<<tuple_iterator>>> type\.',  # noqa: E501
    ):
        IntegerSequence(value=invalid)


@mark.unit_testing
def test_sequence_value_object_validates_item_types() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntegerSequence item <<<invalid>>> must be of type <<<int>>>\. Got <<<str>>> type\.',
    ):
        IntegerSequence(value=[1, 'invalid'])


@mark.unit_testing
def test_sequence_value_object_supports_any_items() -> None:
    assert AnySequence(value=[1, 'two']).value == (1, 'two')


@mark.unit_testing
def test_sequence_value_object_supports_union_items() -> None:
    assert SequenceValueObject[int | str](value=[1, 'two']).value == (1, 'two')


@mark.unit_testing
def test_sequence_value_object_union_rejects_bool_item() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SequenceValueObject\[int \| str\] item <<<True>>> must be of type <<<int \| str>>>\. Got <<<bool>>> type\.',  # noqa: E501
    ):
        SequenceValueObject[int | str](value=[True])


@mark.unit_testing
def test_sequence_value_object_supports_named_and_inline_construction() -> None:
    first = SequenceValueObject[int](value=[1, 2])
    second = SequenceValueObject[int](value=(1, 2))

    assert first == second
    assert first.__class__ is second.__class__
    assert IntegerSequence(value=[1, 2]).value == (1, 2)


@mark.unit_testing
def test_sequence_constructor_converts_primitive_and_preserves_typed_items() -> None:
    typed_age = Age(value=20)

    sequence = SequenceValueObject[Age](value=[10, typed_age])

    assert sequence.value == (Age(value=10), typed_age)
    assert sequence[1] is typed_age


@mark.unit_testing
def test_sequence_value_object_requires_parameterization() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SequenceValueObject must be parameterized, e\.g\. `SequenceValueObject\[int\]`\.',
    ):

        class InvalidSequence(SequenceValueObject):  # type: ignore[ty:missing-type-argument]
            pass


@mark.unit_testing
def test_sequence_value_object_rejects_excessive_type_arguments() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SequenceValueObject must be parameterized as `SequenceValueObject\[T\]`\.',
    ):
        SequenceValueObject[int, str]  # type: ignore[ty:invalid-type-arguments]


@mark.unit_testing
def test_sequence_value_object_rejects_non_type_argument() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SequenceValueObject\[\.\.\.\] <<<1>>> must be a type\. Got <<<int>>> type\.',
    ):
        SequenceValueObject[1](value=[1])  # type: ignore[ty:invalid-type-form]


@mark.unit_testing
def test_sequence_value_object_allows_typevar_parameterization() -> None:
    item_type = TypeVar('item_type')

    class GenericSequence(SequenceValueObject[item_type], Generic[item_type]):
        pass

    class ConcreteSequence(GenericSequence[int]):
        pass

    assert ConcreteSequence(value=[1, 2]).value == (1, 2)


@mark.unit_testing
def test_sequence_value_object_exposes_read_protocols() -> None:
    sequence = IntegerSequence(value=[1, 2, 1])

    assert 2 in sequence
    assert sequence[1] == 2
    assert sequence[1:] == (2, 1)
    assert list(sequence) == [1, 2, 1]
    assert list(reversed(sequence)) == [1, 2, 1]
    assert len(sequence) == 3
    assert sequence.count(1) == 2
    assert sequence.index(1) == 0
    assert sequence.index(1, 1, 3) == 2
    assert not sequence.is_empty()
    assert IntegerSequence(value=[]).is_empty()


@mark.unit_testing
def test_sequence_value_object_converts_primitives_in_read_protocols() -> None:
    sequence = AgeSequence(value=[Age(value=10), Age(value=20), Age(value=10)])

    assert 20 in sequence
    assert sequence.count(10) == 2
    assert sequence.index(20) == 1


@mark.unit_testing
def test_sequence_value_object_update_helpers_return_new_values() -> None:
    original = IntegerSequence(value=[1, 2, 2, 3])

    assert original.add(item=4).value == (1, 2, 2, 3, 4)
    assert original.extend(items=(4, 5)).value == (1, 2, 2, 3, 4, 5)
    assert original.insert(1, 9).value == (1, 9, 2, 2, 3)
    assert original.replace(0, 9).value == (9, 2, 2, 3)
    assert original.remove_at(1).value == (1, 2, 3)
    assert original.delete(item=2).value == (1, 2, 3)
    assert original.delete_all(items=(2, 3)).value == (1,)
    assert original.value == (1, 2, 2, 3)


@mark.unit_testing
def test_sequence_value_object_update_helpers_convert_primitives() -> None:
    original = AgeSequence(value=[Age(value=10)])

    assert original.add(item=20).to_primitives() == (10, 20)
    assert original.extend(items=(20, 30)).to_primitives() == (10, 20, 30)
    assert original.insert(0, 5).to_primitives() == (5, 10)
    assert original.replace(0, 5).to_primitives() == (5,)
    assert original.delete(item=10).is_empty()


@mark.unit_testing
def test_sequence_value_object_extend_rejects_scalar_items() -> None:
    sequence = IntegerSequence(value=[1, 2])

    with assert_raises(
        expected_exception=TypeError,
        match=r'SequenceValueObject value <<<3>>> must be a non-scalar sequence\. Got <<<str>>> type\.',
    ):
        sequence.extend(items='3')


@mark.unit_testing
def test_sequence_value_object_replace_raises_index_error_for_missing_index() -> None:
    sequence = IntegerSequence(value=[1, 2])

    with assert_raises(
        expected_exception=IndexError,
        match=r'list assignment index out of range',
    ):
        sequence.replace(5, 3)


@mark.unit_testing
def test_sequence_value_object_remove_at_raises_index_error_for_missing_index() -> None:
    sequence = IntegerSequence(value=[1, 2])

    with assert_raises(
        expected_exception=IndexError,
        match=r'list assignment index out of range',
    ):
        sequence.remove_at(5)


@mark.unit_testing
def test_sequence_value_object_delete_raises_value_error_for_missing_item() -> None:
    sequence = IntegerSequence(value=[1, 2])

    with assert_raises(
        expected_exception=ValueError,
        match=r'SequenceValueObject item <<<3>>> was not found\.',
    ):
        sequence.delete(item=3)


@mark.unit_testing
def test_sequence_value_object_delete_all_raises_value_error_for_missing_item() -> None:
    sequence = IntegerSequence(value=[1, 2])

    with assert_raises(
        expected_exception=ValueError,
        match=r'SequenceValueObject item <<<3>>> was not found\.',
    ):
        sequence.delete_all(items=(1, 3))


@mark.unit_testing
def test_sequence_value_object_snapshots_mutable_input() -> None:
    source = [1, 2]
    sequence = IntegerSequence(value=source)

    source.append(3)

    assert sequence.value == (1, 2)


@mark.unit_testing
def test_sequence_value_object_primitive_conversion_preserves_tuple_shape() -> None:
    sequence = AgeSequence.from_primitives(value=[10, 20])

    assert all(isinstance(item, Age) for item in sequence)
    assert sequence.to_primitives() == (10, 20)
    assert type(sequence.to_primitives()) is tuple


@mark.unit_testing
def test_sequence_value_object_from_primitives_rejects_invalid_outer_value() -> None:
    invalid: Any = 'invalid'

    with assert_raises(
        expected_exception=TypeError,
        match=r'AgeSequence value <<<invalid>>> must be a non-scalar sequence\. Got <<<str>>> type\.',
    ):
        AgeSequence.from_primitives(value=invalid)


@mark.unit_testing
def test_sequence_value_object_hashes_by_contents() -> None:
    first = IntegerSequence(value=[1, 2])
    second = IntegerSequence(value=(1, 2))

    assert hash(first) == hash(second)
    assert hash(first) == hash((1, 2))


@mark.unit_testing
def test_sequence_value_object_delegates_invalid_type_argument_count_error() -> None:
    class CustomParameterSequence(SequenceValueObject[int]):
        @classmethod
        @override
        def _raise_invalid_type_argument_count(cls) -> NoReturn:
            raise CustomSequenceError('custom sequence argument count')

    with assert_raises(
        expected_exception=CustomSequenceError,
        match=r'custom sequence argument count',
    ):
        cast(Any, CustomParameterSequence)[int, str]


@mark.unit_testing
def test_sequence_value_object_delegates_missing_parameterization_error() -> None:
    with assert_raises(
        expected_exception=CustomSequenceError,
        match=r'custom missing sequence parameterization',
    ):

        class InvalidSequenceValueObject(SequenceValueObject):  # type: ignore[ty:missing-type-argument]
            @classmethod
            @override
            def _raise_missing_type_arguments(cls) -> NoReturn:
                raise CustomSequenceError('custom missing sequence parameterization')


@mark.unit_testing
def test_sequence_value_object_delegates_invalid_type_argument_error() -> None:
    class CustomTypeArgumentSequence(SequenceValueObject[int]):
        @classmethod
        @override
        def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
            raise CustomSequenceError(f'custom sequence type argument: {value}')

    with assert_raises(
        expected_exception=CustomSequenceError,
        match=r'custom sequence type argument: 1',
    ):
        invalid_sequence_value_object = cast(Any, CustomTypeArgumentSequence)[1]
        invalid_sequence_value_object(value=[1])


@mark.unit_testing
def test_sequence_value_object_delegates_index_error() -> None:
    class CustomIndexSequence(SequenceValueObject[int]):
        @override
        def _raise_index_error(self, *, index: int, error: IndexError) -> NoReturn:
            raise CustomSequenceError(f'custom sequence index: {index}')

    with assert_raises(
        expected_exception=CustomSequenceError,
        match=r'custom sequence index: 5',
    ):
        CustomIndexSequence(value=[1]).remove_at(5)


@mark.unit_testing
def test_sequence_value_object_delegates_missing_index_item_error() -> None:
    class CustomIndexSequence(SequenceValueObject[int]):
        @override
        def _raise_item_not_found_when_indexing(self, *, value: Any, error: ValueError) -> NoReturn:
            raise CustomSequenceError(f'custom sequence index item: {value}')

    with assert_raises(
        expected_exception=CustomSequenceError,
        match=r'custom sequence index item: 2',
    ):
        CustomIndexSequence(value=[1]).index(2)


@mark.unit_testing
def test_sequence_value_object_getitem_raises_complete_index_error() -> None:
    with assert_raises(
        expected_exception=IndexError,
        match=r'tuple index out of range',
    ):
        SequenceValueObject[int](value=[1])[5]


@mark.unit_testing
def test_sequence_value_object_index_raises_complete_value_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'tuple\.index\(x\): x not in tuple',
    ):
        SequenceValueObject[int](value=[1]).index(2)
