"""
Composition marker for collections that require at least one item.
"""

from collections.abc import Collection
from typing import Any, NoReturn

from value_object_pattern.decorators import validation
from value_object_pattern.models._composition_marker import _CompositionMarker


class NotEmptyCollectionValueObject(_CompositionMarker):
    """
    Require any accompanying collection value object to contain at least one item.

    This composition-only marker does not store values. Combine it with any collection value object in either
    inheritance order. The rule also applies to the result of every update helper. Override `_raise_value_is_empty` to
    raise a custom error.

    Example:
    ```python
    from value_object_pattern.models.collections import ListValueObject, NotEmptyCollectionValueObject


    class Tags(ListValueObject[str], NotEmptyCollectionValueObject):
        pass


    tags = Tags(value=['python'])
    print(tags)
    # >>> ['python']
    ```
    """

    __slots__ = ()

    @validation(order=0)
    def _ensure_value_is_not_empty(self, value: Collection[Any]) -> None:
        """
        Ensures the collection contains at least one item.

        Args:
            value (Collection[Any]): The provided value.
        """
        if len(value) == 0:
            self._raise_value_is_empty(value=value)

    def _raise_value_is_empty(self, value: Any) -> NoReturn:
        """
        Raises a ValueError if the collection does not contain items.

        Args:
            value (Any): The provided value.

        Raises:
            ValueError: If the `value` is empty.
        """
        raise ValueError(f'NotEmptyCollectionValueObject value <<<{value}>>> is empty. Only collections with at least one item are allowed.')  # noqa: E501  # fmt: skip
