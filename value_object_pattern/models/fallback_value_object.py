"""
Composition marker for value objects that handle their own construction failures.
"""

from __future__ import annotations

from abc import ABCMeta
from contextvars import ContextVar
from inspect import signature
from typing import TYPE_CHECKING, Any, Callable, Generic, Self, TypeVar

from ._secret_redaction import contains_secret_type
from .secret_value_object import SecretValueObject
from .value_object import ValueObject

F = TypeVar('F')


class _StrictAttempt:
    """
    Track whether a strict attempt suppressed at least one fallback.
    """

    __slots__ = ('suppressed',)

    def __init__(self) -> None:
        """
        Start the attempt without suppressed fallbacks.
        """
        self.suppressed = False


_active_fallbacks: ContextVar[frozenset[type]] = ContextVar('_active_fallbacks', default=frozenset())
_strict_attempt: ContextVar[_StrictAttempt | None] = ContextVar('_strict_attempt', default=None)


class FallbackTypeError(TypeError):
    """
    Report a fallback that is not an instance of the class that produced it.

    Union conversion inspects `fallback` to accept results allowed by another union candidate.
    """

    def __init__(self, *, fallback: Any, expected_type: type[Any]) -> None:
        """
        Create the error from the rejected fallback.

        Args:
            fallback: Object returned by `_on_invalid_value`.
            expected_type: Class that produced the fallback.
        """
        shown = SecretValueObject._MASK if contains_secret_type(expected_type=expected_type) else fallback
        super().__init__(f'{expected_type.__name__} fallback <<<{shown}>>> must be of type <<<{expected_type.__name__}>>> type. Got <<<{type(fallback).__name__}>>> type.')  # noqa: E501  # fmt: skip
        self.fallback = fallback
        self.expected_type = expected_type


def attempt_strict_then_fallback(*, attempt: Callable[[], tuple[bool, Any]]) -> tuple[bool, Any]:
    """
    Run a union conversion with fallbacks suppressed, then retry with fallbacks when nothing matched.

    The retry runs only if the strict attempt suppressed a fallback. Inside an outer strict attempt, the conversion runs
    once and the outer attempt decides whether to retry.

    Args:
        attempt: Conversion returning whether a candidate matched and the resulting value.

    Returns:
        tuple[bool, Any]: Result of the last attempt.
    """
    if _strict_attempt.get() is not None:
        return attempt()

    strict_attempt = _StrictAttempt()
    token = _strict_attempt.set(strict_attempt)
    try:
        matched, value = attempt()

    finally:
        _strict_attempt.reset(token)

    if matched or not strict_attempt.suppressed:
        return matched, value

    return attempt()


def ensure_fallback_type(*, value: Any, expected_type: type[Any]) -> None:
    """
    Reject the result of a fallback class that is not an instance of that class.

    Args:
        value: Result of constructing `expected_type`.
        expected_type: Class used for the construction.

    Raises:
        FallbackTypeError: If a fallback class returned an object of another type.
    """
    if isinstance(expected_type, _FallbackMeta) and not isinstance(value, expected_type):
        raise FallbackTypeError(fallback=value, expected_type=expected_type)


class _ErrorContext(ValueObject[Any]):
    """
    Accept any value so that only the `title` and `parameter` metadata is validated.
    """


def _construct_or_fallback(cls: type[FallbackValueObject[Any]], *args: Any, **kwargs: Any) -> Any:
    """
    Construct an instance, delegating invalid values to `_on_invalid_value`.

    Args:
        cls: Class to construct.
        *args: Positional arguments passed to the constructor.
        **kwargs: Keyword arguments passed to the constructor.

    Returns:
        Any: The created instance, or the result of `_on_invalid_value`.

    Raises:
        TypeError: If the arguments do not match the constructor signature.
        TypeError: If the title or the parameter is not a string.
        ValueError: If the title or the parameter is empty or contains leading or trailing whitespaces.
        Exception: Any error raised by `_on_invalid_value`.
    """
    active_fallbacks = _active_fallbacks.get()
    if cls in active_fallbacks:
        # The fallback is constructing its own class, handling a failure again would recurse forever
        return ABCMeta.__call__(cls, *args, **kwargs)

    try:
        return ABCMeta.__call__(cls, *args, **kwargs)

    except Exception as error:
        construction_error = error

    arguments = signature(obj=cls.__init__).bind(None, *args, **kwargs).arguments
    value = arguments.get('value')
    _ErrorContext(value=value, title=arguments.get('title'), parameter=arguments.get('parameter'))

    strict_attempt = _strict_attempt.get()
    if strict_attempt is not None:
        strict_attempt.suppressed = True
        raise construction_error

    token = _active_fallbacks.set(active_fallbacks | {cls})
    try:
        return cls._on_invalid_value(value=value, error=construction_error)

    finally:
        _active_fallbacks.reset(token)


class _FallbackMeta(ABCMeta):
    """
    Let a class replace the result of its own construction when the value is invalid.

    A constructor cannot return a different object, so the failure is handled where the class is called.
    """

    if not TYPE_CHECKING:  # pragma: no branch
        # Type checkers read the constructor result from `FallbackValueObject.__new__`
        __call__ = _construct_or_fallback


class FallbackValueObject(Generic[F], metaclass=_FallbackMeta):  # noqa: UP046
    """
    Let any accompanying value-object base decide what its constructor returns for an invalid value.

    This composition-only marker does not store or validate values. Combine it with any `ValueObject` subclass in either
    inheritance order and override `_on_invalid_value`. Its result replaces the instance and can be of any type. Without
    an override, the constructor raises the original error.

    The type argument declares what the constructor can return besides an instance of the class. Type checkers infer
    `MachineId | None` for a `MachineId` class with `FallbackValueObject[None]`. Use `Never` when the hook only returns
    instances of the class or raises. The type argument is not enforced at runtime.

    Example:
    ```python
    from typing import Any

    from value_object_pattern import FallbackValueObject
    from value_object_pattern.usables import NotEmptyStringValueObject


    class MachineId(NotEmptyStringValueObject, FallbackValueObject[None]):
        @classmethod
        def _on_invalid_value(cls, *, value: Any, error: Exception) -> None:
            return None


    machine_id = MachineId(value='')
    print(machine_id)
    # >>> None
    ```
    """

    __slots__ = ()

    if TYPE_CHECKING:

        def __new__(cls, *, value: Any, title: str | None = None, parameter: str | None = None) -> Self | F:
            """
            Declare the constructor arguments and result for type checkers.

            Args:
                value: Value to validate, process, and store.
                title: Name used in validation errors.
                parameter: Parameter name used in validation errors.

            Returns:
                Self | F: The created instance, or the result of `_on_invalid_value`.
            """
            ...

    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> Self | F:
        """
        Decide the constructor result when the value is invalid.

        Constructing the same class with another invalid value inside this method raises instead of calling it again.

        Args:
            value: The raw value that could not be constructed.
            error: The error raised during construction.

        Returns:
            Self | F: The object returned by the constructor.

        Raises:
            Exception: The original construction error, unless overridden.
        """
        _ = value

        raise error
