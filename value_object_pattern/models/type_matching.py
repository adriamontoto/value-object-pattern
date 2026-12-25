"""
Helpers for runtime type matching used by generic value objects.
"""

from __future__ import annotations

import typing
from inspect import isclass
from types import UnionType
from typing import Any, Union, get_args, get_origin


def resolve_type_alias(expected_type: Any) -> Any:
    """
    Unwrap Python 3.12+ type aliases until their underlying annotation is reached.

    Args:
        expected_type (Any): Runtime annotation, potentially wrapped in one or more type aliases.

    Returns:
        Any: The underlying annotation, or the original annotation when it is not an alias.

    Raises:
        ValueError: If aliases directly or indirectly reference each other.
    """
    alias_type = getattr(typing, 'TypeAliasType', ())
    if not isinstance(expected_type, alias_type):
        return expected_type

    seen: set[int] = set()
    while isinstance(expected_type, alias_type):
        if id(expected_type) in seen:
            raise ValueError('Recursive type aliases are not supported.')

        seen.add(id(expected_type))
        expected_type = expected_type.__value__

    return expected_type


def matches_expected_type(*, value: Any, expected_type: Any) -> bool:
    """
    Returns whether `value` matches `expected_type`, supporting aliases, typing unions, and Any.

    This matcher keeps Python subclass semantics for most classes, with one important
    exception: `bool` does not match `int` unless `bool` is explicitly included in the
    expected type.

    Args:
        value (Any): The value to check.
        expected_type (Any): The expected type, which may be a typing union or Any.

    Returns:
        bool: Whether the value matches the expected type.
    """
    expected_type = resolve_type_alias(expected_type)
    if expected_type is Any or type(value) is expected_type:
        return True

    origin = get_origin(tp=expected_type)
    if origin in (Union, UnionType):
        return any(matches_expected_type(value=value, expected_type=allowed) for allowed in get_args(expected_type))

    if origin in (list, set, frozenset, tuple, dict):
        arguments = get_args(expected_type)
        if origin is tuple and not arguments and getattr(expected_type, '__args__', None) == ():
            arguments = ((),)

        return _matches_collection(value=value, origin=origin, arguments=arguments)

    expected = origin or expected_type
    if expected is type(None):
        return value is None

    # In Python, bool is a subclass of int. Keep them distinct unless bool is explicit.
    if expected is int:
        return type(value) is int

    if expected is bool:
        return type(value) is bool

    if not isclass(object=expected):
        try:
            return isinstance(value, expected)

        except TypeError:
            return False

    return isinstance(value, expected)


def _matches_collection(*, value: Any, origin: Any, arguments: tuple[Any, ...]) -> bool:
    """
    Returns whether a collection and its items match a parameterized collection annotation.

    Unparameterized collections only check the container type. `tuple[T, ...]` checks every item against `T`, while
    fixed-length tuples check length and position.

    Args:
        value (Any): The value to check.
        origin (Any): The collection origin, one of list, set, frozenset, tuple or dict.
        arguments (tuple[Any, ...]): The collection type arguments.

    Returns:
        bool: Whether the collection and its items match the expected type.
    """
    if not isinstance(value, origin):
        return False

    if not arguments:
        return True

    if origin is dict:
        key_type, value_type = arguments if len(arguments) == 2 else (Any, Any)
        return all(
            matches_expected_type(value=key, expected_type=key_type)
            and matches_expected_type(value=item, expected_type=value_type)
            for key, item in value.items()
        )

    if origin is tuple:
        if len(arguments) == 2 and arguments[1] is Ellipsis:
            return all(matches_expected_type(value=item, expected_type=arguments[0]) for item in value)

        if arguments == ((),):
            return len(value) == 0

        return len(value) == len(arguments) and all(
            matches_expected_type(value=item, expected_type=item_type)
            for item, item_type in zip(value, arguments, strict=True)
        )

    return all(matches_expected_type(value=item, expected_type=arguments[0]) for item in value)
