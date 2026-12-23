"""
Shared implementation for typed set value objects.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from collections.abc import Iterator, Set as AbstractSet
from typing import Any, ClassVar, Generic, NoReturn, Self, TypeVar, cast

from value_object_pattern.decorators import validation
from value_object_pattern.models import ValueObject
from value_object_pattern.models.primitive_conversion import from_primitive
from value_object_pattern.models.type_matching import matches_expected_type

from ._collection_support import format_type_argument, is_type_argument

T = TypeVar('T', bound=Any)


class _SetValueObjectBase(ValueObject[AbstractSet[T]], Generic[T]):  # noqa: UP046
    """
    Share validation, conversion, reads, and persistent set operations.

    Concrete public subclasses configure the accepted and stored set type and expose
    the matching primitive and public value shapes.
    """

    _type: Any
    _set_type: ClassVar[type[set[Any]] | type[frozenset[Any]]]
    _collection_name: ClassVar[str] = '_SetValueObjectBase'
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
        Ensure the generic item argument is type-like.

        Args:
            value: Generic item argument.
        """
        if not is_type_argument(value=value):
            cls._raise_type_argument_is_not_type(value=value)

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
        Raise the missing generic-argument error.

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
    def __init__(self, *, value: AbstractSet[Any], title: str | None = None, parameter: str | None = None) -> None:
        """
        Convert, validate, and snapshot a concrete set value.

        Args:
            value: Typed or primitive set items.
            title: Title used in validation errors. Defaults to None.
            parameter: Parameter used in validation errors. Defaults to None.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = SetValueObject[EvenIntegerValueObject](value={2, four})
        assert values.value == {EvenIntegerValueObject(value=2), four}
        ```
        """
        raw_value = value
        try:
            if isinstance(value, self._set_type):
                value = self._set_type(from_primitive(value=item, expected_type=self._type) for item in value)

        except Exception as error:
            self._redact_secret_error(error=error, value=raw_value)
            raise

        super().__init__(value=cast(AbstractSet[T], value), title=title, parameter=parameter)

    @classmethod
    def __class_getitem__(cls, item: Any) -> Any:
        """
        Return a cached runtime class for one item type.

        Args:
            item: Item type argument.

        Returns:
            Any: Parameterized runtime class.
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
                    '_is_parameterized_set_value_object': True,
                    '_inline_parameterization': (cls, item),
                    '_type': type_argument,
                },
            )

        return cls._runtime_classes[key]

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Validate parameterization of public and named subclasses.

        Args:
            **kwargs: Parent class-hook arguments.
        """
        super().__init_subclass__(**kwargs)

        if cls.__dict__.get('_is_unparameterized_collection_root', False):
            return

        if cls.__dict__.get('_is_parameterized_set_value_object', False):
            return

        if not hasattr(cls, '_type') or cls._type is getattr(cls, '_unparameterized_type_argument', None):
            cls._raise_missing_type_arguments()

    @override
    def _process(self, value: AbstractSet[T]) -> AbstractSet[T]:
        """
        Snapshot a validated value in its configured concrete set type.

        Args:
            value: Validated set value.

        Returns:
            AbstractSet[T]: Canonical set value.
        """
        return self._set_type(super()._process(value=value))

    def __contains__(self, item: Any) -> bool:
        """
        Return whether a typed or primitive item is present.

        Args:
            item: Item to find.

        Returns:
            bool: Whether the converted item is present.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert 4 in values
        ```
        """
        return from_primitive(value=item, expected_type=self._type) in self._value

    def __iter__(self) -> Iterator[T]:
        """
        Iterate over stored items.

        Returns:
            Iterator[T]: Set item iterator.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert list(values) == [EvenIntegerValueObject(value=2)]
        ```
        """
        return iter(self._value)

    def __len__(self) -> int:
        """
        Return the number of unique items.

        Returns:
            int: Set size.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert len(values) == 2
        ```
        """
        return len(self._value)

    def __or__(self, other: object) -> Self:
        """
        Return the union with a compatible set operand.

        Args:
            other: Set operand.

        Returns:
            Self: Union, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return self.union(values=cast(AbstractSet[Any] | ValueObject[Any], other))

    def __and__(self, other: object) -> Self:
        """
        Return the intersection with a compatible set operand.

        Args:
            other: Set operand.

        Returns:
            Self: Intersection, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return self.intersection(values=cast(AbstractSet[Any] | ValueObject[Any], other))

    def __sub__(self, other: object) -> Self:
        """
        Return the difference with a compatible set operand.

        Args:
            other: Set operand.

        Returns:
            Self: Difference, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return self.difference(values=cast(AbstractSet[Any] | ValueObject[Any], other))

    def __xor__(self, other: object) -> Self:
        """
        Return the symmetric difference with a compatible set operand.

        Args:
            other: Set operand.

        Returns:
            Self: Symmetric difference, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return self.symmetric_difference(values=cast(AbstractSet[Any] | ValueObject[Any], other))

    def __lt__(self, other: object) -> bool:
        """
        Return whether this value is a proper subset.

        Args:
            other: Set operand.

        Returns:
            bool: Comparison result, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return set(self._value) < set(self._convert_operand(values=other))

    def __le__(self, other: object) -> bool:
        """
        Return whether this value is a subset.

        Args:
            other: Set operand.

        Returns:
            bool: Comparison result, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return set(self._value) <= set(self._convert_operand(values=other))

    def __gt__(self, other: object) -> bool:
        """
        Return whether this value is a proper superset.

        Args:
            other: Set operand.

        Returns:
            bool: Comparison result, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return set(self._value) > set(self._convert_operand(values=other))

    def __ge__(self, other: object) -> bool:
        """
        Return whether this value is a superset.

        Args:
            other: Set operand.

        Returns:
            bool: Comparison result, or NotImplemented for unsupported operands.
        """
        if not self._is_set_operand(value=other):
            return NotImplemented

        return set(self._value) >= set(self._convert_operand(values=other))

    @validation(order=0)
    def _ensure_value_is_expected_set(self, value: AbstractSet[Any]) -> None:
        """
        Ensure the outer value is the configured concrete set type.

        Args:
            value: Value to validate.

        Raises:
            TypeError: If value is not the configured concrete set type.
        """
        if not isinstance(value, self._set_type):
            self._raise_value_is_not_expected_set(value=value)

    def _raise_value_is_not_expected_set(self, value: Any) -> NoReturn:
        """
        Raise the configured outer-set type error.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'{self._collection_name} value <<<{value}>>> must be a {self._set_type.__name__}. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_items_are_of_type(self, value: AbstractSet[T]) -> None:
        """
        Ensure every item matches the declared item type.

        Args:
            value: Value to validate.

        Raises:
            TypeError: If an item does not match the declared item type.
        """
        if self._type is Any:
            return

        for item in value:
            if not matches_expected_type(value=item, expected_type=self._type):
                self._raise_item_is_not_of_type(value=item)

    def _raise_item_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raise an invalid item-type error.

        Args:
            value: Invalid item.

        Raises:
            TypeError: Always.
        """
        type_label = self._format_type_argument(type_argument=self._type)
        raise TypeError(f'{self._collection_name} item <<<{value}>>> must be of type <<<{type_label}>>>. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    def is_empty(self) -> bool:
        """
        Return whether no items are stored.

        Returns:
            bool: Whether the set is empty.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        assert SetValueObject[EvenIntegerValueObject](value=set()).is_empty()
        ```
        """
        return not self._value

    def union(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> Self:
        """
        Return a new value containing the set union.

        Args:
            values: Compatible set operand.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert values.union(values={4}).to_primitives() == {2, 4}
        ```
        """
        return self._new(items=set(self._value).union(self._convert_operand(values=values)))

    def intersection(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> Self:
        """
        Return a new value containing the set intersection.

        Args:
            values: Compatible set operand.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert values.intersection(values={4, 6}).to_primitives() == {4}
        ```
        """
        return self._new(items=set(self._value).intersection(self._convert_operand(values=values)))

    def difference(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> Self:
        """
        Return a new value containing the set difference.

        Args:
            values: Compatible set operand.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert values.difference(values={4}).to_primitives() == {2}
        ```
        """
        return self._new(items=set(self._value).difference(self._convert_operand(values=values)))

    def symmetric_difference(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> Self:
        """
        Return a new value containing the symmetric difference.

        Args:
            values: Compatible set operand.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert values.symmetric_difference(values={4, 6}).to_primitives() == {2, 6}
        ```
        """
        return self._new(items=set(self._value).symmetric_difference(self._convert_operand(values=values)))

    def isdisjoint(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> bool:
        """
        Return whether this value is disjoint from an operand.

        Args:
            values: Compatible set operand.

        Returns:
            bool: Whether the sets are disjoint.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert values.isdisjoint(values={4})
        ```
        """
        return self._value.isdisjoint(self._convert_operand(values=values))

    def issubset(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> bool:
        """
        Return whether this value is a subset of an operand.

        Args:
            values: Compatible set operand.

        Returns:
            bool: Whether this value is a subset.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert values.issubset(values={2, 4})
        ```
        """
        return set(self._value).issubset(self._convert_operand(values=values))

    def issuperset(self, *, values: AbstractSet[Any] | ValueObject[Any]) -> bool:
        """
        Return whether this value is a superset of an operand.

        Args:
            values: Compatible set operand.

        Returns:
            bool: Whether this value is a superset.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert values.issuperset(values={2})
        ```
        """
        return set(self._value).issuperset(self._convert_operand(values=values))

    def add(self, *, item: Any) -> Self:
        """
        Return a new value with one converted item added.

        Args:
            item: Typed or primitive item.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert values.add(item=4).to_primitives() == {2, 4}
        ```
        """
        converted_item = cast(T, from_primitive(value=item, expected_type=self._type))
        return self._new(items=(*self._value, converted_item))

    def update(self, *, items: AbstractSet[Any] | ValueObject[Any]) -> Self:
        """
        Return a new value with converted items added.

        Args:
            items: Compatible set operand.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert values.update(items={4, 6}).to_primitives() == {2, 4, 6}
        ```
        """
        return self.union(values=items)

    def remove(self, *, item: Any) -> Self:
        """
        Return a new value without one converted item.

        Args:
            item: Typed or primitive item.

        Raises:
            KeyError: If the converted item is absent.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert values.remove(item=2).to_primitives() == {4}
        ```
        """
        converted_item = cast(T, from_primitive(value=item, expected_type=self._type))
        values = set(self._value)
        try:
            values.remove(converted_item)

        except KeyError as error:
            self._raise_item_not_found(item=converted_item, error=error)

        return self._new(items=values)

    def _raise_item_not_found(self, *, item: Any, error: KeyError) -> NoReturn:
        """
        Re-raise the missing-item error produced by remove.

        Args:
            item: Missing converted item.
            error: Native key error.

        Raises:
            KeyError: Always.
        """
        _ = item
        raise error

    def discard(self, *, item: Any) -> Self:
        """
        Return a new value without one converted item when present.

        Args:
            item: Typed or primitive item.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2})
        assert values.discard(item=4).to_primitives() == {2}
        ```
        """
        converted_item = cast(T, from_primitive(value=item, expected_type=self._type))
        values = set(self._value)
        values.discard(converted_item)
        return self._new(items=values)

    @staticmethod
    def _is_set_operand(*, value: object) -> bool:
        """
        Return whether a value can be used as a set operand.

        Args:
            value: Candidate operand.

        Returns:
            bool: Whether the value is a set or a value object wrapping a set.
        """
        return isinstance(value, AbstractSet) or (
            isinstance(value, ValueObject) and isinstance(value._value, AbstractSet)
        )

    def _convert_operand(self, *, values: object) -> frozenset[T]:
        """
        Validate a set operand and convert its items.

        Args:
            values: Set operand or value object wrapping a set.

        Raises:
            TypeError: If the operand is not a set.

        Returns:
            frozenset[T]: Converted items.
        """
        if isinstance(values, ValueObject) and isinstance(values._value, AbstractSet):
            raw_values = values._value

        elif isinstance(values, AbstractSet):
            raw_values = values

        else:
            self._raise_operand_is_not_set(values=values)

        return frozenset(cast(T, from_primitive(value=item, expected_type=self._type)) for item in raw_values)

    def _raise_operand_is_not_set(self, *, values: object) -> NoReturn:
        """
        Raise the invalid set-operand error.

        Args:
            values: Invalid set operand.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'{self._collection_name} operand <<<{values}>>> must be a set or frozen set. Got <<<{type(values).__name__}>>> type.')  # noqa: E501  # fmt: skip

    def _new(self, *, items: Any) -> Self:
        """
        Return a new value object storing items in the configured set type.

        Args:
            items: Converted items.

        Returns:
            Self: New value object.
        """
        return self.__class__(value=self._set_type(items))

    @classmethod
    def from_primitives(cls, value: AbstractSet[Any]) -> Self:
        """
        Construct a set value object from primitive items.

        Args:
            value: Primitive concrete set.

        Returns:
            Self: Converted value object.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject].from_primitives(value={2, 4})
        assert values.to_primitives() == {2, 4}
        ```
        """
        if not isinstance(value, cls._set_type):
            return cls(value=value)

        converted = (from_primitive(value=item, expected_type=cls._type) for item in value)
        return cls(value=cls._set_type(converted))
