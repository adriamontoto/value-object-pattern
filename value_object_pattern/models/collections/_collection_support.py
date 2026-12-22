"""
Shared helpers for typed collection value objects.
"""

from inspect import isclass
from types import UnionType
from typing import Any, TypeVar, Union, get_args, get_origin


def format_type_argument(*, type_argument: Any) -> str:
    """
    Format a type argument for runtime class names and validation errors.

    Args:
        type_argument: Type annotation to format.

    Returns:
        str: Compact type label.
    """
    origin = get_origin(type_argument)
    if origin in (Union, UnionType):
        return ' | '.join(format_type_argument(type_argument=allowed) for allowed in get_args(type_argument))

    type_name = getattr(type_argument, '__name__', None)
    if isinstance(type_name, str):
        return type_name

    return str(type_argument).replace('typing.', '')


def is_type_argument(*, value: Any) -> bool:
    """
    Return whether a generic argument is a type-like annotation.

    Args:
        value: Generic argument to inspect.

    Returns:
        bool: Whether the value is type-like.
    """
    return isinstance(value, TypeVar) or type(value) is type or isclass(object=value) or get_origin(value) is not None
