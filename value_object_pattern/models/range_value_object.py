"""
Composition marker for value objects with a limited range.
"""

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, NoReturn

from value_object_pattern.decorators import validation

from ._composition_marker import _CompositionMarker


class RangeValueObject(_CompositionMarker):
    """
    Limit the range of the accompanying number, date, datetime, or duration value object.

    This composition-only marker does not store values. Combine it with a value object in either inheritance order and
    set `MIN_VALUE`, `MAX_VALUE`, or both. The limits are inclusive, and `None` means no limit. They are public, so
    schemas and other code can read them from the class. Override `_raise_value_is_too_low` and
    `_raise_value_is_too_high` to raise custom errors.

    Example:
    ```python
    from value_object_pattern import RangeValueObject
    from value_object_pattern.usables import IntegerValueObject


    class Percentage(IntegerValueObject, RangeValueObject):
        MIN_VALUE = 0
        MAX_VALUE = 100


    print(Percentage(value=42))
    print(Percentage.MAX_VALUE)
    # >>> 42
    # >>> 100
    ```
    """

    __slots__ = ()

    # Without annotations, type checkers infer the type of each limit from the subclass
    MIN_VALUE = None
    MAX_VALUE = None

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Validate the limits declared by a subclass.

        Args:
            **kwargs (Any): Keyword arguments forwarded to the parent class hook.

        Raises:
            ValueError: If the minimum value is greater than the maximum value.
        """
        super().__init_subclass__(**kwargs)

        if cls.MIN_VALUE is not None and cls.MAX_VALUE is not None and cls.MIN_VALUE > cls.MAX_VALUE:
            raise ValueError(f'{cls.__name__} MIN_VALUE <<<{cls.MIN_VALUE}>>> must be lower than or equal to MAX_VALUE <<<{cls.MAX_VALUE}>>>.')  # noqa: E501  # fmt: skip

    @validation(order=0)
    def _ensure_value_reaches_minimum(self, value: Any) -> None:
        """
        Ensures the value is not lower than `MIN_VALUE`. NaN never reaches a limit.

        Args:
            value (Any): The provided value.
        """
        if self.MIN_VALUE is not None and not value >= self.MIN_VALUE:
            self._raise_value_is_too_low(value=value)

    def _raise_value_is_too_low(self, value: Any) -> NoReturn:
        """
        Raises a ValueError if the value is lower than `MIN_VALUE`.

        Args:
            value (Any): The provided value.

        Raises:
            ValueError: If the `value` is too low.
        """
        raise ValueError(f'RangeValueObject value <<<{value}>>> must be greater than or equal to <<<{self.MIN_VALUE}>>>.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_value_does_not_exceed_maximum(self, value: Any) -> None:
        """
        Ensures the value is not higher than `MAX_VALUE`. NaN never respects a limit.

        Args:
            value (Any): The provided value.
        """
        if self.MAX_VALUE is not None and not value <= self.MAX_VALUE:
            self._raise_value_is_too_high(value=value)

    def _raise_value_is_too_high(self, value: Any) -> NoReturn:
        """
        Raises a ValueError if the value is higher than `MAX_VALUE`.

        Args:
            value (Any): The provided value.

        Raises:
            ValueError: If the `value` is too high.
        """
        raise ValueError(f'RangeValueObject value <<<{value}>>> must be lower than or equal to <<<{self.MAX_VALUE}>>>.')
