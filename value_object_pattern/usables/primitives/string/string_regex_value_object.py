"""
StringRegexValueObject value object.
"""

from re import Pattern, compile as re_compile, error as RegexError  # noqa: N812
from typing import Any, NoReturn

from value_object_pattern.decorators import validation

from .non_empty_string_value_object import NotEmptyStringValueObject


class StringRegexValueObject(NotEmptyStringValueObject):
    r"""
    StringRegexValueObject value object ensures the provided value is a regular expression accepted by `re.compile`.

    The original string is preserved, including leading and trailing whitespace, because whitespace is meaningful in a
    regular expression. Flags are written inside the expression, such as `(?i)abc`. The compiled pattern is created once
    per instance and reused by every method.

    A valid regular expression can still take very long on some texts. This class does not make regular expressions from
    untrusted sources safe to run.

    References:
        Syntax: https://docs.python.org/3/library/re.html#regular-expression-syntax

    Example:
    ```python
    from value_object_pattern.usables import StringRegexValueObject

    regex = StringRegexValueObject(value=r'[a-z]+-[0-9]+')

    print(regex.matches(text='order-42'))
    # >>> True
    ```
    """

    _internal_pattern: Pattern[str]

    @validation(order=0)
    def _ensure_value_is_regex(self, value: str) -> None:
        """
        Ensures the value object `value` is a valid regular expression.

        Args:
            value (str): The provided value.

        Raises:
            ValueError: If the `value` is not a valid regular expression.
        """
        try:
            re_compile(pattern=value)

        except (RegexError, OverflowError, RecursionError):
            self._raise_value_is_not_regex(value=value)

    def _raise_value_is_not_regex(self, value: str) -> NoReturn:
        """
        Raises a ValueError if the value object `value` is not a valid regular expression.

        Args:
            value (str): The provided value.

        Raises:
            ValueError: If the `value` is not a valid regular expression.
        """
        raise ValueError(f'StringRegexValueObject value <<<{value}>>> is not a valid regular expression.')

    def _raise_replacement_is_not_valid(self, replacement: str) -> NoReturn:
        """
        Raises a ValueError if `replacement` is not a valid replacement template for the regular expression.

        Args:
            replacement (str): The provided replacement template.

        Raises:
            ValueError: If the `replacement` is not a valid replacement template.
        """
        raise ValueError(f'{self.title} replacement <<<{replacement}>>> is not a valid replacement template.')

    @property
    def pattern(self) -> Pattern[str]:
        """
        Returns the compiled regular expression, for operations without a dedicated method.

        Returns:
            Pattern[str]: The compiled regular expression, created on first use and then reused.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'[0-9]+')

        print([match.span() for match in regex.pattern.finditer('a1b22')])
        # >>> [(1, 2), (3, 5)]
        ```
        """
        if not hasattr(self, '_internal_pattern'):
            self._internal_pattern = re_compile(pattern=self.value)

        return self._internal_pattern

    def matches(self, *, text: str) -> bool:
        """
        Determines whether the regular expression matches the whole text.

        Args:
            text (str): The text to check.

        Raises:
            TypeError: If the `text` is not a string.

        Returns:
            bool: True if the whole text matches, False otherwise.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'[0-9]+')

        print(regex.matches(text='42 apples'))
        # >>> False
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')

        return self.pattern.fullmatch(text) is not None

    def is_found_in(self, *, text: str) -> bool:
        """
        Determines whether the regular expression matches anywhere in the text.

        Args:
            text (str): The text to search.

        Raises:
            TypeError: If the `text` is not a string.

        Returns:
            bool: True if at least one match exists, False otherwise.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'[0-9]+')

        print(regex.is_found_in(text='42 apples'))
        # >>> True
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')

        return self.pattern.search(text) is not None

    def find_first(self, *, text: str) -> str | None:
        """
        Returns the text of the first match.

        Args:
            text (str): The text to search.

        Raises:
            TypeError: If the `text` is not a string.

        Returns:
            str | None: The first matched text, or None if there is no match.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'[0-9]+')

        print(regex.find_first(text='42 apples and 7 pears'))
        # >>> 42
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')
        match = self.pattern.search(text)

        return None if match is None else match.group()

    def find_all(self, *, text: str) -> tuple[str, ...]:
        """
        Returns the text of every non-overlapping match. Unlike `re.findall`, the result always contains the complete
        matched texts, also when the regular expression has groups.

        Args:
            text (str): The text to search.

        Raises:
            TypeError: If the `text` is not a string.

        Returns:
            tuple[str, ...]: The matched texts in order, empty if there is no match.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'([a-z])([0-9])')

        print(regex.find_all(text='a1 b2'))
        # >>> ('a1', 'b2')
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')

        return tuple(match.group() for match in self.pattern.finditer(text))

    def extract(self, *, text: str) -> dict[str, str | None] | None:
        """
        Returns the named groups of the first match.

        Args:
            text (str): The text to search.

        Raises:
            TypeError: If the `text` is not a string.

        Returns:
            dict[str, str | None] | None: The text of each named group, with None for a group that did not take part in
            the match, or None if there is no match. The dictionary is empty if the expression has no named groups.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'(?P<name>[a-z]+)-(?P<number>[0-9]+)')

        print(regex.extract(text='order-42'))
        # >>> {'name': 'order', 'number': '42'}
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')
        match = self.pattern.search(text)

        return None if match is None else match.groupdict(default=None)

    def replace(self, *, text: str, replacement: str) -> str:
        r"""
        Returns the text with every match replaced.

        Args:
            text (str): The text to modify.
            replacement (str): The replacement template. It can reference groups, such as `\1` or `\g<name>`, so a
            literal backslash must be escaped.

        Raises:
            TypeError: If the `text` or the `replacement` is not a string.
            ValueError: If the `replacement` is not a valid replacement template.

        Returns:
            str: The text with the replacements.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'[0-9]')

        print(regex.replace(text='pin 1234', replacement='*'))
        # >>> pin ****
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')
        self._ensure_argument_is_string(argument=replacement, parameter='replacement')

        try:
            return self.pattern.sub(replacement, text)

        except (RegexError, IndexError):
            self._raise_replacement_is_not_valid(replacement=replacement)

    def split(self, *, text: str) -> tuple[str | None, ...]:
        """
        Returns the text split at each match. As in `re.split`, the text of captured groups is part of the result, with
        None for a group that did not take part in the match.

        Args:
            text (str): The text to split.

        Raises:
            TypeError: If the `text` is not a string.

        Returns:
            tuple[str | None, ...]: The parts of the text.

        Example:
        ```python
        from value_object_pattern.usables import StringRegexValueObject

        regex = StringRegexValueObject(value=r'[,;] *')

        print(regex.split(text='a, b;c'))
        # >>> ('a', 'b', 'c')
        ```
        """
        self._ensure_argument_is_string(argument=text, parameter='text')

        parts: list[str | None] = self.pattern.split(text)

        return tuple(parts)

    def _ensure_argument_is_string(self, *, argument: str, parameter: str) -> None:
        """
        Ensures a method argument is a string.

        Args:
            argument (str): The provided argument.
            parameter (str): The name of the argument, used in the error message.

        Raises:
            TypeError: If the `argument` is not a string.
        """
        if type(argument) is not str:
            self._raise_argument_is_not_string(argument=argument, parameter=parameter)

    def _raise_argument_is_not_string(self, argument: Any, parameter: str) -> NoReturn:
        """
        Raises a TypeError if a method argument is not a string.

        Args:
            argument (Any): The provided argument.
            parameter (str): The name of the argument.

        Raises:
            TypeError: If the `argument` is not a string.
        """
        raise TypeError(f'{self.title} {parameter} <<<{argument}>>> must be a string. Got <<<{type(argument).__name__}>>> type.')  # noqa: E501  # fmt: skip
