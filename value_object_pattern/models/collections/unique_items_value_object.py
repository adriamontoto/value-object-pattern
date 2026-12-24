"""
Composition marker for collections that reject duplicated items.
"""

from collections.abc import Collection
from typing import Any, NoReturn

from value_object_pattern.decorators import validation
from value_object_pattern.models._composition_marker import _CompositionMarker


class UniqueItemsValueObject(_CompositionMarker):
    """
    Reject duplicated items in the accompanying list, sequence, or tuple value object.

    This composition-only marker does not store values. Combine it with the collection in either inheritance order.
    Converted items are compared with `==`. The rule also applies to the result of every update helper. Override
    `_get_unique_key` to compare only a part of each item, and `_raise_item_is_duplicated` to raise a custom error.

    Sets and mapping keys are already unique, so the marker has no effect on them. It does not compare mapping values.

    Example:
    ```python
    from value_object_pattern.models.collections import ListValueObject, UniqueItemsValueObject


    class Tags(ListValueObject[str], UniqueItemsValueObject):
        pass


    tags = Tags(value=['python', 'typing'])
    print(tags)
    # >>> ['python', 'typing']
    ```
    """

    __slots__ = ()

    @validation(order=0)
    def _ensure_items_are_unique(self, value: Collection[Any]) -> None:
        """
        Ensures the collection does not contain duplicated items.

        Args:
            value (Collection[Any]): The provided value.
        """
        hashable_keys: set[Any] = set()
        unhashable_keys: list[Any] = []

        for item in value:
            key = self._get_unique_key(item=item)

            try:
                is_duplicated = key in hashable_keys
                hashable_keys.add(key)

            except TypeError:
                is_duplicated = key in unhashable_keys
                unhashable_keys.append(key)

            if is_duplicated:
                self._raise_item_is_duplicated(value=value, item=item)

    def _get_unique_key(self, *, item: Any) -> Any:
        """
        Return the part of an item that must be unique.

        Args:
            item (Any): Converted item of the collection.

        Returns:
            Any: Key compared with the keys of the other items. Defaults to the whole item.
        """
        return item

    def _raise_item_is_duplicated(self, *, value: Any, item: Any) -> NoReturn:
        """
        Raises a ValueError if the collection contains a duplicated item.

        Args:
            value (Any): The provided value.
            item (Any): The first repeated item.

        Raises:
            ValueError: If the `value` contains a duplicated item.
        """
        raise ValueError(f'UniqueItemsValueObject value <<<{value}>>> contains the duplicated item <<<{item}>>>. Only unique items are allowed.')  # noqa: E501  # fmt: skip
