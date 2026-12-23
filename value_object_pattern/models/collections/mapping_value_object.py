"""
Value object for typed mapping values.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from collections.abc import ItemsView, Iterator, KeysView, Mapping, ValuesView
from types import MappingProxyType
from typing import Any, ClassVar, Generic, NoReturn, Self, TypeVar, cast

from value_object_pattern.decorators import validation
from value_object_pattern.models import ValueObject
from value_object_pattern.models.primitive_conversion import from_primitive, to_primitive
from value_object_pattern.models.type_matching import matches_expected_type

from ._collection_support import format_type_argument, is_type_argument

K = TypeVar('K', bound=Any)
V = TypeVar('V', bound=Any)


class MappingValueObject(ValueObject[Mapping[K, V]], Generic[K, V]):  # noqa: UP046
    """
    Validate a mapping, snapshot it, and expose a read-only mapping value.

    Example:
    ```python
    from value_object_pattern.models.collections import MappingValueObject


    stock = MappingValueObject[str, int](value={'sku-1': 10})
    assert stock['sku-1'] == 10
    assert dict(stock.value) == {'sku-1': 10}
    ```
    """

    _key_type: Any
    _value_type: Any
    _runtime_classes: ClassVar[dict[tuple[Any, Any, Any], type[Any]]] = {}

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
        Ensure a generic mapping argument is a type-like annotation.

        Args:
            value: Generic key or value argument to validate.

        Raises:
            TypeError: If the argument is not type-like.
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
        raise TypeError('MappingValueObject must be parameterized as `MappingValueObject[T, U]`.')

    @classmethod
    def _raise_missing_type_arguments(cls) -> NoReturn:
        """
        Raise the missing generic-argument error for a named subclass.

        Raises:
            TypeError: Always.
        """
        raise TypeError('MappingValueObject must be parameterized, e.g. `MappingValueObject[str, int]`.')

    @classmethod
    def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
        """
        Raise the invalid generic-type-argument error.

        Args:
            value: Invalid type argument.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'MappingValueObject[...] <<<{value}>>> must be a type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @override
    def __init__(self, *, value: Mapping[Any, Any], title: str | None = None, parameter: str | None = None) -> None:
        """
        Create a mapping value object from typed or primitive entries.

        Primitive keys and values are converted to their declared types before validation.

        Args:
            value: Typed or primitive entries to convert, validate, and store.
            title: Title used in validation errors. Defaults to None.
            parameter: Parameter used in validation errors. Defaults to None.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = MappingValueObject[str, EvenIntegerValueObject](value={'raw': 2, 'typed': four})
        assert dict(values.value) == {'raw': EvenIntegerValueObject(value=2), 'typed': four}
        ```
        """
        raw_value = value
        try:
            if isinstance(value, Mapping):
                value = {
                    from_primitive(value=key, expected_type=self._key_type): from_primitive(
                        value=item,
                        expected_type=self._value_type,
                    )
                    for key, item in value.items()
                }

        except Exception as error:
            self._redact_secret_error(error=error, value=raw_value)
            raise

        super().__init__(value=cast(Mapping[K, V], value), title=title, parameter=parameter)

    @classmethod
    def __class_getitem__(cls, item: Any) -> Any:
        """
        Return a cached parameterized MappingValueObject class.

        Args:
            item: Key and value type arguments.

        Returns:
            Any: A parameterized MappingValueObject class.
        """
        type_arguments = item if isinstance(item, tuple) else (item,)
        if len(type_arguments) != 2:
            cls._raise_invalid_type_argument_count()

        key_type, value_type = type_arguments
        cls._ensure_type_argument_is_type(value=key_type)
        cls._ensure_type_argument_is_type(value=value_type)

        key = (cls, key_type, value_type)
        if key not in cls._runtime_classes:
            arguments_label = ', '.join(
                cls._format_type_argument(type_argument=argument) for argument in type_arguments
            )
            cls._runtime_classes[key] = type(
                f'{cls.__name__}[{arguments_label}]',
                (cls,),
                {
                    '_is_parameterized_mapping_value_object': True,
                    '_inline_parameterization': (cls, item),
                    '_key_type': key_type,
                    '_value_type': value_type,
                },
            )

        return cls._runtime_classes[key]

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Capture key and value types declared by a named subclass.

        Args:
            **kwargs: Parent class-hook arguments.

        Raises:
            TypeError: If the subclass is not parameterized or an argument is invalid.
        """
        super().__init_subclass__(**kwargs)

        if cls.__dict__.get('_is_parameterized_mapping_value_object', False):
            return

        if not hasattr(cls, '_key_type') or not hasattr(cls, '_value_type'):
            cls._raise_missing_type_arguments()

    @override
    def _process(self, value: Mapping[K, V]) -> Mapping[K, V]:
        """
        Snapshot a validated mapping into a private dictionary.

        Args:
            value: Mapping to process.

        Returns:
            Mapping[K, V]: Dictionary snapshot.
        """
        return dict(super()._process(value=value))

    @override
    @property
    def value(self) -> Mapping[K, V]:
        """
        Return a read-only mapping over a fresh shallow copy.

        Returns:
            Mapping[K, V]: Read-only mapping value.
        """
        return MappingProxyType(dict(self._value))

    def __contains__(self, key: Any) -> bool:
        """
        Return whether a typed or primitive key is present.

        Args:
            key: Key to find.

        Returns:
            bool: Whether the converted key is present.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = MappingValueObject[EvenIntegerValueObject, str](value={2: 'two'})
        assert 2 in values
        ```
        """
        return from_primitive(value=key, expected_type=self._key_type) in self._value

    def __getitem__(self, key: Any) -> V:
        """
        Return the value for a typed or primitive key.

        Args:
            key: Key to retrieve.

        Returns:
            V: Stored value.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        values = MappingValueObject[str, int](value={'a': 1})
        assert values['a'] == 1
        ```
        """
        converted_key = from_primitive(value=key, expected_type=self._key_type)
        try:
            return self._value[converted_key]

        except KeyError as error:
            self._raise_key_not_found(key=converted_key, error=error)

    def __iter__(self) -> Iterator[K]:
        """
        Iterate over mapping keys.

        Returns:
            Iterator[K]: Key iterator.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        values = MappingValueObject[str, int](value={'a': 1, 'b': 2})
        assert list(values) == ['a', 'b']
        ```
        """
        return iter(self._value)

    def __len__(self) -> int:
        """
        Return the number of entries.

        Returns:
            int: Mapping size.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        values = MappingValueObject[str, int](value={'a': 1, 'b': 2})
        assert len(values) == 2
        ```
        """
        return len(self._value)

    def keys(self) -> KeysView[K]:
        """
        Return a read-only key view.

        Returns:
            KeysView[K]: Mapping keys.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        values = MappingValueObject[str, int](value={'a': 1, 'b': 2})
        assert list(values.keys()) == ['a', 'b']
        ```
        """
        return self._value.keys()

    def values(self) -> ValuesView[V]:
        """
        Return a read-only value view.

        Returns:
            ValuesView[V]: Mapping values.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        values = MappingValueObject[str, int](value={'a': 1, 'b': 2})
        assert list(values.values()) == [1, 2]
        ```
        """
        return self._value.values()

    def items(self) -> ItemsView[K, V]:
        """
        Return a read-only item view.

        Returns:
            ItemsView[K, V]: Mapping entries.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        values = MappingValueObject[str, int](value={'a': 1, 'b': 2})
        assert list(values.items()) == [('a', 1), ('b', 2)]
        ```
        """
        return self._value.items()

    @validation(order=0)
    def _ensure_value_is_mapping(self, value: Mapping[Any, Any]) -> None:
        """
        Ensure the outer value implements Mapping.

        Args:
            value: Value to validate.

        Raises:
            TypeError: If value is not a mapping.
        """
        if not isinstance(value, Mapping):
            self._raise_value_is_not_mapping(value=value)

    def _raise_value_is_not_mapping(self, value: Any) -> NoReturn:
        """
        Raise the outer mapping type error.

        Args:
            value: Invalid value.

        Raises:
            TypeError: If value is not a mapping.
        """
        raise TypeError(f'MappingValueObject value <<<{value}>>> must be a mapping. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_keys_are_of_type(self, value: Mapping[K, V]) -> None:
        """
        Ensure every key matches the declared key type.

        Args:
            value: Mapping to validate.

        Raises:
            TypeError: If a key has the wrong type.
        """
        if self._key_type is Any:
            return

        for key in value:
            if not matches_expected_type(value=key, expected_type=self._key_type):
                self._raise_key_is_not_of_type(value=key)

    def _raise_key_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raise an invalid key type error.

        Args:
            value: Invalid key.

        Raises:
            TypeError: If a key has the wrong type.
        """
        type_label = self._format_type_argument(type_argument=self._key_type)
        raise TypeError(f'MappingValueObject key <<<{value}>>> must be of type <<<{type_label}>>>. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=2)
    def _ensure_values_are_of_type(self, value: Mapping[K, V]) -> None:
        """
        Ensure every value matches the declared value type.

        Args:
            value: Mapping to validate.

        Raises:
            TypeError: If a value has the wrong type.
        """
        if self._value_type is Any:
            return

        for item in value.values():
            if not matches_expected_type(value=item, expected_type=self._value_type):
                self._raise_item_is_not_of_type(value=item)

    def _raise_item_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raise an invalid mapping value type error.

        Args:
            value: Invalid mapping value.

        Raises:
            TypeError: If a value has the wrong type.
        """
        type_label = self._format_type_argument(type_argument=self._value_type)
        raise TypeError(f'MappingValueObject item <<<{value}>>> must be of type <<<{type_label}>>>. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    def _raise_key_not_found(self, *, key: Any, error: KeyError) -> NoReturn:
        """
        Re-raise a missing-key error produced by a mapping operation.

        Args:
            key: Missing converted key.
            error: Native key error to raise by default.

        Raises:
            KeyError: Always.
        """
        _ = key
        raise error

    def get(self, *, key: Any, default: Any = None) -> V | None:
        """
        Return a value for a converted key or converted default.

        Args:
            key: Typed or primitive key.
            default: Typed or primitive default.

        Returns:
            V | None: Stored value or default.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = MappingValueObject[EvenIntegerValueObject, EvenIntegerValueObject](value={2: 4})
        assert values.get(key=2) == EvenIntegerValueObject(value=4)
        assert values.get(key=6, default=8) == EvenIntegerValueObject(value=8)
        ```
        """
        converted_key = from_primitive(value=key, expected_type=self._key_type)
        converted_default = None if default is None else from_primitive(value=default, expected_type=self._value_type)
        if converted_default is not None and not matches_expected_type(
            value=converted_default,
            expected_type=self._value_type,
        ):
            self._raise_item_is_not_of_type(value=converted_default)

        return self._value.get(converted_key, cast(V | None, converted_default))

    def set(self, *, key: Any, value: Any) -> Self:
        """
        Return a new mapping with one entry added or replaced.

        Args:
            key: Typed or primitive key.
            value: Typed or primitive value.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = MappingValueObject[str, EvenIntegerValueObject](value={'a': 2})
        assert values.set(key='b', value=4).to_primitives() == {'a': 2, 'b': 4}
        ```
        """
        converted_key = from_primitive(value=key, expected_type=self._key_type)
        converted_value = from_primitive(value=value, expected_type=self._value_type)
        updated = dict(self._value)
        updated[converted_key] = converted_value

        return self.__class__(value=updated)

    def merge(self, *, values: Mapping[Any, Any]) -> Self:
        """
        Return a new mapping with converted entries merged.

        Args:
            values: Mapping entries to merge.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        six = EvenIntegerValueObject(value=6)
        values = MappingValueObject[str, EvenIntegerValueObject](value={'a': 2})
        assert values.merge(values={'b': 4, 'c': six}).to_primitives() == {'a': 2, 'b': 4, 'c': 6}
        ```
        """
        if not isinstance(values, Mapping):
            self._raise_value_is_not_mapping(value=values)

        updated = dict(self._value)
        for key, value in values.items():
            converted_key = from_primitive(value=key, expected_type=self._key_type)
            converted_value = from_primitive(value=value, expected_type=self._value_type)
            updated[converted_key] = converted_value

        return self.__class__(value=updated)

    def delete(self, *, key: Any) -> Self:
        """
        Return a new mapping without one converted key.

        Args:
            key: Typed or primitive key to delete.

        Raises:
            KeyError: If the converted key is absent.

        Returns:
            Self: New value object.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = MappingValueObject[EvenIntegerValueObject, str](value={2: 'two', 4: 'four'})
        assert values.delete(key=2).to_primitives() == {4: 'four'}
        ```
        """
        converted_key = from_primitive(value=key, expected_type=self._key_type)
        updated = dict(self._value)
        try:
            del updated[converted_key]

        except KeyError as error:
            self._raise_key_not_found(key=converted_key, error=error)

        return self.__class__(value=updated)

    def is_empty(self) -> bool:
        """
        Return whether the mapping is empty.

        Returns:
            bool: Whether no entries are stored.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject


        assert MappingValueObject[str, int](value={}).is_empty()
        ```
        """
        return not self._value

    @classmethod
    def from_primitives(cls, value: Any) -> Self:
        """
        Construct a mapping value object from primitive entries.

        Args:
            value: Primitive mapping.

        Returns:
            Self: Converted value object.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = MappingValueObject[str, EvenIntegerValueObject].from_primitives(value={'a': 2})
        assert values.to_primitives() == {'a': 2}
        ```
        """
        if not isinstance(value, Mapping):
            return cls(value=value)

        return cls(
            value={
                from_primitive(value=key, expected_type=cls._key_type): from_primitive(
                    value=item,
                    expected_type=cls._value_type,
                )
                for key, item in value.items()
            }
        )

    def to_primitives(self) -> dict[Any, Any]:
        """
        Convert mapping entries to primitive dictionary values.

        Returns:
            dict[Any, Any]: Primitive mapping.

        Example:
        ```python
        from value_object_pattern.models.collections import MappingValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = MappingValueObject[str, EvenIntegerValueObject](value={'a': 2})
        assert values.to_primitives() == {'a': 2}
        ```
        """
        return {to_primitive(value=key): to_primitive(value=item) for key, item in self._value.items()}
