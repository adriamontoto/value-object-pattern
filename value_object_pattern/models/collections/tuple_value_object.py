"""
Value object for typed tuple values.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, Generic, NoReturn, TypeVar

from .sequence_value_object import SequenceValueObject

T = TypeVar('T', bound=Any)


class TupleValueObject(SequenceValueObject[T], Generic[T]):  # noqa: UP046
    """
    Validate an exact tuple and every item against the declared item type.

    Tuple value objects share the immutable tuple-backed read and persistent-update API of
    `SequenceValueObject`. Their outer input contract remains stricter: construction and
    `from_primitives()` accept tuples only.

    Example:
    ```python
    from value_object_pattern.models.collections import TupleValueObject


    value = TupleValueObject[int](value=(0, 1, 2))
    assert value.value == (0, 1, 2)
    ```
    """

    _collection_name = 'TupleValueObject'
    _is_unparameterized_collection_root = True
    _unparameterized_type_argument = T

    @classmethod
    @override
    def _accepts_value(cls, *, value: Any) -> bool:
        """
        Return whether the outer value is a tuple.

        Args:
            value: Candidate outer value.

        Returns:
            bool: Whether the value is a tuple.
        """
        _ = cls
        return isinstance(value, tuple)

    @override
    def _raise_outer_value_is_not_sequence(self, value: Any) -> NoReturn:
        """
        Raise the exact-tuple outer-value error.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        self._raise_value_is_not_tuple(value=value)

    def _raise_value_is_not_tuple(self, value: Any) -> NoReturn:
        """
        Raise the overridable exact-tuple outer-value error.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        raise TypeError(f'TupleValueObject value <<<{value}>>> must be a tuple. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip
