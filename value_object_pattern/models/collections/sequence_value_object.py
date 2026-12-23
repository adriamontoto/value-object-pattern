"""
Value object for typed sequence values.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from collections.abc import Iterator, Sequence
from typing import Any, ClassVar, Generic, NoReturn, Self, TypeVar, cast, overload

from value_object_pattern.decorators import validation
from value_object_pattern.models import ValueObject
from value_object_pattern.models.primitive_conversion import from_primitive, to_primitive
from value_object_pattern.models.type_matching import matches_expected_type

from ._collection_support import format_type_argument, is_type_argument

T = TypeVar('T', bound=Any)


class SequenceValueObject(ValueObject[Sequence[T]], Generic[T]):  # noqa: UP046
    """
    Validate a sequence and normalize it to immutable tuple storage.

    Named subclasses and inline `SequenceValueObject[T](...)` construction are supported. Text and binary scalar
    types are excluded even though Python exposes sequence behavior for them.

    Example:
    ```python
    from value_object_pattern.models.collections import SequenceValueObject


    sequence = SequenceValueObject[int](value=range(3))
    assert sequence.value == (0, 1, 2)
    ```
    """

    _type: Any
    _collection_name: ClassVar[str] = 'SequenceValueObject'
    _runtime_classes: ClassVar[dict[tuple[Any, Any], type[Any]]] = {}

    @staticmethod
    def _format_type_argument(*, type_argument: Any) -> str:
        """
        Format one type argument for runtime class names and errors.

        Args:
            type_argument: Type annotation to format.

        Returns:
            str: Compact type label.
        """
        return format_type_argument(type_argument=type_argument)

    @classmethod
    def _ensure_type_argument_is_type(cls, value: Any) -> None:
        """
        Ensure the generic item argument is a type-like annotation.

        Args:
            value: Generic item argument to validate.

        Raises:
            TypeError: If the argument is not type-like.
        """
        if not is_type_argument(value=value):
            cls._raise_type_argument_is_not_type(value=value)

    @classmethod
    def _accepts_value(cls, *, value: Any) -> bool:
        """
        Return whether a value satisfies this collection's outer contract.

        Args:
            value: Candidate outer value.

        Returns:
            bool: Whether the value is an accepted non-scalar sequence.
        """
        _ = cls
        return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray, memoryview))

    @classmethod
    def _raise_invalid_type_argument_count(cls) -> NoReturn:
        """
        Raise the invalid generic-argument-count error.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'{cls._collection_name} must be parameterized as `{cls._collection_name}[T]`.')

    @classmethod
    def _raise_missing_type_arguments(cls) -> NoReturn:
        """
        Raise the missing generic-argument error for a named subclass.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'{cls._collection_name} must be parameterized, e.g. `{cls._collection_name}[int]`.')

    @classmethod
    def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
        """
        Raise the invalid generic-type-argument error.

        Args:
            value: Invalid type argument.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'{cls._collection_name}[...] <<<{value}>>> must be a type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @override
    def __init__(self, *, value: Sequence[Any], title: str | None = None, parameter: str | None = None) -> None:
        """
        Create a sequence value object from typed or primitive items.

        Primitive items are converted to the declared item type before validation. `TupleValueObject` keeps its exact
        tuple requirement, while `SequenceValueObject` accepts any supported non-scalar sequence.

        Args:
            value: Typed or primitive items to convert, validate, and store.
            title: Title used in validation errors. Defaults to None.
            parameter: Parameter used in validation errors. Defaults to None.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = SequenceValueObject[EvenIntegerValueObject](value=[2, four])
        assert values.value == (EvenIntegerValueObject(value=2), four)
        ```
        """
        raw_value = value
        try:
            if self._accepts_value(value=value):
                converted_items = [from_primitive(value=item, expected_type=self._type) for item in value]
                value = converted_items if isinstance(value, list) else tuple(converted_items)

        except Exception as error:
            self._redact_secret_error(error=error, value=raw_value)
            raise

        super().__init__(value=cast(Sequence[T], value), title=title, parameter=parameter)

    @classmethod
    def __class_getitem__(cls, item: Any) -> Any:
        """
        Return a runtime alias for one item type.

        Args:
            item: Item type argument.

        Returns:
            Any: Parameterized runtime alias.
        """
        type_arguments = item if isinstance(item, tuple) else (item,)
        if len(type_arguments) != 1:
            cls._raise_invalid_type_argument_count()

        type_argument, *_ = type_arguments
        cls._ensure_type_argument_is_type(value=type_argument)

        key = (cls, type_argument)
        if key not in cls._runtime_classes:
            type_label = cls._format_type_argument(type_argument=type_argument)
            cls._runtime_classes[key] = type(
                f'{cls.__name__}[{type_label}]',
                (cls,),
                {
                    '_is_parameterized_sequence_value_object': True,
                    '_inline_parameterization': (cls, item),
                    '_type': type_argument,
                },
            )

        return cls._runtime_classes[key]

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Capture the item type declared by a named subclass.

        Args:
            **kwargs: Parent class-hook arguments.

        Raises:
            TypeError: If the subclass is not parameterized or its argument is invalid.
        """
        super().__init_subclass__(**kwargs)

        if cls.__dict__.get('_is_unparameterized_collection_root', False):
            return

        if cls.__dict__.get('_is_parameterized_sequence_value_object', False):
            return

        if not hasattr(cls, '_type') or cls._type is getattr(cls, '_unparameterized_type_argument', None):
            cls._raise_missing_type_arguments()

    @override
    def _process(self, value: Sequence[T]) -> Sequence[T]:
        """
        Normalize a validated sequence to a tuple.

        Args:
            value: Sequence to process.

        Returns:
            Sequence[T]: Immutable tuple storage.
        """
        return tuple(super()._process(value=value))

    @override
    @property
    def value(self) -> tuple[T, ...]:
        """
        Return the immutable tuple value.

        Returns:
            tuple[T, ...]: Stored sequence.
        """
        return tuple(self._value)

    def __contains__(self, item: Any) -> bool:
        """
        Return whether a typed or primitive item is present.

        Args:
            item: Item to find.

        Returns:
            bool: Whether the converted item is present.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 4])
        assert 4 in values
        ```
        """
        return from_primitive(value=item, expected_type=self._type) in self._value

    @overload
    def __getitem__(self, index: int) -> T: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[T, ...]: ...

    def __getitem__(self, index: int | slice) -> T | tuple[T, ...]:
        """
        Return an item or tuple slice.

        Args:
            index: Integer index or slice.

        Returns:
            T | tuple[T, ...]: Indexed item or slice.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject


        values = SequenceValueObject[int](value=[1, 2, 3])
        assert values[0] == 1
        assert values[1:] == (2, 3)
        ```
        """
        if isinstance(index, slice):
            return tuple(self._value[index])

        try:
            return self._value[index]

        except IndexError as error:
            self._raise_index_error(index=index, error=error)

    def __iter__(self) -> Iterator[T]:
        """
        Iterate over stored items.

        Returns:
            Iterator[T]: Item iterator.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject


        values = SequenceValueObject[int](value=[1, 2, 3])
        assert list(values) == [1, 2, 3]
        ```
        """
        return iter(self._value)

    def __len__(self) -> int:
        """
        Return the sequence length.

        Returns:
            int: Number of items.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject


        values = SequenceValueObject[int](value=[1, 2, 3])
        assert len(values) == 3
        ```
        """
        return len(self._value)

    def __reversed__(self) -> Iterator[T]:
        """
        Iterate over items in reverse order.

        Returns:
            Iterator[T]: Reversed iterator.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject


        values = SequenceValueObject[int](value=[1, 2, 3])
        assert list(reversed(values)) == [3, 2, 1]
        ```
        """
        return reversed(self._value)

    def count(self, item: Any) -> int:
        """
        Count a typed or primitive item.

        Args:
            item: Item to count.

        Returns:
            int: Number of occurrences.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 4, 2])
        assert values.count(2) == 2
        ```
        """
        return self._value.count(from_primitive(value=item, expected_type=self._type))

    def index(self, item: Any, start: int = 0, stop: int | None = None) -> int:
        """
        Find the first index of a typed or primitive item.

        Args:
            item: Item to find.
            start: Inclusive starting index.
            stop: Optional exclusive ending index.

        Returns:
            int: Index of the first occurrence.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 4, 2])
        assert values.index(2, 1) == 2
        ```
        """
        converted_item = from_primitive(value=item, expected_type=self._type)
        try:
            if stop is None:
                return self._value.index(converted_item, start)

            return self._value.index(converted_item, start, stop)

        except ValueError as error:
            self._raise_item_not_found_when_indexing(value=converted_item, error=error)

    @validation(order=0)
    def _ensure_value_is_sequence(self, value: Sequence[Any]) -> None:
        """
        Ensure the outer value is a supported sequence.

        Args:
            value: Value to validate.

        Raises:
            TypeError: If value is not a supported sequence.
        """
        if not self._accepts_value(value=value):
            self._raise_outer_value_is_not_sequence(value=value)

    def _raise_outer_value_is_not_sequence(self, value: Any) -> NoReturn:
        """
        Delegate the outer-value error to the overridable sequence error hook.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        self._raise_value_is_not_sequence(value=value)

    def _raise_value_is_not_sequence(self, value: Any) -> NoReturn:
        """
        Raise the outer sequence type error.

        Args:
            value: Invalid value.

        Raises:
            TypeError: If value is not a supported sequence.
        """
        raise TypeError(f'{self._collection_name} value <<<{value}>>> must be a non-scalar sequence. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_items_are_of_type(self, value: Sequence[T]) -> None:
        """
        Ensure every sequence item matches the declared type.

        Args:
            value: Sequence to validate.

        Raises:
            TypeError: If an item has the wrong type.
        """
        if self._type is Any:
            return

        for item in value:
            if not matches_expected_type(value=item, expected_type=self._type):
                self._raise_item_is_not_of_type(value=item)

    def _raise_item_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raise an invalid item type error.

        Args:
            value: Invalid item.

        Raises:
            TypeError: If the item is not of the expected type.
        """
        type_label = self._format_type_argument(type_argument=self._type)

        raise TypeError(f'{self._collection_name} item <<<{value}>>> must be of type <<<{type_label}>>>. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    def is_empty(self) -> bool:
        """
        Return whether the sequence is empty.

        Returns:
            bool: Whether no items are stored.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject


        assert SequenceValueObject[int](value=[]).is_empty()
        ```
        """
        return not self._value

    def add(self, *, item: Any) -> Self:
        """
        Return a new sequence with one converted item appended.

        Args:
            item: Typed or primitive item.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2])
        assert values.add(item=4).to_primitives() == (2, 4)
        ```
        """
        converted_item = from_primitive(value=item, expected_type=self._type)
        return self.__class__(value=(*self._value, converted_item))

    def extend(self, *, items: Sequence[Any]) -> Self:
        """
        Return a new sequence with converted items appended.

        Args:
            items: Non-scalar sequence of typed or primitive items.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        six = EvenIntegerValueObject(value=6)
        values = SequenceValueObject[EvenIntegerValueObject](value=[2])
        assert values.extend(items=[4, six]).to_primitives() == (2, 4, 6)
        ```
        """
        return self.__class__(value=(*self._value, *self._convert_items(items=items)))

    def insert(self, index: int, item: Any) -> Self:
        """
        Return a new sequence with an item inserted.

        Args:
            index: Insertion index.
            item: Typed or primitive item.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 6])
        assert values.insert(1, four).to_primitives() == (2, 4, 6)
        ```
        """
        values = list(self._value)
        values.insert(index, from_primitive(value=item, expected_type=self._type))
        return self.__class__(value=tuple(values))

    def replace(self, index: int, item: Any) -> Self:
        """
        Return a new sequence with one indexed item replaced.

        Args:
            index: Index to replace.
            item: Typed or primitive replacement.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 6])
        assert values.replace(1, 4).to_primitives() == (2, 4)
        ```
        """
        values = list(self._value)
        try:
            values[index] = from_primitive(value=item, expected_type=self._type)

        except IndexError as error:
            self._raise_index_error(index=index, error=error)

        return self.__class__(value=tuple(values))

    def remove_at(self, index: int) -> Self:
        """
        Return a new sequence without one indexed item.

        Args:
            index: Index to remove.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject


        values = SequenceValueObject[int](value=[1, 2, 3])
        assert values.remove_at(1).value == (1, 3)
        ```
        """
        values = list(self._value)
        try:
            del values[index]

        except IndexError as error:
            self._raise_index_error(index=index, error=error)

        return self.__class__(value=tuple(values))

    def delete(self, *, item: Any) -> Self:
        """
        Return a new sequence without the first matching item.

        Args:
            item: Typed or primitive item to delete.

        Raises:
            ValueError: If the converted item is absent.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 4])
        assert values.delete(item=2).to_primitives() == (4,)
        ```
        """
        converted_item = from_primitive(value=item, expected_type=self._type)
        values = list(self._value)
        try:
            values.remove(converted_item)

        except ValueError:
            self._raise_item_not_found(value=item)

        return self.__class__(value=tuple(values))

    def delete_all(self, *, items: Sequence[Any]) -> Self:
        """
        Return a new sequence without any occurrence of the requested items.

        Args:
            items: Non-scalar sequence of typed or primitive items.

        Raises:
            ValueError: If any converted item is absent.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 4, 6])
        assert values.delete_all(items=[2, four]).to_primitives() == (6,)
        ```
        """
        converted_items = self._convert_items(items=items)
        for item in converted_items:
            if item not in self._value:
                self._raise_item_not_found(value=item)

        return self.__class__(value=tuple(item for item in self._value if item not in converted_items))

    def _raise_item_not_found(self, value: Any) -> NoReturn:
        """
        Raise the missing-item error used by deletion helpers.

        Args:
            value: Missing item.

        Raises:
            ValueError: If the converted item is absent.
        """
        raise ValueError(f'{self._collection_name} item <<<{value}>>> was not found.')

    def _raise_index_error(self, *, index: int, error: IndexError) -> NoReturn:
        """
        Re-raise an index error produced by a sequence operation.

        Args:
            index: Invalid sequence index.
            error: Native index error to raise by default.

        Raises:
            IndexError: Always.
        """
        _ = index
        raise error

    def _raise_item_not_found_when_indexing(self, *, value: Any, error: ValueError) -> NoReturn:
        """
        Re-raise the missing-item error produced by `index()`.

        Args:
            value: Missing item.
            error: Native value error to raise by default.

        Raises:
            ValueError: Always.
        """
        _ = value
        raise error

    def _convert_items(self, *, items: Sequence[Any]) -> tuple[T, ...]:
        """
        Validate an operand sequence and convert its items.

        Args:
            items: Sequence operand.

        Returns:
            tuple[T, ...]: Converted items.
        """
        if not isinstance(items, Sequence) or isinstance(items, (str, bytes, bytearray, memoryview)):
            self._raise_value_is_not_sequence(value=items)

        return tuple(cast(T, from_primitive(value=item, expected_type=self._type)) for item in items)

    @classmethod
    def from_primitives(cls, value: Sequence[Any]) -> Self:
        """
        Construct a sequence value object from primitive items.

        Args:
            value: Primitive sequence.

        Returns:
            Self: Converted value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject].from_primitives(value=[2, 4])
        assert values.to_primitives() == (2, 4)
        ```
        """
        if not cls._accepts_value(value=value):
            return cls(value=value)

        return cls(value=tuple(from_primitive(value=item, expected_type=cls._type) for item in value))

    def to_primitives(self) -> tuple[Any, ...]:
        """
        Convert stored items to primitive tuple values.

        Returns:
            tuple[Any, ...]: Primitive sequence.

        Example:
        ```python
        from value_object_pattern.models.collections import SequenceValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SequenceValueObject[EvenIntegerValueObject](value=[2, 4])
        assert values.to_primitives() == (2, 4)
        ```
        """
        return tuple(to_primitive(value=item) for item in self._value)
