"""
Value object for typed dictionary values.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from collections.abc import Iterator
from inspect import isclass
from types import UnionType
from typing import (
    Any,
    ClassVar,
    Generic,
    ItemsView,
    KeysView,
    NoReturn,
    Self,
    TypeVar,
    Union,
    ValuesView,
    cast,
    get_args,
    get_origin,
)

from value_object_pattern.decorators import validation
from value_object_pattern.models import ValueObject
from value_object_pattern.models.primitive_conversion import from_primitive, to_primitive
from value_object_pattern.models.type_matching import matches_expected_type

K = TypeVar('K', bound=Any)
V = TypeVar('V', bound=Any)


class DictValueObject(ValueObject[dict[K, V]], Generic[K, V]):  # noqa: UP046
    """
    Validate dictionary values, keys, and items against declared key and value types.

    `DictValueObject[K, V]` behaves like an immutable dictionary wrapper. The input dictionary and the public `.value`
    property are copied at the collection boundary, while nested values are not deep-copied. Read and update helpers
    expose typed keys and values, while primitive keys and values are converted automatically when needed.

    Example:
    ```python
    from value_object_pattern.models.collections import DictValueObject


    class StrIntDict(DictValueObject[str, int]):
        pass


    dictionary = StrIntDict(value={'a': 1, 'b': 2})
    print(dictionary)
    print('a' in dictionary)
    print(list(dictionary))
    # >>> {'a': 1, 'b': 2}
    # >>> True
    # >>> ['a', 'b']
    ```
    """

    _key_type: K
    _value_type: V
    _runtime_classes: ClassVar[dict[tuple[Any, Any, Any], type[Any]]] = {}

    @classmethod
    def _ensure_type_argument_is_type(cls, value: Any) -> None:
        """
        Ensure a generic dictionary argument is a type-like annotation.

        Args:
            value: Generic key or value argument to validate.

        Raises:
            TypeError: If the argument is not type-like.
        """
        if not (
            isinstance(value, TypeVar) or type(value) is type or isclass(object=value) or get_origin(value) is not None
        ):
            cls._raise_type_argument_is_not_type(value=value)

    @classmethod
    def _raise_type_argument_is_not_type(cls, value: Any) -> NoReturn:
        """
        Raise the invalid generic-type-argument error.

        Args:
            value: Invalid type argument.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'DictValueObject[...] <<<{value}>>> must be a type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @classmethod
    def __class_getitem__(cls, item: Any) -> Any:
        """
        Return a cached parameterized DictValueObject class.

        Args:
            item: The type arguments used in `DictValueObject[item]`.

        Returns:
            Any: A parameterized DictValueObject class.
        """
        type_arguments = item if isinstance(item, tuple) else (item,)
        if len(type_arguments) != 2:
            cls._raise_invalid_type_argument_count()

        key_type, value_type = type_arguments
        cls._ensure_type_argument_is_type(value=key_type)
        cls._ensure_type_argument_is_type(value=value_type)

        key = (cls, key_type, value_type)
        if key not in cls._runtime_classes:
            cls._runtime_classes[key] = type(
                f'{cls.__name__}[{cls._type_label(type=key_type)}, {cls._type_label(type=value_type)}]',
                (cls,),
                {
                    '_is_parameterized_dict_value_object': True,
                    '_inline_parameterization': (cls, item),
                    '_key_type': key_type,
                    '_value_type': value_type,
                },
            )

        return cls._runtime_classes[key]

    @classmethod
    def _raise_invalid_type_argument_count(cls) -> NoReturn:
        """
        Raise the invalid generic-argument-count error.

        Raises:
            TypeError: Always.
        """
        raise TypeError('DictValueObject must be parameterised, e.g. `class StrIntDict(DictValueObject[str, int])`.')

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Capture and validate key and value types declared by a subclass.

        Args:
            **kwargs: Keyword arguments forwarded to the parent class hook.

        Raises:
            TypeError: If the key type is not a type-like annotation.
            TypeError: If the value type is not a type-like annotation.
            TypeError: If the subclass is not parameterized with `DictValueObject[K, V]`.
        """
        super().__init_subclass__(**kwargs)

        if cls.__dict__.get('_is_parameterized_dict_value_object', False):
            return

        if not hasattr(cls, '_key_type') or not hasattr(cls, '_value_type'):
            cls._raise_missing_type_arguments()

    @classmethod
    def _raise_missing_type_arguments(cls) -> NoReturn:
        """
        Raise the missing generic-argument error for a named subclass.

        Raises:
            TypeError: Always.
        """
        raise TypeError('DictValueObject must be parameterised, e.g. `class StrIntDict(DictValueObject[str, int])`.')

    @override
    def __init__(self, *, value: dict[Any, Any], title: str | None = None, parameter: str | None = None) -> None:
        """
        Create a dictionary value object from typed or primitive entries.

        Primitive keys and values are converted to their declared types before validation. The input dictionary is
        copied at the collection boundary.

        Args:
            value (dict[Any, Any]): Typed or primitive entries to convert, validate, and store.
            title (str | None, optional): Title used in validation errors. Defaults to None.
            parameter (str | None, optional): Parameter used in validation errors. Defaults to None.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        four = EvenIntegerValueObject(value=4)
        values = DictValueObject[str, EvenIntegerValueObject](value={'raw': 2, 'typed': four})
        assert values.value == {'raw': EvenIntegerValueObject(value=2), 'typed': four}
        ```
        """
        raw_value = value
        try:
            if isinstance(value, dict):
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

        super().__init__(value=cast(dict[K, V], value), title=title, parameter=parameter)

    @override
    def _process(self, value: dict[K, V]) -> dict[K, V]:
        """
        Process a dictionary value and keep a defensive copy of the processed result.

        Args:
            value (dict[K, V]): The dictionary to process.

        Returns:
            dict[K, V]: A copied processed dictionary.
        """
        return super()._process(value=value).copy()

    @override
    @property
    def value(self) -> dict[K, V]:
        """
        Return a shallow copy of the wrapped dictionary.

        Returns:
            dict[K, V]: A copy that cannot mutate the stored collection.
        """
        return self._value.copy()

    def __contains__(self, key: Any) -> bool:
        """
        Returns True if the value object value contains the item, otherwise False.

        Args:
            item (Any): The item to check.

        Returns:
            bool: True if the value object value contains the item, otherwise False.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print('a' in dictionary)
        # >>> True
        ```
        """
        key = from_primitive(value=key, expected_type=self._key_type)

        return key in self._value

    def __iter__(self) -> Iterator[K]:
        """
        Returns an iterator over the keys of the value object value.

        Returns:
            Iterator[K]: An iterator over the keys of the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(list(dictionary))
        # >>> ['a', 'b']
        ```
        """
        return iter(self._value)

    def __reversed__(self) -> Iterator[K]:
        """
        Returns a reversed iterator over the keys of the value object value.

        Returns:
            Iterator[K]: A reversed iterator over the keys of the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(list(dictionary))
        # >>> ['b', 'a']
        ```
        """
        return reversed(self._value)

    def __len__(self) -> int:
        """
        Returns the length of the value object value.

        Returns:
            int: The length of the value object value.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(len(dictionary))
        # >>> 2
        ```
        """
        return len(self._value)

    def __getitem__(self, key: Any) -> V:
        """
        Returns the value for the specified key, converting primitive keys when needed.

        Args:
            key (Any): The key or primitive key to get the value for.

        Raises:
            KeyError: If the key is not found.

        Returns:
            V: The value for the specified key.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(dictionary['a'])
        # >>> 1
        ```
        """
        key = from_primitive(value=key, expected_type=self._key_type)

        try:
            return self._value[key]

        except KeyError as error:
            self._raise_key_not_found(key=key, error=error)

    def items(self) -> ItemsView[K, V]:
        """
        Returns a view object that displays a list of dictionary's (key, value) tuple pairs.

        Returns:
            ItemsView[K, V]: A view object of the dictionary's items.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(list(dictionary.items()))
        # >>> [('a', 1), ('b', 2)]
        ```
        """
        return self._value.items()

    def keys(self) -> KeysView[K]:
        """
        Returns a view object that displays a list of all the keys in the dictionary.

        Returns:
            KeysView[K]: A view object of the dictionary's keys.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(list(dictionary.keys()))
        # >>> ['a', 'b']
        ```
        """
        return self._value.keys()

    def values(self) -> ValuesView[V]:
        """
        Returns a view object that displays a list of all the values in the dictionary.

        Returns:
            ValuesView[V]: A view object of the dictionary's values.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(list(dictionary.values()))
        # >>> [1, 2]
        ```
        """
        return self._value.values()

    @validation(order=0)
    def _ensure_value_is_from_dict(self, value: dict[Any, Any]) -> None:
        """
        Ensures the value object `value` is a dict.

        Args:
            value (dict[Any, Any]): The provided value.

        Raises:
            TypeError: If the `value` is not a dict.
        """
        if not isinstance(value, dict):
            self._raise_not_is_not_dict(value)

    def _raise_not_is_not_dict(self, value: Any) -> NoReturn:
        """
        Raises a TypeError if the value object `value` is not a dict.

        Args:
            value (Any): The provided value.

        Raises:
            TypeError: If the `value` is not a dict.
        """
        raise TypeError(f'DictValueObject value <<<{value}>>> must be a dict. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_keys_is_of_type(self, value: dict[K, V]) -> None:
        """
        Ensures the value object `value` is of type `K`.

        Args:
            value (dict[K, V]): The provided value.

        Raises:
            TypeError: If the `value` is not of type `K`.
        """
        if self._key_type is Any:
            return

        for key in value.keys():  # noqa: SIM118
            if not matches_expected_type(value=key, expected_type=self._key_type):
                self._raise_key_is_not_of_type(value=key)

    def _raise_key_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raises a TypeError if the value object `value` is not of type `K`.

        Args:
            value (Any): The provided value.

        Raises:
            TypeError: If the `value` is not of type `K`.
        """
        raise TypeError(f'DictValueObject value <<<{value}>>> must be of type <<<{self._type_label(type=self._key_type)}>>> type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @validation(order=2)
    def _ensure_value_is_of_type(self, value: dict[K, V]) -> None:
        """
        Ensures the value object `value` is of type `V`.

        Args:
            value (dict[K, V]): The provided value.

        Raises:
            TypeError: If the `value` is not of type `V`.
        """
        if self._value_type is Any:
            return

        for item in value.values():
            if not matches_expected_type(value=item, expected_type=self._value_type):
                self._raise_value_is_not_of_type(value=item)

    def _raise_value_is_not_of_type(self, value: Any) -> NoReturn:
        """
        Raises a TypeError if the value object `value` is not of type `V`.

        Args:
            value (Any): The provided value.

        Raises:
            TypeError: If the `value` is not of type `V`.
        """
        raise TypeError(f'DictValueObject value <<<{value}>>> must be of type <<<{self._type_label(type=self._value_type)}>>> type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    def _raise_key_not_found(self, *, key: Any, error: KeyError) -> NoReturn:
        """
        Re-raise a missing-key error produced by a dictionary operation.

        Args:
            key: Missing converted key.
            error: Native key error to raise by default.

        Raises:
            KeyError: Always.
        """
        _ = key
        raise error

    def get(self, *, key: Any, default: V | None = None) -> V | None:
        """
        Returns the value for the specified key or primitive key if it is in the dictionary, else default.

        Args:
            key (Any): The key or primitive key to get the value for.
            default (V | None, optional): The default value to return if the key is not found. Defaults to None.

        Returns:
            V | None: The value for the specified key if key is in dictionary, else default.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(dictionary.get(key='c', default=3))
        # >>> 3
        ```
        """
        key = from_primitive(value=key, expected_type=self._key_type)

        if default is not None and not matches_expected_type(value=default, expected_type=self._value_type):
            self._raise_value_is_not_of_type(value=default)

        return self._value.get(key, default)

    def set(self, *, key: Any, value: Any) -> Self:
        """
        Returns a new DictValueObject with a key and value added or replaced.

        Primitive keys and values are converted to the declared types before the new dictionary is validated.

        Args:
            key (Any): The typed or primitive key to add or replace.
            value (Any): The typed or primitive value to add or replace.

        Raises:
            TypeError: If the converted key or value does not match the declared types.

        Returns:
            Self: A new DictValueObject containing the key and value.

        Example:
        ```python
        from value_object_pattern.models import ValueObject
        from value_object_pattern.models.collections import DictValueObject


        class Age(ValueObject[int]):
            pass


        class AgeDict(DictValueObject[str, Age]):
            pass


        dictionary = AgeDict(value={'alice': Age(value=30)})
        updated_dictionary = dictionary.set(key='bob', value=25)
        print(updated_dictionary['bob'])
        # >>> 25
        ```
        """
        key = from_primitive(value=key, expected_type=self._key_type)
        value = from_primitive(value=value, expected_type=self._value_type)

        updated_value = self._value.copy()
        updated_value[key] = value

        return self.__class__(value=updated_value)

    def merge(self, *, values: dict[Any, Any]) -> Self:
        """
        Return a new DictValueObject with typed or primitive entries merged into it.

        Existing keys are replaced using normal dictionary update semantics.

        Args:
            values (dict[Any, Any]): The typed or primitive keys and values to merge.

        Raises:
            TypeError: If `values` is not a dictionary or an entry cannot be converted to its declared type.

        Returns:
            Self: A new DictValueObject containing the merged entries.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        six = EvenIntegerValueObject(value=6)
        values = DictValueObject[str, EvenIntegerValueObject](value={'a': 2})
        assert values.merge(values={'b': 4, 'c': six}).to_primitives() == {'a': 2, 'b': 4, 'c': 6}
        ```
        """
        if not isinstance(values, dict):
            self._raise_not_is_not_dict(value=values)

        updated_value = self._value.copy()
        for key, item in values.items():
            key = from_primitive(value=key, expected_type=self._key_type)
            item = from_primitive(value=item, expected_type=self._value_type)
            updated_value[key] = item

        return self.__class__(value=updated_value)

    def delete(self, *, key: Any) -> Self:
        """
        Returns a new DictValueObject with the specified key deleted.

        Primitive keys are converted to the declared key type before deletion.

        Args:
            key (Any): The typed or primitive key to delete.

        Raises:
            KeyError: If the key is not in the dictionary.

        Returns:
            Self: A new DictValueObject without the specified key.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        updated_dictionary = dictionary.delete(key='a')
        print(updated_dictionary)
        # >>> {'b': 2}
        ```
        """
        key = from_primitive(value=key, expected_type=self._key_type)

        updated_value = self._value.copy()
        try:
            del updated_value[key]

        except KeyError as error:
            self._raise_key_not_found(key=key, error=error)

        return self.__class__(value=updated_value)

    def is_empty(self) -> bool:
        """
        Returns True if the value object value is empty, otherwise False.

        Returns:
            bool: True if the value object value is empty, otherwise False.

        Example:
        ```python
        from value_object_pattern.models.collections import DictValueObject


        class StrIntDict(DictValueObject[str, int]):
            pass


        dictionary = StrIntDict(value={'a': 1, 'b': 2})
        print(dictionary.is_empty())
        # >>> False
        ```
        """
        return not self._value

    @staticmethod
    def _type_label(*, type: Any) -> str:
        """
        Returns a readable label for the configured type, including unions.

        Args:
            type (Any): The type to format.

        Returns:
            str: The type label.
        """
        origin = get_origin(tp=type)
        if origin in (Union, UnionType):
            parts = [DictValueObject._format_single_type(type=allowed) for allowed in get_args(type)]
            return ' | '.join(parts)

        return DictValueObject._format_single_type(type=type)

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
    def from_primitives(cls, value: dict[Any, Any]) -> Self:
        """
        Creates a DictValueObject from a dictionary of primitives.

        Args:
            value (dict[Any, Any]): The dictionary of primitives.

        Returns:
            Self: The created DictValueObject.

        Raises:
            TypeError: If the `value` is not a dict.

        Example:
        ```python
        from value_object_pattern.models import ValueObject
        from value_object_pattern.models.collections import DictValueObject


        class Age(ValueObject[int]):
            pass


        class StrAgeDict(DictValueObject[str, Age]):
            pass


        dictionary = StrAgeDict.from_primitives(value={'john': 30, 'jane': 25})
        print({key: age.value for key, age in dictionary.items()})
        # >>> {'john': 30, 'jane': 25}
        ```
        """
        if not isinstance(cast(Any, value), dict):
            return cls(value=value)

        dictionary: dict[Any, Any] = {}

        for key, item in value.items():
            primitive_key = from_primitive(value=key, expected_type=cls._key_type)
            primitive_value = from_primitive(value=item, expected_type=cls._value_type)
            dictionary[primitive_key] = primitive_value

        return cls(value=dictionary)

    def to_primitives(self) -> dict[Any, Any]:
        """
        Returns the dictionary as a dictionary of primitives, recursively converting each key and value.

        Returns:
            dict[Any, Any]: Dictionary of primitives representation.

        Example:
        ```python
        from value_object_pattern.models import ValueObject
        from value_object_pattern.models.collections import DictValueObject


        class Age(ValueObject[int]):
            pass


        class StrAgeDict(DictValueObject[str, Age]):
            pass


        dictionary = StrAgeDict(value={'john': Age(value=30), 'jane': Age(value=25)})
        print(dictionary.to_primitives())
        # >>> {'john': 30, 'jane': 25}
        ```
        """
        dictionary: dict[Any, Any] = {}
        for key, value in self._value.items():
            primitive_key = to_primitive(value=key)
            primitive_value = to_primitive(value=value)
            dictionary[primitive_key] = primitive_value

        return dictionary
