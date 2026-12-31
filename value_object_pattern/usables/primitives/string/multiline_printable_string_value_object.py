"""
MultilinePrintableStringValueObject value object.
"""

from typing import NoReturn

from value_object_pattern.decorators import validation

from .string_value_object import StringValueObject


class MultilinePrintableStringValueObject(StringValueObject):
    """
    MultilinePrintableStringValueObject value object ensures the provided value is printable and accepts line breaks.
    Use it instead of `PrintableStringValueObject` for a text that a person writes in several lines.

    Example:
    ```python
    from value_object_pattern.usables import MultilinePrintableStringValueObject

    lines = ['first line', 'second line']
    string = MultilinePrintableStringValueObject(value=chr(10).join(lines))

    print(string.value.splitlines())
    # >>> ['first line', 'second line']
    ```
    """

    @validation(order=0)
    def _ensure_value_is_multiline_printable(self, value: str) -> None:
        """
        Ensures the value object `value` is printable without its line breaks.

        Args:
            value (str): The provided value.

        Raises:
            ValueError: If the `value` is not printable.
        """
        if not value.replace('\r\n', '').replace('\n', '').isprintable():
            self._raise_value_is_not_printable(value=value)

    def _raise_value_is_not_printable(self, value: str) -> NoReturn:
        """
        Raises a ValueError if the value object `value` is not printable.

        Args:
            value (str): The provided value.

        Raises:
            ValueError: If the `value` is not printable.
        """
        raise ValueError(f'MultilinePrintableStringValueObject value <<<{value}>>> contains invalid characters. Only printable characters and line breaks are allowed.')  # noqa: E501  # fmt: skip
