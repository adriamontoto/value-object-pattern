"""
Value object for typed list values.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from collections.abc import Iterator
from enum import Enum
from inspect import isclass
from types import UnionType
from typing import Any, ClassVar, Generic, NoReturn, Self, TypeVar, Union, cast, get_args, get_origin

from value_object_pattern.decorators import validation
from value_object_pattern.models import ValueObject
from value_object_pattern.models.primitive_conversion import from_primitive, to_primitive
from value_object_pattern.models.type_matching import matches_expected_type

T = TypeVar('T', bound=Any)


class ListValueObject(ValueObject[list[T]], Generic[T]):  # noqa: UP046
    """
    Validate list values and every item against the declared item type.

    `ListValueObject[T]` stores an immutable wrapper around a list. The input list and the public `.value` property are
    copied at the collection boundary, while nested items are not deep-copied. The constructor and update helpers
    convert typed or primitive items into the declared item type. Helpers such as `add()`, `extend()`, and `delete()`
    return new value-object instances instead of changing the current object.

    Example:
    ```python
    from value_object_pattern.models.collections import ListValueObject


    class IntListValueObject(ListValueObject[int]):
        pass


    sequence = IntListValueObject(value=[1, 2, 3])
    print(sequence)
    # >>> [1, 2, 3]
    ```
    """

    _type: T
    _runtime_classes: ClassVar[dict[tuple[Any, Any], type[Any]]] = {}

    @classmethod
    def _ensure_type_argument_is_type(cls, value: Any) -> None:
        """
        Ensure the generic item argument is a type-like annotation.

        Args:
            value: Generic item argument to validate.

        Raises:
            TypeError: If the argument is not type-like.
        """
        if not (
            isinstance(value, TypeVar)
            or type(value) is type
            or isclass(object=value)
            or get_origin(tp=value) is not None
        ):
            cls._raise_type_argument_is_not_type(value=value)

    @classmethod
    def _raise_missing_type_arguments(cls) -> NoReturn:
        """
        Raise the missing generic-argument error for a named subclass.

        Raises:
            TypeError: Always.
        """
        raise TypeError('ListValueObject must be parameterized, e.g. "class InIntListValueObject(ListValueObject[int])".')  # noqa: E501  # fmt: skip

    @classmethod
    def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
        """
        Raise the invalid generic-type-argument error.

        Args:
            value: Invalid type argument.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'ListValueObject[...] <<<{value}>>> must be a type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @classmethod
    def __class_getitem__(cls, item: Any) -> Any:
        """
        Return a cached parameterized ListValueObject class.

        Args:
            item: The type argument used in `ListValueObject[item]`.

        Returns:
            Any: A parameterized ListValueObject class.
        """
        cls._ensure_type_argument_is_type(value=item)

        key = (cls, item)
        if key not in cls._runtime_classes:
            origin = get_origin(tp=item)
            if origin in (Union, UnionType):
                type_label = ' | '.join(cls._format_single_type(type=allowed) for allowed in get_args(item))
            else:
                type_label = cls._format_single_type(type=item)

            cls._runtime_classes[key] = type(
                f'{cls.__name__}[{type_label}]',
                (cls,),
                {
                    '_is_parameterized_list_value_object': True,
                    '_inline_parameterization': (cls, item),
                    '_type': item,
                },
            )

        return cls._runtime_classes[key]

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Capture and validate the item type declared by a subclass.

        Args:
            **kwargs: Keyword arguments forwarded to the parent class hook.

        Raises:
            TypeError: If the class parameter is not a type-like annotation.
            TypeError: If the subclass is not parameterized with `ListValueObject[T]`.
        """
        super().__init_subclass__(**kwargs)

        if cls.__dict__.get('_is_parameterized_list_value_object', False):
            return

        if not hasattr(cls, '_type'):
            cls._raise_missing_type_arguments()

    @override
    def __init__(self, *, value: list[Any], title: str | None = None, parameter: str | None = None) -> None:
        """
        Create a list value object from typed or primitive items.

        Primitive items are converted to the declared item type before validation. The input list is copied at the
        collection boundary.

        Args:
            value (list[Any]): Typed or primitive items to convert, validate, and store.
            title (str | None, optional): Title used in validation errors. Defaults to None.
            parameter (str | None, optional): Parameter used in validation errors. Defaults to None.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = ListValueObject[EvenIntegerValueObject](value=[2, four])
        assert values.value == [EvenIntegerValueObject(value=2), four]
        ```
        """
        raw_value = value
        try:
            if isinstance(value, list):
                value = [from_primitive(value=item, expected_type=self._type) for item in value]

        except Exception as error:
            self._redact_secret_error(error=error, value=raw_value)
            raise

        super().__init__(value=cast(list[T], value), title=title, parameter=parameter)

    @override
    def _process(self, value: list[T]) -> list[T]:
        """
        Process a list value and keep a defensive copy of the processed result.

        Args:
            value (list[T]): The list to process.

        Returns:
            list[T]: A copied processed list.
        """
        return super()._process(value=value).copy()

    @override
    @property
    def value(self) -> list[T]:
        """
        Return a shallow copy of the wrapped list.

        Returns:
            list[T]: A copy that cannot mutate the stored collection.
        """
        return self._value.copy()

    def __contains__(self, item: Any) -> bool:
        """
        Returns True if the value object value contains the item or primitive item, otherwise False.

        Args:
            item (Any): The item to check.

        Returns:
            bool: True if the value object value contains the item, otherwise False.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(1 in sequence)
        # >>> True
        ```
        """
        item = from_primitive(value=item, expected_type=self._type)

        return item in self._value

    def __getitem__(self, index: int | slice) -> T | list[T]:
        """
        Returns the item or slice at the specified index.

        Args:
            index (int | slice): The index or slice to retrieve.

        Raises:
            IndexError: If an integer index is outside the list bounds.

        Returns:
            T | list[T]: The item at an integer index or the items in a slice.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(sequence[0])
        print(sequence[1:])
        # >>> 1
        # >>> [2, 3]
        ```
        """
        try:
            return self._value[index]

        except IndexError as error:
            self._raise_index_error(index=index, error=error)

    def count(self, item: Any) -> int:
        """
        Return the number of occurrences of a typed or primitive item.

        Args:
            item (Any): The typed or primitive item to count.

        Returns:
            int: The number of matching items.
        """
        item = from_primitive(value=item, expected_type=self._type)

        return self._value.count(item)

    def index(self, item: Any, start: int = 0, stop: int | None = None) -> int:
        """
        Return the first index of a typed or primitive item.

        Args:
            item (Any): The typed or primitive item to find.
            start (int, optional): The starting index. Defaults to 0.
            stop (int | None, optional): The exclusive ending index. Defaults to None.

        Raises:
            ValueError: If the item is not found in the selected range.

        Returns:
            int: The index of the first matching item.
        """
        item = from_primitive(value=item, expected_type=self._type)

        try:
            if stop is None:
                return self._value.index(item, start)

            return self._value.index(item, start, stop)

        except ValueError as error:
            self._raise_value_not_found_when_indexing(value=item, error=error)

    def __iter__(self) -> Iterator[T]:
        """
        Returns an iterator over the value object value.

        Returns:
            Iterator[T]: An iterator over the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(list(sequence))
        # >>> [1, 2, 3]
        ```
        """
        return iter(self._value)

    def __len__(self) -> int:
        """
        Returns the length of the value object value.

        Returns:
            int: The length of the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(len(sequence))
        # >>> 3
        ```
        """
        return len(self._value)

    def __reversed__(self) -> Iterator[T]:
        """
        Returns a reversed iterator over the value object value.

        Returns:
            Iterator[T]: A reversed iterator over the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(list(reversed(sequence)))
        # >>> [3, 2, 1]
        ```
        """
        return reversed(self._value)

    @override
    def __repr__(self) -> str:
        """
        Returns the string representation of the value object value.

        Returns:
            str: The string representation of the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(repr(sequence))
        # >>> [1, 2, 3]
        ```
        """
        if self._has_secret_display():
            return ValueObject.__repr__(self)

        primitive_types: tuple[type, ...] = (int, float, str, bool, bytes, bytearray, memoryview, type(None))
        collection_types: tuple[type, ...] = (list, dict, tuple, set, frozenset)

        list_to_return: list[Any] = []
        for item in self._value:
            if isinstance(item, Enum):
                list_to_return.append(item.value)

            elif isinstance(item, ValueObject):
                value = item._resolved_value_for_display()

                if isinstance(value, Enum):
                    value = value.value

                list_to_return.append(repr(value))

            elif hasattr(item, 'value'):
                value = item.value

                if isinstance(value, Enum):
                    value = value.value

                list_to_return.append(repr(value))

            elif isinstance(item, primitive_types):  # noqa: SIM114
                list_to_return.append(item)

            elif isinstance(item, collection_types):
                list_to_return.append(repr(item))

            else:
                list_to_return.append(repr(item))

        return repr(list_to_return)

    @override
    def __str__(self) -> str:
        """
        Returns the string representation of the value object value.

        Returns:
            str: The string representation of the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(str(sequence))
        # >>> [1, 2, 3]
        ```
        """
        if self._has_secret_display():
            return ValueObject.__str__(self)

        primitive_types: tuple[type, ...] = (int, float, str, bool, bytes, bytearray, memoryview, type(None))
        collection_types: tuple[type, ...] = (list, dict, tuple, set, frozenset)

        list_to_return: list[Any] = []
        for item in self._value:
            if isinstance(item, Enum):
                list_to_return.append(item.value)

            elif isinstance(item, ValueObject):
                value = item._resolved_value_for_display()

                if isinstance(value, Enum):
                    value = value.value

                list_to_return.append(str(object=value))

            elif hasattr(item, 'value'):
                value = item.value

                if isinstance(value, Enum):
                    value = value.value

                list_to_return.append(str(object=value))

            elif isinstance(item, primitive_types):  # noqa: SIM114
                list_to_return.append(item)

            elif isinstance(item, collection_types):
                list_to_return.append(str(object=item))

            else:
                list_to_return.append(str(object=item))

        return str(object=list_to_return)

    @validation(order=0)
    def _ensure_value_is_from_list(self, value: list[Any]) -> None:
        """
        Ensures the value object `value` is a list.

        Args:
            value (list[Any]): The provided value.

        Raises:
            TypeError: If the `value` is not a list.
        """
        if not isinstance(value, list):
            self._raise_value_is_not_list(value=value)

    def _raise_value_is_not_list(self, value: Any) -> NoReturn:
        """
        Raises a TypeError if the value object `value` is not a list.

        Args:
            value (Any): The provided value.

        Raises:
            TypeError: If the `value` is not a list.
        """
        raise TypeError(f'ListValueObject value <<<{value}>>> must be a list. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_value_is_of_type(self, value: list[T]) -> None:
        """
        Ensures the value object `value` is of type `T`.

        Args:
            value (list[T]): The provided value.

        Raises:
            TypeError: If the `value` is not of type `T`.
        """
        if self._type is Any:
            return

        for item in value:
            if not matches_expected_type(value=item, expected_type=self._type):
                self._raise_value_is_not_of_type(value=item)

    def _raise_value_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raises a TypeError if the value object `value` is not of type `T`.

        Args:
            value (Any): The provided value.

        Raises:
            TypeError: If the `value` is not of type `T`.
        """
        raise TypeError(f'ListValueObject value <<<{value}>>> must be of type <<<{self._type_label()}>>> type. Got <<<{type(value).__name__}>>> type.')  # fmt: skip  # noqa: E501

    def is_empty(self) -> bool:
        """
        Returns True if the value object value is empty, otherwise False.

        Returns:
            bool: True if the value object value is empty, otherwise False.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        print(sequence.is_empty())
        # >>> False
        ```
        """
        return not self._value

    def add(self, *, item: Any) -> Self:
        """
        Returns a new ListValueObject with a typed or primitive item added to the end.

        Args:
            item (Any): The typed or primitive item to convert and add.

        Raises:
            TypeError: If the item is not of type T.

        Returns:
            Self: A new ListValueObject with the item added.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        new_sequence = sequence.add(item=4)
        print(new_sequence)
        print(id(sequence) == id(new_sequence))
        # >>> [1, 2, 3, 4]
        # >>> False
        ```
        """
        item = from_primitive(value=item, expected_type=self._type)

        return self.__class__(value=[*self._value, item])

    def extend(self, *, items: list[Any]) -> Self:
        """
        Returns a new ListValueObject with typed or primitive items added to the end.

        Args:
            items (list[Any]): The typed or primitive items to convert and add.

        Raises:
            TypeError: If the items are not of the correct type.

        Returns:
            Self: A new ListValueObject with the items added.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3])
        new_sequence = sequence.extend(items=[4, 5, 6])
        print(new_sequence)
        print(id(sequence) == id(new_sequence))
        # >>> [1, 2, 3, 4, 5, 6]
        # >>> False
        ```
        """
        items = [from_primitive(value=item, expected_type=self._type) for item in items]

        return self.__class__(value=self._value + items)

    def insert(self, index: int, item: Any) -> Self:
        """
        Return a new ListValueObject with a typed or primitive item inserted.

        Args:
            index (int): The insertion index, using normal list semantics.
            item (Any): The typed or primitive item to convert and insert.

        Returns:
            Self: A new ListValueObject containing the inserted item.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = ListValueObject[EvenIntegerValueObject](value=[2, 6])
        assert values.insert(1, 4).to_primitives() == [2, 4, 6]
        ```
        """
        item = from_primitive(value=item, expected_type=self._type)
        updated_value = self._value.copy()
        updated_value.insert(index, item)

        return self.__class__(value=updated_value)

    def replace(self, index: int, item: Any) -> Self:
        """
        Return a new ListValueObject with the item at an index replaced.

        Args:
            index (int): The index to replace.
            item (Any): The typed or primitive item to convert and store.

        Raises:
            IndexError: If the index is outside the list bounds.

        Returns:
            Self: A new ListValueObject containing the replacement item.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = ListValueObject[EvenIntegerValueObject](value=[2, 6])
        assert values.replace(1, four).to_primitives() == [2, 4]
        ```
        """
        item = from_primitive(value=item, expected_type=self._type)
        updated_value = self._value.copy()
        try:
            updated_value[index] = item

        except IndexError as error:
            self._raise_index_error(index=index, error=error)

        return self.__class__(value=updated_value)

    def remove_at(self, index: int) -> Self:
        """
        Return a new ListValueObject without the item at an index.

        Args:
            index (int): The index of the item to remove.

        Raises:
            IndexError: If the index is outside the list bounds.

        Returns:
            Self: A new ListValueObject without the indexed item.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        values = ListValueObject[int](value=[1, 2, 3])
        assert values.remove_at(1).value == [1, 3]
        ```
        """
        updated_value = self._value.copy()
        try:
            del updated_value[index]

        except IndexError as error:
            self._raise_index_error(index=index, error=error)

        return self.__class__(value=updated_value)

    def delete(self, *, item: Any) -> Self:
        """
        Returns a new ListValueObject with the first occurrence of a typed or primitive item deleted.

        Args:
            item (Any): The typed or primitive item to convert and delete.

        Raises:
            ValueError: If the item is not in the list.

        Returns:
            Self: A new ListValueObject with the item deleted.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3, 2])
        new_sequence = sequence.delete(item=2)
        print(new_sequence)
        print(id(sequence) == id(new_sequence))
        # >>> [1, 3, 2]
        # >>> False
        ```
        """
        item = from_primitive(value=item, expected_type=self._type)
        items = self._value.copy()

        try:
            items.remove(item)

        except ValueError:
            self._raise_value_not_found_when_deleting(value=item)

        return self.__class__(value=items)

    def _raise_value_not_found_when_deleting(self, value: Any) -> NoReturn:
        """
        Raises a ValueError if the item to be deleted is not found.

        Args:
            value (Any): The item to be deleted.

        Raises:
            ValueError: If the item is not found.
        """
        raise ValueError(f'ListValueObject item <<<{value}>>> not found in the list when attempting to delete it.')

    def _raise_index_error(self, *, index: int | slice, error: IndexError) -> NoReturn:
        """
        Re-raise an index error produced by a list operation.

        Args:
            index: Invalid list index.
            error: Native index error to raise by default.

        Raises:
            IndexError: Always.
        """
        _ = index
        raise error

    def _raise_value_not_found_when_indexing(self, *, value: Any, error: ValueError) -> NoReturn:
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

    def delete_all(self, *, items: list[Any]) -> Self:
        """
        Returns a new ListValueObject with all occurrences of typed or primitive items deleted.

        Args:
            items (list[Any]): The typed or primitive items to convert and delete.

        Raises:
            ValueError: If any item is not in the list.

        Returns:
            Self: A new ListValueObject with the items deleted.

        Example:
        ```python
        from value_object_pattern.models.collections import ListValueObject


        class IntListValueObject(ListValueObject[int]):
            pass


        sequence = IntListValueObject(value=[1, 2, 3, 2, 4])
        new_sequence = sequence.delete_all(items=[2, 4])
        print(new_sequence)
        print(id(sequence) == id(new_sequence))
        # >>> [1, 3]
        # >>> False
        ```
        """
        items = [from_primitive(value=item, expected_type=self._type) for item in items]
        new_list = [item for item in self._value if item not in items]

        for item in items:
            if item not in self._value:
                self._raise_value_not_found_when_deleting(value=item)

        return self.__class__(value=new_list)

    def _type_label(self) -> str:
        """
        Returns a readable label for the configured type, including unions.

        Returns:
            str: The type label.
        """
        origin = get_origin(tp=self._type)
        if origin in (Union, UnionType):
            parts = [self._format_single_type(type=type) for type in get_args(self._type)]
            return ' | '.join(parts)

        return self._format_single_type(type=self._type)

    @staticmethod
    def _format_single_type(*, type: Any) -> str:
        """
        Formats a single type for error messages.

        Args:
            type (Any): The type to format.

        Returns:
            str: The formatted type.
        """
        if type is Any:
            return 'Any'

        if hasattr(type, '__name__'):
            return type.__name__  # type: ignore[ty:unsound-return]

        return str(type).replace('typing.', '')

    @classmethod
    def from_primitives(cls, value: list[Any]) -> Self:
        """
        Creates a ListValueObject from a list of primitives.

        Args:
            value (list[Any]): The list of primitives.

        Returns:
            Self: The created ListValueObject.

        Example:
        ```python
        from value_object_pattern.models import ValueObject
        from value_object_pattern.models.collections import ListValueObject


        class Age(ValueObject[int]):
            pass


        class AgeListValueObject(ListValueObject[Age]):
            pass


        age_list = AgeListValueObject.from_primitives(value=[10, 20, 30])
        print([age.value for age in age_list])
        # >>> [10, 20, 30]
        ```
        """
        if not isinstance(cast(Any, value), list):
            return cls(value=value)

        return cls(value=[from_primitive(value=item, expected_type=cls._type) for item in value])

    def to_primitives(self) -> list[Any]:
        """
        Returns the list as a list of primitives, recursively converting each item.

        Returns:
            list[Any]: List of primitives representation.

        Example:
        ```python
        from value_object_pattern.models import ValueObject
        from value_object_pattern.models.collections import ListValueObject


        class Age(ValueObject[int]):
            pass


        class AgeListValueObject(ListValueObject[Age]):
            pass


        sequence = AgeListValueObject(value=[Age(value=10), Age(value=20)])
        print(sequence.to_primitives())
        # >>> [10, 20]
        ```
        """
        return [to_primitive(value=item) for item in self._value]
