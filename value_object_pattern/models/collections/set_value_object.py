"""
Value object for typed set values.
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


class SetValueObject(_SetValueObjectBase[T], Generic[T]):  # noqa: UP046
    """
    Validate a concrete set and every item against the declared item type.

    The input and public value are shallow copied. Persistent helpers and set
    operations return new instances without mutating the current object.

    Example:
    ```python
    from value_object_pattern.models.collections import SetValueObject


    tags = SetValueObject[str](value={'python'}).add(item='typing')
    assert tags.value == {'python', 'typing'}
    ```
    """

    _set_type = set
    _collection_name = 'SetValueObject'
    _is_unparameterized_collection_root = True
    _unparameterized_type_argument = T

    @override
    def _raise_value_is_not_expected_set(self, value: Any) -> NoReturn:
        """
        Delegate the outer-value error to the SetValueObject compatibility hook.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        self._raise_value_is_not_set(value=value)

    def _raise_value_is_not_set(self, value: Any) -> NoReturn:
        """
        Raise the overridable exact-set outer-value error.

        Args:
            value: Invalid outer value.

        Raises:
            TypeError: Always.
        """
        super()._raise_value_is_not_expected_set(value=value)

    @override
    @property
    def value(self) -> set[T]:
        """
        Return a shallow defensive set copy.

        Returns:
            set[T]: Stored items in a fresh set.
        """
        return set(self._value)

    def to_primitives(self) -> set[Any]:
        """
        Convert items to a primitive set.

        Returns:
            set[Any]: Primitive set.

        Example:
        ```python
        from value_object_pattern.models.collections import SetValueObject
        from value_object_pattern.usables import EvenIntegerValueObject


        values = SetValueObject[EvenIntegerValueObject](value={2, 4})
        assert values.to_primitives() == {2, 4}
        ```
        """
        return {to_primitive(value=item) for item in self._value}
