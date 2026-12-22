"""
Value object for typed frozen-set values.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, Generic, NoReturn, TypeVar

from value_object_pattern.models.primitive_conversion import to_primitive

from ._set_value_object_base import _SetValueObjectBase

T = TypeVar('T', bound=Any)


class FrozenSetValueObject(_SetValueObjectBase[T], Generic[T]):  # noqa: UP046
    """
    Validate a concrete frozen set and every item against the declared item type.

    Frozen-set value objects preserve immutable storage while sharing persistent
    helpers and mathematical set operations with `SetValueObject`.

    Example:
    ```python
    from value_object_pattern.models.collections import FrozenSetValueObject


    tags = FrozenSetValueObject[str](value=frozenset({'python'})).add(item='typing')
    assert tags.value == frozenset({'python', 'typing'})
    ```
    """

    _set_type = frozenset
    _collection_name = 'FrozenSetValueObject'
    _is_unparameterized_collection_root = True
    _unparameterized_type_argument = T

    @override
    def _raise_value_is_not_expected_set(self, value: Any) -> NoReturn:
        """
        Delegate the outer-value error to the FrozenSetValueObject compatibility hook.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        self._raise_value_is_not_frozen_set(value=value)

    def _raise_value_is_not_frozen_set(self, value: Any) -> NoReturn:
        """
        Raise the overridable exact-frozen-set outer-value error.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        super()._raise_value_is_not_expected_set(value=value)

    @override
    @property
    def value(self) -> frozenset[T]:
        """
        Return the immutable frozen-set value.

        Returns:
            frozenset[T]: Stored frozen set.
        """
        return frozenset(self._value)

    def to_primitives(self) -> frozenset[Any]:
        """
        Convert items to a primitive frozen set.

        Returns:
            frozenset[Any]: Primitive frozen set.

        Example:
        ```python
        from value_object_pattern.models.collections import FrozenSetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = FrozenSetValueObject[EvenIntegerValueObject](value=frozenset({2, 4}))
        assert values.to_primitives() == frozenset({2, 4})
        ```
        """
        return frozenset(to_primitive(value=item) for item in self._value)
