"""
Internal helpers for hashing collection contents.
"""

from collections.abc import Mapping
from typing import Any


def make_hashable(value: Any, *, active: set[int] | None = None) -> Any:
    """
    Convert nested collections into representations that can be hashed by their contents.

    Lists and tuples become tuples in their original order. Mappings become frozensets of key-value pairs, and sets
    become frozensets, so their iteration order does not affect the result. Other values are returned unchanged and
    must support hashing when the caller hashes the result.

    Args:
        value (Any): Value or nested collection to convert.
        active (set[int] | None): Collection identities on the current recursion path, used to detect cycles.

    Returns:
        Any: The converted collection, or the original value when it is not a supported collection.

    Raises:
        TypeError: If a cycle is encountered while traversing supported collections.
    """
    if not isinstance(value, (list, tuple, Mapping, set, frozenset)):
        return value

    if active is None:
        active = set()

    identifier = id(value)
    if identifier in active:
        raise TypeError('Cannot hash cyclic collections.')

    active.add(identifier)

    try:
        if isinstance(value, Mapping):
            return frozenset(
                (
                    make_hashable(key, active=active),
                    make_hashable(item, active=active),
                )
                for key, item in value.items()
            )

        if isinstance(value, (set, frozenset)):
            return frozenset(make_hashable(item, active=active) for item in value)

        return tuple(make_hashable(item, active=active) for item in value)

    finally:
        active.remove(identifier)
