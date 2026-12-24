"""
Ordering operators shared by value objects with a natural order.
"""

from typing import Any, cast


class _OrderingOperators:
    """
    Compare value objects of the same class with `<`, `<=`, `>`, and `>=`.

    Every operator derives from `__lt__`, so a subclass that overrides only `__lt__` or `_get_comparison_value` keeps
    the four operators consistent.
    """

    __slots__ = ()

    def _get_comparison_value(self) -> Any:
        """
        Return the value that defines the order.

        Returns:
            Any: Comparable value. Defaults to the wrapped value.
        """
        return cast(Any, self).value

    def _is_comparable_with(self, *, other: object) -> bool:
        """
        Return whether both objects share a class, following the class rule of `==`.

        Args:
            other: Object to compare.

        Returns:
            bool: Whether one object is an instance of the class of the other one.
        """
        return isinstance(other, self.__class__) or isinstance(self, other.__class__)

    def __lt__(self, other: object) -> bool:
        """
        Return whether this value object is ordered before another one.

        Args:
            other: Object to compare.

        Returns:
            bool: Comparison result, or NotImplemented for objects of an unrelated class.
        """
        if not isinstance(other, _OrderingOperators) or not self._is_comparable_with(other=other):
            return NotImplemented

        return bool(self._get_comparison_value() < other._get_comparison_value())

    def __le__(self, other: object) -> bool:
        """
        Return whether this value object is ordered before another one or is equal to it.

        Args:
            other: Object to compare.

        Returns:
            bool: Comparison result, or NotImplemented for objects of an unrelated class.
        """
        if not isinstance(other, _OrderingOperators) or not self._is_comparable_with(other=other):
            return NotImplemented

        return self < other or self == other

    def __gt__(self, other: object) -> bool:
        """
        Return whether this value object is ordered after another one.

        Args:
            other: Object to compare.

        Returns:
            bool: Comparison result, or NotImplemented for objects of an unrelated class.
        """
        if not isinstance(other, _OrderingOperators) or not self._is_comparable_with(other=other):
            return NotImplemented

        return type(self).__lt__(cast(Any, other), self)

    def __ge__(self, other: object) -> bool:
        """
        Return whether this value object is ordered after another one or is equal to it.

        Args:
            other: Object to compare.

        Returns:
            bool: Comparison result, or NotImplemented for objects of an unrelated class.
        """
        if not isinstance(other, _OrderingOperators) or not self._is_comparable_with(other=other):
            return NotImplemented

        return self > other or self == other
