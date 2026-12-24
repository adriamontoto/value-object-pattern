"""
Composition marker for value objects with a limited length.
"""

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from collections.abc import Sized
from typing import Any, NoReturn

from value_object_pattern.decorators import validation

from ._composition_marker import _CompositionMarker


class LengthValueObject(_CompositionMarker):
    """
    Limit the length of the accompanying string, bytes, or collection value object.

    This composition-only marker does not store values. Combine it with a value object in either inheritance order and
    set `MIN_LENGTH`, `MAX_LENGTH`, or both. The limits are inclusive, and `None` means no limit. They are public, so
    schemas and other code can read them from the class. Override `_raise_value_is_too_short` and
    `_raise_value_is_too_long` to raise custom errors.

    Example:
    ```python
    from value_object_pattern import LengthValueObject
    from value_object_pattern.usables import StringValueObject


    class PlanName(StringValueObject, LengthValueObject):
        MIN_LENGTH = 3
        MAX_LENGTH = 32


    print(PlanName(value='basic'))
    print(PlanName.MAX_LENGTH)
    # >>> basic
    # >>> 32
    ```
    """

    __slots__ = ()

    # Without annotations, type checkers infer the type of each limit from the subclass
    MIN_LENGTH = None
    MAX_LENGTH = None

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Validate the limits declared by a subclass.

        Args:
            **kwargs (Any): Keyword arguments forwarded to the parent class hook.

        Raises:
            TypeError: If a limit is not an integer or None.
            ValueError: If a limit is negative.
            ValueError: If the minimum length is greater than the maximum length.
        """
        super().__init_subclass__(**kwargs)

        for name, limit in (('MIN_LENGTH', cls.MIN_LENGTH), ('MAX_LENGTH', cls.MAX_LENGTH)):
            if limit is None:
                continue

            if type(limit) is not int:
                raise TypeError(f'{cls.__name__} {name} <<<{limit}>>> must be an integer or None. Got <<<{type(limit).__name__}>>> type.')  # noqa: E501  # fmt: skip

            if limit < 0:
                raise ValueError(f'{cls.__name__} {name} <<<{limit}>>> must not be negative.')

        if cls.MIN_LENGTH is not None and cls.MAX_LENGTH is not None and cls.MIN_LENGTH > cls.MAX_LENGTH:
            raise ValueError(f'{cls.__name__} MIN_LENGTH <<<{cls.MIN_LENGTH}>>> must be lower than or equal to MAX_LENGTH <<<{cls.MAX_LENGTH}>>>.')  # noqa: E501  # fmt: skip

    @validation(order=0)
    def _ensure_value_has_minimum_length(self, value: Sized) -> None:
        """
        Ensures the value is not shorter than `MIN_LENGTH`.

        Args:
            value (Sized): The provided value.
        """
        if self.MIN_LENGTH is not None and len(value) < self.MIN_LENGTH:
            self._raise_value_is_too_short(value=value)

    def _raise_value_is_too_short(self, value: Any) -> NoReturn:
        """
        Raises a ValueError if the value is shorter than `MIN_LENGTH`.

        Args:
            value (Any): The provided value.

        Raises:
            ValueError: If the `value` is too short.
        """
        raise ValueError(f'LengthValueObject value <<<{value}>>> is too short. Minimum length is <<<{self.MIN_LENGTH}>>>. Got length <<<{len(value)}>>>.')  # noqa: E501  # fmt: skip

    @validation(order=1)
    def _ensure_value_has_maximum_length(self, value: Sized) -> None:
        """
        Ensures the value is not longer than `MAX_LENGTH`.

        Args:
            value (Sized): The provided value.
        """
        if self.MAX_LENGTH is not None and len(value) > self.MAX_LENGTH:
            self._raise_value_is_too_long(value=value)

    def _raise_value_is_too_long(self, value: Any) -> NoReturn:
        """
        Raises a ValueError if the value is longer than `MAX_LENGTH`.

        Args:
            value (Any): The provided value.

        Raises:
            ValueError: If the `value` is too long.
        """
        raise ValueError(f'LengthValueObject value <<<{value}>>> is too long. Maximum length is <<<{self.MAX_LENGTH}>>>. Got length <<<{len(value)}>>>.')  # noqa: E501  # fmt: skip
