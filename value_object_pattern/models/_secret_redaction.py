"""
Helpers that keep secret values out of construction errors.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from inspect import isclass
from re import DOTALL, compile as compile_pattern
from typing import Any, get_args

from .secret_value_object import SecretValueObject
from .type_matching import resolve_type_alias

_SLOT = compile_pattern(pattern=r'(?P<prefix>of type |Got )?<<<(?P<content>.*?)>>>', flags=DOTALL)
_TYPE_PARAMETERS = ('_type', '_key_type', '_value_type')


def contains_secret_type(*, expected_type: Any, visited: set[int] | None = None) -> bool:
    """
    Return whether an annotation can hold a secret value object.

    Unions, collections, typed collection wrappers, and model constructor annotations are inspected recursively.

    Args:
        expected_type: Annotation or class to inspect.
        visited: Identifiers of the annotations already inspected, to support recursive models.

    Returns:
        bool: Whether a `SecretValueObject` class is reachable.
    """
    visited = set() if visited is None else visited
    if id(expected_type) in visited:
        return False

    visited.add(id(expected_type))
    expected_type = resolve_type_alias(expected_type)
    nested_types: list[Any] = list(get_args(expected_type))

    if isclass(object=expected_type):
        if issubclass(expected_type, SecretValueObject):
            return True

        nested_types.extend(getattr(expected_type, name, None) for name in _TYPE_PARAMETERS)
        get_annotations = getattr(expected_type, '_get_constructor_annotations', None)
        if callable(get_annotations):
            nested_types.extend(get_annotations().values())

    return any(contains_secret_type(expected_type=nested_type, visited=visited) for nested_type in nested_types)


def redact_error(
    *,
    error: BaseException,
    value: Any,
    subject: str,
    visible_names: frozenset[str] = frozenset(),
) -> None:
    """
    Remove a secret value from an error and from the errors that caused it.

    Every `<<<...>>>` section is masked, except type names and visible names. If the message still contains the value,
    the whole message is replaced, because a partially masked message could reveal it.

    Args:
        error: Error to modify in place.
        value: Raw secret value.
        subject: Name used in the replacement message.
        visible_names: Names that are not secret and can stay in the message.
    """
    values = list(_iterate_values(value=value))
    visible_names |= {type(item).__name__ for item in values}
    fragments = {fragment for item in values for fragment in _iterate_fragments(value=item) if fragment}
    fragments.discard(SecretValueObject._MASK)  # Secret value objects already display the mask
    _redact_arguments(error=error, fragments=fragments, visible_names=visible_names, subject=subject)

    visited = {id(error)}
    pending = [error.__cause__, error.__context__]
    while pending:
        related = pending.pop()
        if related is None or id(related) in visited:
            continue

        visited.add(id(related))
        pending.extend((related.__cause__, related.__context__))
        if _contains_fragment(text=str(object=related), fragments=fragments):
            _redact_arguments(error=related, fragments=fragments, visible_names=visible_names, subject=subject)


def _redact_arguments(
    *, error: BaseException, fragments: set[str], visible_names: frozenset[str], subject: str
) -> None:
    """
    Redact every argument of one error.

    Args:
        error: Error to modify in place.
        fragments: Text representations of the secret value.
        visible_names: Names that can stay in the message.
        subject: Name used in the replacement message.
    """
    error.args = tuple(
        _redact_text(text=str(object=argument), fragments=fragments, visible_names=visible_names, subject=subject)
        if isinstance(argument, str) or _contains_fragment(text=str(object=argument), fragments=fragments)
        else argument
        for argument in error.args
    )


def _redact_text(*, text: str, fragments: set[str], visible_names: frozenset[str], subject: str) -> str:
    """
    Redact one error message.

    Args:
        text: Message to redact.
        fragments: Text representations of the secret value.
        visible_names: Names that can stay in the message.
        subject: Name used in the replacement message.

    Returns:
        str: Message without the secret value.
    """
    mask = f'<<<{SecretValueObject._MASK}>>>'
    for fragment in sorted(fragments, key=len, reverse=True):
        text = text.replace(f'<<<{fragment}>>>', mask)

    text = _SLOT.sub(
        repl=lambda slot: (
            slot[0]
            if slot['prefix'] == 'of type ' or slot['content'] in visible_names
            else f'{slot["prefix"] or ""}{mask}'
        ),
        string=text,
    )
    if _contains_fragment(text=text, fragments=fragments):
        return f'{subject} is not valid.'

    return text


def _contains_fragment(*, text: str, fragments: set[str]) -> bool:
    """
    Return whether a text contains any representation of the secret value.

    Args:
        text: Text to inspect.
        fragments: Text representations of the secret value.

    Returns:
        bool: Whether the text contains the secret value, ignoring case.
    """
    return any(fragment.casefold() in text.casefold() for fragment in fragments)


def _iterate_values(*, value: Any) -> Iterator[Any]:
    """
    Yield a value and every item it contains, including the raw value of secret value objects.

    Args:
        value: Raw secret value.

    Yields:
        Any: The value, or an item of a collection.
    """
    yield value

    if isinstance(value, SecretValueObject):
        yield from _iterate_values(value=getattr(value, 'value', None))

    if isinstance(value, Mapping):
        for key, item in value.items():
            yield from _iterate_values(value=key)
            yield from _iterate_values(value=item)

    if isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            yield from _iterate_values(value=item)


def _iterate_fragments(*, value: Any) -> Iterator[str]:
    """
    Yield the text representations of one value.

    Args:
        value: Raw secret value.

    Yields:
        str: Text representation that must not appear in an error.
    """
    text = str(object=value)
    yield text
    yield text.strip()

    if isinstance(value, str):
        yield repr(value)[1:-1]
