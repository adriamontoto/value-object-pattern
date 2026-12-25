"""
Base contract for immutable, validated value objects.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from abc import ABC
from builtins import type as builtins_type
from copy import deepcopy
from re import escape, sub
from typing import Any, Callable, ClassVar, Generic, TypeVar, get_args

from ._hashing import make_hashable
from ._secret_redaction import contains_secret_type, redact_error

T = TypeVar('T')

_CACHE_ATTRIBUTE_NAMES = {
    '_is_process': '_cached_process_methods',
    '_is_validation': '_cached_validation_methods',
}


def _restore_value_object(cls: builtins_type[Any], type_argument: Any, is_inline: bool) -> Any:
    """
    Create an empty instance for `pickle`, which then restores its state.

    Args:
        cls: Concrete class, or the generic class of an inline class such as `ListValueObject[int]`.
        type_argument: Type argument of an inline class.
        is_inline: Whether `cls` must be parameterized with `type_argument`.

    Returns:
        Any: Instance without state.
    """
    if is_inline:
        parameterized: Any = cls[type_argument]
        cls = parameterized if isinstance(parameterized, builtins_type) else parameterized._runtime_class()

    return cls.__new__(cls)


class ValueObject(ABC, Generic[T]):  # noqa: UP046
    """
    Store a single immutable value after running validation and processing hooks.

    Subclasses declare their wrapped type with `ValueObject[T]`. Validation methods decorated with `@validation` run
    before the value is stored, and processing methods decorated with `@process` can normalize the value after
    validation. Instances compare by concrete class and wrapped value, expose the raw value through `.value`, and reject
    attribute mutation after construction. Decorated hooks are cached per concrete class; subclasses that modify hooks
    at runtime can set `_cache_decorated_methods = False` to rediscover them for each construction.

    ***This class is abstract and should not be instantiated directly***.

    Example:
    ```python
    from value_object_pattern import ValueObject


    class IntegerValueObject(ValueObject[int]):
        pass


    integer = IntegerValueObject(value=10)
    print(repr(integer))
    # >>> IntegerValueObject(value=10)
    ```
    """

    __slots__ = ('_early_processed', '_parameter', '_title', '_value')
    __match_args__ = ('_early_processed', '_parameter', '_title', '_value')

    _value: T
    _title: str
    _parameter: str
    _early_processed: T | None
    _cache_decorated_methods: ClassVar[bool] = True
    _cached_process_methods: ClassVar[tuple[Callable[..., Any], ...] | None] = None
    _cached_validation_methods: ClassVar[tuple[Callable[..., Any], ...] | None] = None

    def __init__(self, *, value: T, title: str | None = None, parameter: str | None = None) -> None:
        """
        Create a value object from `value`.

        `title` and `parameter` customize validation error messages. By default, `title` is the class name and
        `parameter` is `"value"`. The constructor validates metadata, executes decorated validation hooks, executes
        decorated process hooks, then stores the final value immutably.

        Args:
            value: Value to validate, process, and store.
            title: Name used in validation errors. Defaults to the concrete class name.
            parameter: Parameter name used in validation errors. Defaults to `"value"`.

        Raises:
            TypeError: If the title is not a string.
            ValueError: If the title is an empty string.
            ValueError: If the title contains leading or trailing whitespaces.
            TypeError: If the parameter is not a string.
            ValueError: If the parameter is an empty string.
            ValueError: If the parameter contains leading or trailing whitespaces.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(repr(integer))
        # >>> IntegerValueObject(value=10)
        ```
        """
        if title is None:
            title = self.__class__.__name__

        if type(title) is not str:
            raise TypeError(f'ValueObject title <<<{title}>>> must be a string. Got <<<{type(title).__name__}>>> instead.')  # noqa: E501  # fmt: skip

        if title == '':
            raise ValueError(f'ValueObject title <<<{title}>>> must not be an empty string.')  # noqa: E501  # fmt: skip

        if title.strip() != title:
            raise ValueError(f'ValueObject title <<<{title}>>> contains leading or trailing whitespaces. Only trimmed values are allowed.')  # noqa: E501  # fmt: skip

        if parameter is None:
            parameter = 'value'

        if type(parameter) is not str:
            raise TypeError(f'ValueObject parameter <<<{parameter}>>> must be a string. Got <<<{type(parameter).__name__}>>> instead.')  # noqa: E501  # fmt: skip

        if parameter == '':
            raise ValueError(f'ValueObject parameter <<<{parameter}>>> must not be an empty string.')  # noqa: E501  # fmt: skip

        if parameter.strip() != parameter:
            raise ValueError(f'ValueObject parameter <<<{parameter}>>> contains leading or trailing whitespaces. Only trimmed values are allowed.')  # noqa: E501  # fmt: skip

        object.__setattr__(self, '_title', title)
        object.__setattr__(self, '_parameter', parameter)
        object.__setattr__(self, '_early_processed', None)

        try:
            self._validate(value=value)
            processed_value = self._process(value=value) if self._early_processed is None else self._early_processed

        except Exception as error:
            self._redact_secret_error(error=error, value=value)
            raise

        object.__setattr__(self, '_value', processed_value)

    @override
    def __repr__(self) -> str:
        """
        Returns a detailed string representation of the value object.

        Returns:
            str: A string representation of the value object in the format 'ClassName(value=value)'.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(repr(integer))
        # >>> IntegerValueObject(value=10)
        ```
        """
        return f'{self.__class__.__name__}(value={self._resolved_value_for_display()!r})'

    @override
    def __str__(self) -> str:
        """
        Returns a simple string representation of the value object.

        Returns:
            str: The string representation of the value object value.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(integer)
        # >>> 10
        ```
        """
        return str(object=self._resolved_value_for_display())

    @override
    def __hash__(self) -> int:
        """
        Return a hash of the wrapped value, including nested collection contents.

        Lists and tuples are hashed in order; mappings and sets are hashed independently of iteration order. Nested
        collections are handled recursively. The hash can change when wrapped contents change, so do not mutate them
        while the value object is used as a set member or dictionary key. Hashes can collide and are not stable across
        Python processes.

        Returns:
            int: In-process hash of the wrapped value.

        Raises:
            TypeError: If a traversed collection is cyclic or a contained value is unhashable.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(hash(integer))
        # >>> 10
        ```
        """
        return hash(make_hashable(self._value))

    @override
    def __eq__(self, other: object) -> bool:
        """
        Check if the value object is equal to another value object.

        Args:
            other (object): Object to compare.

        Returns:
            bool: True if both objects are equal, otherwise False.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer_a = IntegerValueObject(value=10)
        integer_b = IntegerValueObject(value=16)
        print(integer_a == integer_b)
        # >>> False
        ```
        """
        if not isinstance(other, self.__class__):
            return NotImplemented

        return self._value == other.value

    @override
    def __setattr__(self, key: str, value: T) -> None:
        """
        Prevents modification or addition of attributes in the value object.

        Args:
            key (str): The name of the attribute.
            value (T): The value to be assigned to the attribute.

        Raises:
            AttributeError: If there is an attempt to modify an existing attribute.
            AttributeError: If there is an attempt to add a new attribute.
        """
        public_key = key.replace('_', '')
        public_slots1 = [slot.replace('_', '') for slot in self.__slots__]

        if key.startswith('_internal_'):
            # Allow internal attributes to be set, but not modified, those attributes should not be used outside the
            # class, they are used for improving performance
            object.__setattr__(self, key, value)
            return

        if key in self.__slots__:
            raise AttributeError(f'Cannot modify attribute "{key}" of immutable instance.')

        if public_key in public_slots1:
            raise AttributeError(f'Cannot modify attribute "{public_key}" of immutable instance.')

        raise AttributeError(f'{self.__class__.__name__} object has no attribute "{key}".')

    @override
    def __reduce__(self) -> tuple[Any, ...]:
        """
        Describe how `pickle` restores the value object.

        The stored state is restored as is, without running validation or processing again. The pickled data contains
        the raw value, also for secrets.

        Returns:
            tuple[Any, ...]: Function that creates an empty instance, its arguments, and the state to restore.
        """
        inline_parameterization = self.__class__.__dict__.get('_inline_parameterization')
        if inline_parameterization is None:
            return _restore_value_object, (self.__class__, None, False), self.__getstate__()

        origin, type_argument = inline_parameterization
        return _restore_value_object, (origin, type_argument, True), self.__getstate__()

    def __setstate__(self, state: Any) -> None:
        """
        Restore the state of an instance created by `pickle`.

        Args:
            state: State returned by `object.__getstate__`.
        """
        for attributes in state if isinstance(state, tuple) else (state,):
            for name, attribute in (attributes or {}).items():
                object.__setattr__(self, name, attribute)

    def __copy__(self) -> ValueObject[T]:
        """
        Return a new instance of the same subclass with the same value.

        Returns:
            ValueObject[T]: A shallow clone of the value object.

        Example:
        ```python
        from copy import copy

        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        value_object = IntegerValueObject(value=7)
        clone = copy(value_object)

        print(clone is value_object)
        print(clone == value_object)
        # >>> False
        # >>> True
        ```
        """
        return self.__class__(
            value=self._value,
            title=self._title,
            parameter=self._parameter,
        )

    def __deepcopy__(self, memo: dict[int, Any]) -> ValueObject[T]:
        """
        Return a deep clone, recursively copying the wrapped value.

        Args:
            memo (dict[str, Any]): Dictionary of id's to already copied objects to avoid infinite recursion.

        Returns:
            ValueObject[T]: A deep clone of the value object.

        Example:
        ```python
        from copy import deepcopy

        from value_object_pattern import ValueObject


        class ListValueObject(ValueObject[list[int]]):
            pass


        value_object = ListValueObject(value=[1, 2])
        clone = deepcopy(value_object)

        print(clone is value_object)
        print(clone.value is value_object.value)
        # >>> False
        # >>> False
        ```
        """
        if id(self) in memo:
            return memo[id(self)]  # type: ignore[ty:unsound-return]

        clone = self.__class__(
            value=deepcopy(self._value, memo),
            title=deepcopy(self._title, memo),
            parameter=deepcopy(self._parameter, memo),
        )
        memo[id(self)] = clone

        return clone

    def _process(self, value: T) -> T:
        """
        Process a validated value by executing `@process` methods in configured order.

        Processing hooks are used for normalization, such as trimming, lowercasing, converting enum inputs, or coercing
        primitive values into richer objects.

        Args:
            value: Value to process.

        Returns:
            T: Processed value.
        """
        cls = self.__class__
        methods = self._get_cached_decorated_methods(attribute_name='_is_process')
        for decorated_method in methods:
            method: Callable[..., T] = decorated_method.__get__(self, cls)  # type: ignore[ty:missing-attribute]
            value = method(value=value)

        return value

    def _validate(self, value: T) -> None:
        """
        Validate a value by executing `@validation` methods in configured order.

        Validation errors are rewritten to use this instance's `title` and `parameter`, which lets reusable value
        objects report errors in the context of the calling domain object.

        Args:
            value (T): Value to validate.
        """
        try:
            cls = self.__class__
            methods = self._get_cached_decorated_methods(attribute_name='_is_validation')
            for decorated_method in methods:
                method: Callable[..., T] = decorated_method.__get__(self, cls)  # type: ignore[ty:missing-attribute]
                if getattr(decorated_method, '_early_process', False):
                    method(value=value, processed_value=self.early_process(value=value))
                    continue

                method(value=value)

        except Exception as error:
            classes = self._post_order_dfs_mro(cls=self.__class__, cut_off=ValueObject)
            class_names = sorted({cls.__name__ for cls in classes}, key=len, reverse=True)
            pattern = rf'(?<!\w)(?:{"|".join(map(escape, class_names))})(?!\w)'
            error.args = (sub(pattern=pattern, repl=lambda _: self.title, string=str(object=error.args[0])),)

            error.args = (str(object=error.args[0]).replace('value', self.parameter, 1),)

            raise error

    def _redact_secret_error(self, *, error: Exception, value: Any) -> None:
        """
        Remove the raw value from a construction error when this class can hold a secret.

        Args:
            error: Error to modify in place.
            value: Raw value that caused the error.
        """
        if not contains_secret_type(expected_type=self.__class__):
            return

        title = getattr(self, '_title', self.__class__.__name__)
        redact_error(error=error, value=value, subject=f'{title} {getattr(self, "_parameter", "value")}')

    def _value_for_display(self) -> Any:
        """
        Return the value used by display-oriented representations.

        Returns:
            Any: Value safe for string and repr display paths.
        """
        return self.value

    def _resolved_value_for_display(self) -> Any:
        """
        Resolve the final display value, giving secret redaction precedence.

        Returns:
            Any: Redacted value for secret compositions, otherwise the regular display value.
        """
        secret_value_for_display = getattr(self, '_secret_value_for_display', None)
        if callable(secret_value_for_display):
            return secret_value_for_display()

        return self._value_for_display()

    def _has_secret_display(self) -> bool:
        """
        Return whether this value object carries the secret display marker.

        Returns:
            bool: True when secret display composition is active.
        """
        return callable(getattr(self, '_secret_value_for_display', None))

    def _post_order_dfs_mro(
        self,
        cls: builtins_type,
        visited: set[builtins_type] | None = None,
        cut_off: builtins_type = object,
    ) -> list[builtins_type]:
        """
        Computes the Post-Order Depth-First Search (DFS) Method Resolution Order (MRO) of a class.

        Args:
            cls (builtins_type): The class to process.
            visited (set[builtins_type] | None, optional): A set of already visited classes (to prevent duplicates).
            Defaults to None.
            cut_off (builtins_type, optional): The class to stop the search. Defaults to object.

        Returns:
            list[builtins_type]: A list of classes type sorted by post-order DFS MRO.

        References:
            DFS: https://en.wikipedia.org/wiki/Depth-first_search
            MRO: https://docs.python.org/3/howto/mro.html
        """
        if cls is cut_off:
            return []

        if visited is None:
            visited = set()

        result = []
        for parent in cls.__bases__:
            if parent not in visited and parent is not object:  # pragma: no cover
                result.extend(self._post_order_dfs_mro(cls=parent, visited=visited, cut_off=cut_off))

        if cls not in visited:  # pragma: no cover
            visited.add(cls)
            result.append(cls)

        return result

    def _move_markers_after_composed_bases(self, *, classes: list[builtins_type]) -> list[builtins_type]:
        """
        Place collection markers just before the value object that composes them.

        Marker hooks then run after the hooks of the other bases, whatever the inheritance order, and before the hooks
        of the composing class.

        Args:
            classes (list[type]): Classes sorted by post-order DFS MRO.

        Returns:
            list[type]: Classes in hook execution order.
        """
        markers = [
            cls
            for cls in classes
            if getattr(cls, '_runs_after_composed_bases', False) and not issubclass(cls, ValueObject)
        ]
        ordered = [cls for cls in classes if cls not in markers]
        for marker in markers:
            composer = next(cls for cls in ordered if issubclass(cls, marker) and issubclass(cls, ValueObject))
            ordered.insert(ordered.index(composer), marker)

        return ordered

    def _get_cached_decorated_methods(self, attribute_name: str) -> tuple[Callable[..., Any], ...]:
        """
        Return decorated methods for the concrete value-object class, caching them when enabled.

        Args:
            attribute_name: Marker attribute used to identify decorated methods.

        Returns:
            tuple[Callable[..., Any], ...]: Ordered decorated methods.
        """
        cls = self.__class__
        if not cls._cache_decorated_methods:
            return self._gather_decorated_methods(instance=self, attribute_name=attribute_name)

        cache_attribute_name = _CACHE_ATTRIBUTE_NAMES.get(attribute_name)
        if cache_attribute_name is None:
            cache_attribute_name = f'_cached_{attribute_name.removeprefix("_is_")}_methods'

        cached_methods: tuple[Callable[..., Any], ...] | None = cls.__dict__.get(cache_attribute_name)
        if cached_methods is not None:
            return cached_methods

        methods = self._gather_decorated_methods(instance=self, attribute_name=attribute_name)
        setattr(cls, cache_attribute_name, methods)

        return methods

    def _gather_decorated_methods(self, instance: object, attribute_name: str) -> tuple[Callable[..., Any], ...]:
        """
        Gathers decorated methods from instance.__class__ and its parent classes following the post-order DFS MRO,
        returning them in a tuple sorted by class hierarchy, method order, and method name.

        Args:
            instance (object): The object instance whose class hierarchy is inspected.
            attribute_name (str): The attribute name used to identify the methods.

        Returns
            tuple[Callable[..., Any], ...]: Methods sorted by class hierarchy, method order, and method name.

        References:
            DFS: https://en.wikipedia.org/wiki/Depth-first_search
            MRO: https://docs.python.org/3/howto/mro.html
        """

        def sort_key(item: tuple[str, str, Callable[..., Any]]) -> tuple[int, int, int, str]:
            """
            Sorts the methods by class hierarchy, method order attribute, and method name.
            The only global variable used is classes_names.

            Decorators store an explicit order as a digit string and a missing order as the method name. Explicit
            orders are compared as integers, so order 2 runs before order 10, and they run before methods without an
            explicit order, which are compared by name.

            Args:
                item (tuple[str, str, Callable[..., Any]]): The item to sort.

            Returns:
                tuple[int, int, int, str]: A tuple with the class index, whether the order is implicit, the numeric
                order, and the method name.
            """
            class_name, method_name, method = item
            class_index = classes_names.get(class_name, 999)
            order = str(getattr(method, '_order', method_name))

            if order.isdigit():
                return int(class_index), 0, int(order), method_name

            return int(class_index), 1, 0, method_name

        classes = self._move_markers_after_composed_bases(
            classes=self._post_order_dfs_mro(cls=instance.__class__, cut_off=ValueObject),
        )
        classes_names = {cls.__name__: index for index, cls in enumerate(iterable=classes)}

        classes_methods: list[tuple[str, str, Callable[..., Any]]] = []
        for cls in classes:
            for method_name, method in cls.__dict__.items():
                if not callable(method):
                    continue

                if not getattr(method, attribute_name, False):
                    continue  # only methods with the attribute

                classes_methods.append((method.__qualname__.split('.')[0], method_name, method))

        # sort by class hierarchy, method order attribute, and method name
        return tuple(method for _, _, method in sorted(classes_methods, key=sort_key))

    def early_process(self, value: T) -> T:
        """
        Process a value before validation and cache the result for the constructor.

        This supports validators that need to inspect normalized input before the value is finally stored, for example
        union conversion or enum conversion. Repeated calls return the cached early-processed value.

        Args:
            value (T): Value to process.

        Returns:
            T: Early-processed value.
        """
        if self._early_processed is not None:
            return self._early_processed

        processed_value = self._process(value=value)
        object.__setattr__(self, '_early_processed', processed_value)

        return processed_value

    @property
    def value(self) -> T:
        """
        Returns the value object value.

        Returns:
            T: The value object value.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(integer.value)
        # >>> 10
        ```
        """
        return self._value

    @property
    def title(self) -> str:
        """
        Returns the value object title.

        Returns:
            str: The value object title.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(integer.title)
        # >>> IntegerValueObject
        ```
        """
        return self._title

    @property
    def parameter(self) -> str:
        """
        Returns the value object parameter name.

        Returns:
            str: The value object parameter name.

        Example:
        ```python
        from value_object_pattern import ValueObject


        class IntegerValueObject(ValueObject[int]):
            pass


        integer = IntegerValueObject(value=10)
        print(integer.parameter)
        # >>> value
        ```
        """
        return self._parameter

    @classmethod
    def type(cls) -> builtins_type[T]:
        """
        Return the wrapped type declared by the `ValueObject[T]` subclass.

        Returns:
            type[T]: Declared wrapped type, or `Any` when it cannot be resolved.
        """
        for base in cls.__orig_bases__:  # type: ignore[ty:missing-attribute]
            if hasattr(base, '__origin__') and base.__origin__ is Generic:
                continue

            if hasattr(base, '__origin__') and issubclass(base.__origin__, ValueObject):
                args = get_args(base)
                if args:
                    return args[0]  # type: ignore[ty:unsound-return]

        return Any  # type: ignore[ty:invalid-explicit-return]
