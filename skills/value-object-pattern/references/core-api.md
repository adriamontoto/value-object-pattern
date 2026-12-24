# Core API Reference

Use this file when creating or reviewing custom value objects.

## Imports

```python
from value_object_pattern import (
    BaseModel,
    EnumerationValueObject,
    FallbackValueObject,
    LengthValueObject,
    RangeValueObject,
    SecretValueObject,
    UnionValueObject,
    ValueObject,
    process,
    validation,
)
from value_object_pattern.models.collections import (
    DictValueObject,
    FrozenSetValueObject,
    ListValueObject,
    MappingValueObject,
    NotEmptyCollectionValueObject,
    SequenceValueObject,
    SetValueObject,
    TupleValueObject,
    UniqueItemsValueObject,
)
```

## ValueObject

`ValueObject[T]` is the base immutable wrapper for exactly one value.

Observed behavior in the current `value_object_pattern` repository:

- Construct with keyword arguments: `MyValue(value=raw)`.
- Optional constructor metadata: `title` and `parameter` customize validation error context.
- `.value` exposes the stored value.
- `.title` and `.parameter` expose error-context metadata.
- `.type()` returns the declared wrapped type when it can be inferred from `ValueObject[T]`.
- `repr(obj)` defaults to `ClassName(value=<display value>)`.
- `str(obj)` defaults to `str(<display value>)`.
- Equality requires the same concrete class and equal wrapped values.
- Instances reject attribute mutation after construction.
- Shallow and deep copy create equal new instances.

Use `ValueObject[T]` directly when no reusable class already represents the needed rule.

## Validation Hooks

Use `@validation(order=N)` for rejection rules. A validation method receives `value` and returns `None`.

```python
from value_object_pattern import ValueObject, validation


class PositiveQuantity(ValueObject[int]):
    @validation(order=0)
    def _ensure_value_is_integer(self, value: int) -> None:
        if type(value) is not int:
            raise TypeError('PositiveQuantity value must be an integer.')

    @validation(order=1)
    def _ensure_value_is_positive(self, value: int) -> None:
        if value <= 0:
            raise ValueError('PositiveQuantity value must be positive.')
```

Hooks from parent classes run first. Inside one class, validation methods run in ascending `order`, then methods without an explicit order run by method name. Prefer explicit order when one validation depends on another.

Reusable validators delegate failures through protected `_raise_*` methods. Override those methods when a domain value object needs custom exception types or context. Do not override `_validate()` merely to replace reusable exceptions; that duplicates ordering and can bypass inherited rules.

`@validation(order=N, early_process=True)` passes both `value` and `processed_value` after running processors early. Use this only when validation must inspect normalized/coerced input before storage.

## Processing Hooks

Use `@process(order=N)` for deterministic normalization. A process method receives the current value and returns the next value.

```python
from value_object_pattern import process
from value_object_pattern.usables import StringValueObject


class LowerTrimmedName(StringValueObject):
    @process(order=0)
    def _trim(self, value: str) -> str:
        return value.strip()

    @process(order=1)
    def _lower(self, value: str) -> str:
        return value.lower()
```

Processing normally runs after validation. If a validator uses `early_process=True`, processing is run before that validator and the processed value is cached for storage.

Validation and processing hooks are discovered once per concrete class and cached by default. If a class adds, removes, or replaces decorated hooks at runtime, disable that optimization for the class so each construction rediscovers its hooks:

```python
from value_object_pattern import ValueObject


class DynamicValueObject(ValueObject[str]):
    _cache_decorated_methods = False
```

Prefer the default cache for classes whose hook definitions are static.

## Compare And Sort Value Objects

Value objects with a natural order support `<`, `<=`, `>`, and `>=`, so `sorted()`, `min()`, and `max()` work without a `key`:

| Value objects                                                                   | Order                                        |
| ------------------------------------------------------------------------------- | -------------------------------------------- |
| `IntegerValueObject`, `FloatValueObject`, `NumberValueObject`                   | Number                                       |
| `DateValueObject`, `DatetimeValueObject`, `DurationValueObject`                 | Time                                         |
| `UuidValueObject`, `StringUuidValueObject`, `UlidValueObject`                   | Identifier value                             |
| `SemanticVersionValueObject`                                                    | Major, minor, and patch as numbers           |
| `IpAddressValueObject`, `Ipv4AddressValueObject`, `Ipv6AddressValueObject`      | Address; IPv4 and IPv6 cannot be compared    |

```python
from value_object_pattern.usables import IntegerValueObject
from value_object_pattern.usables.internet import SemanticVersionValueObject


class Age(IntegerValueObject):
    pass


assert Age(value=2) < Age(value=10)
assert max(Age(value=2), Age(value=10)).value == 10
assert SemanticVersionValueObject(value='1.9.0') < SemanticVersionValueObject(value='1.10.0')
```

- Every subclass inherits the operators. Override `_get_comparison_value()` in the subclass to order by another value.
- Objects are comparable when one is an instance of the class of the other. Comparing unrelated classes, or a primitive, raises `TypeError`.
- Comparing datetimes with and without a timezone raises `TypeError`, as in Python. `UtcDatetimeValueObject` avoids the problem.
- General text, codes, booleans, and enums have no operators. Implement `__lt__` in your own class when it has an order.

## Limit Length And Range

Compose `LengthValueObject` with a string, bytes, or collection value object, and `RangeValueObject` with a number, date, datetime, or duration value object:

```python
from value_object_pattern import LengthValueObject, RangeValueObject
from value_object_pattern.models.collections import ListValueObject
from value_object_pattern.usables import IntegerValueObject, StringValueObject


class PlanName(StringValueObject, LengthValueObject):
    MIN_LENGTH = 3
    MAX_LENGTH = 32


class Tags(ListValueObject[str], LengthValueObject):
    MAX_LENGTH = 10


class Percentage(IntegerValueObject, RangeValueObject):
    MIN_VALUE = 0
    MAX_VALUE = 100


assert PlanName(value='basic').value == 'basic'
assert Tags(value=['python']).add(item='typing').value == ['python', 'typing']
assert Percentage(value=100).value == 100
```

| Marker              | Limits                     | Error hooks                                                       |
| ------------------- | -------------------------- | ----------------------------------------------------------------- |
| `LengthValueObject` | `MIN_LENGTH`, `MAX_LENGTH` | `_raise_value_is_too_short(value)`, `_raise_value_is_too_long(value)` |
| `RangeValueObject`  | `MIN_VALUE`, `MAX_VALUE`   | `_raise_value_is_too_low(value)`, `_raise_value_is_too_high(value)`   |

- The limits are inclusive. `None`, the default, means no limit.
- The limits are public class attributes, so a schema can reuse them, for example `Field(min_length=PlanName.MIN_LENGTH, max_length=PlanName.MAX_LENGTH)` or `Field(ge=Percentage.MIN_VALUE, le=Percentage.MAX_VALUE)`.
- Type checkers infer the type of a limit from its value, so `PlanName.MIN_LENGTH` is an `int`.
- Without an override, the hooks raise `ValueError`. Both markers work in either inheritance order, and their rules run after the type checks and before `@process` hooks.
- In a collection, the length is the number of items, and the rule also applies to update helpers.
- When several markers are combined, their rules run in the order of the bases.
- Defining a class with a minimum greater than the maximum raises `ValueError`. A length limit must be a non-negative integer.
- `RangeValueObject` rejects NaN when a limit is set.

## Class-Level Properties

`classproperty(function)` from `value_object_pattern.decorators` is a read-only descriptor like `@property`, but its getter receives the class. The value is available from the class and from instances. It raises `TypeError` when the wrapped object is not callable.

```python
from value_object_pattern.decorators import classproperty


class Currency:
    _code = 'EUR'

    @classproperty
    def code(cls) -> str:
        return cls._code


assert Currency.code == 'EUR'
```

## Choosing A Base Class

- Use `ValueObject[T]` for a new primitive or object-backed domain concept.
- Use a reusable base class such as `StringValueObject`, `NotEmptyStringValueObject`, or `PositiveIntegerValueObject` when it already enforces part of the rule.
- Use `EnumerationValueObject[E]` for enum-backed values that should accept enum members or raw enum values.
- Use `UnionValueObject[T]` when the stored value may be one of several annotated types and conversion should try the union candidates in order.
- Use the typed collection value objects when the collection itself has domain meaning. Concrete list, dictionary, tuple, set, and frozen-set wrappers enforce exact outer types; sequence and mapping wrappers accept their broader standard-library protocols. Every collection class supports named subclasses and inline construction.
- Use `BaseModel` for aggregate-like models with multiple attributes and primitive conversion.

## EnumerationValueObject

`EnumerationValueObject[E]` validates against an `Enum` subclass and stores the enum member. Input can be an enum member or a raw enum value.

```python
from enum import Enum, unique

from value_object_pattern import EnumerationValueObject


@unique
class OrderStatus(Enum):
    DRAFT = 'draft'
    PAID = 'paid'


class OrderStatusValue(EnumerationValueObject[OrderStatus]):
    pass


assert OrderStatusValue(value='paid').value is OrderStatus.PAID
```

Parameterize the subclass. Unparameterized subclasses raise at class creation.

## UnionValueObject

`UnionValueObject[T]` stores the first union candidate that can represent the input. It supports primitives, `ValueObject` subclasses, `BaseModel` subclasses, enums, nested collections, and unions. Use a named subclass for reusable domain concepts, or construct `UnionValueObject[T]` inline for local conversion.

```python
from value_object_pattern import UnionValueObject
from value_object_pattern.usables import PositiveIntegerValueObject


class IdOrSlug(UnionValueObject[PositiveIntegerValueObject | str]):
    pass


assert isinstance(IdOrSlug(value=10).value, PositiveIntegerValueObject)
assert IdOrSlug(value='tenant-a').value == 'tenant-a'
assert isinstance(UnionValueObject[PositiveIntegerValueObject | str](value=10).value, PositiveIntegerValueObject)
```

Candidate order matters. Put more specific or richer candidates before broader primitives when both could match. When no candidate matches, named subclasses can override `_raise_value_is_not_of_type()` to raise a domain-specific error.

## Display Overrides

Override `_value_for_display()` when a regular value object's `str()` and `repr()` should differ from its stored value. For secret display redaction, compose the non-generic `SecretValueObject` marker with any typed value object. The marker takes precedence over normal display hooks, works in either inheritance order, and preserves raw primitive conversion. Redaction is not encryption.

```python
from value_object_pattern import SecretValueObject
from value_object_pattern.usables import StringValueObject


class SecretToken(StringValueObject, SecretValueObject):
    pass


token = SecretToken(value='secret')
assert str(token) == '********'
assert token.value == 'secret'
```

Construction errors of a `SecretValueObject`, and of collections, unions, and models that contain one, show `********` instead of the raw value. If the original message contains the value in another place, it is replaced with a generic message. The message is masked, not custom attributes or local variables of the error.

## Pickle

Value objects support `pickle`. The stored value is restored without running validation or processing again. The pickled data contains the raw value, also for secrets. Load only trusted data. An inline class nested inside another inline class, such as `ListValueObject[ListValueObject[int]]`, needs a named subclass.

## Handle Invalid Values With A Fallback

A constructor raises for an invalid value. Compose `FallbackValueObject` with a value object when the class should decide what the constructor returns instead, and override `_on_invalid_value(value=..., error=...)`:

```python
from typing import Any

from value_object_pattern import FallbackValueObject
from value_object_pattern.usables import NotEmptyStringValueObject


class MachineId(NotEmptyStringValueObject, FallbackValueObject[None]):
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> None:
        return None


machine_id = MachineId(value='')

assert machine_id is None
assert MachineId(value='machine-1').value == 'machine-1'
```

- The marker works in either inheritance order. Without an override, the constructor raises the original error.
- The override can return anything, such as `None`, another instance, or a different object, or raise a domain error. The result is not validated.
- The type argument declares what the constructor can return besides an instance of the class. With `FallbackValueObject[None]`, `ty` infers `MachineId | None`. Use `Never` when the hook only returns instances of the class or raises. It is not enforced at runtime.
- The hook receives every `Exception` raised during construction, including programming errors inside validation and process hooks. Do not log `value` for secrets, because it is the raw value.
- Wrong constructor arguments and an invalid `title` or `parameter` always raise.
- Building the same class with another invalid value inside the hook raises instead of calling the hook again.
- `BaseModel` conversion and typed collections accept a fallback that the annotation allows. A `None` fallback is valid for `MachineId | None` and raises `TypeError` for `MachineId`.
- Unions first try every candidate without fallbacks. The hook runs only when no candidate accepts the value, so `None` for a `MachineId | None` field never reaches it.
- When a union or a model field with a union annotation rejects the fallback, or the hook raises, it raises its own `TypeError` instead of the hook error.
- Type checkers expect only `value`, `title`, and `parameter` in the constructor of a class with this marker. Additional constructor arguments work at runtime but are reported by the type checker.
- A class with this marker cannot also inherit from a class with an unrelated metaclass, such as a `Protocol`.

## Error Context

Reusable validators can report domain-specific names through `title` and `parameter`.

```python
from value_object_pattern.usables import NotEmptyStringValueObject


NotEmptyStringValueObject(value='Ada', title='User', parameter='name')
```

When validation fails, the error message uses the supplied context instead of the reusable class name and default `value` parameter. For example, `NotEmptyStringValueObject(value='', title='User', parameter='name')` raises `ValueError('User name <<<>>> is an empty string. Only non-empty strings are allowed.')`.

- `title` defaults to the concrete class name and replaces every class name from the hierarchy in the message.
- `parameter` defaults to `value` and replaces the first occurrence of `value` in the message.
- Both must be non-empty strings, and `title` must be trimmed: a non-string raises `TypeError`, an empty or untrimmed value raises `ValueError`.
- `.title` and `.parameter` return the stored context; `repr()` and equality ignore it.
