# Usage Guide

Value objects are small immutable wrappers that validate and optionally normalize a single value. They are useful when a plain primitive is too permissive for the domain rule.

## Define A Value Object

```python
from value_object_pattern import ValueObject, validation


class Age(ValueObject[int]):
    @validation(order=0)
    def _ensure_value_is_integer(self, value: int) -> None:
        if type(value) is not int:
            raise TypeError('Age value must be an integer.')

    @validation(order=1)
    def _ensure_value_is_positive(self, value: int) -> None:
        if value <= 0:
            raise ValueError('Age value must be positive.')
```

Construction validates immediately:

```python
age = Age(value=42)

assert age.value == 42
```

## Normalize With `@process`

Use `@process` for deterministic transformations:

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


assert LowerTrimmedName(value='  ADA  ').value == 'ada'
```

Processing runs after validation unless a validator opts into early processing. A validator declared with `@validation(order=N, early_process=True)` receives both the raw `value` and the `processed_value`, so it can check the normalized form before the value is stored:

```python
from value_object_pattern import process, validation
from value_object_pattern.usables import StringValueObject


class ProductCode(StringValueObject):
    @process(order=0)
    def _upper(self, value: str) -> str:
        return value.upper()

    @validation(order=0, early_process=True)
    def _ensure_prefix(self, value: str, processed_value: str) -> None:
        if not processed_value.startswith('SKU-'):
            raise ValueError(f'ProductCode value <<<{value}>>> must start with SKU-.')


assert ProductCode(value='sku-1').value == 'SKU-1'
```

## Customize Error Context

`title` and `parameter` make reusable validators report domain-specific errors:

```python
from value_object_pattern.usables import NotEmptyStringValueObject

name = NotEmptyStringValueObject(value='Ada', title='User', parameter='name')
```

If validation fails, the error message uses `User name` instead of the reusable class name and default `value` parameter:

```python
from value_object_pattern.usables import NotEmptyStringValueObject

try:
    NotEmptyStringValueObject(value='', title='User', parameter='name')
except ValueError as error:
    assert str(error) == 'User name <<<>>> is an empty string. Only non-empty strings are allowed.'
```

- `title` defaults to the concrete class name. It replaces the name of every class in the value object's hierarchy that appears in the error message.
- `parameter` defaults to `value`. It replaces the first occurrence of `value` in the error message.
- Both must be non-empty strings. `title` must also be trimmed. Otherwise the constructor raises `TypeError` for a non-string and `ValueError` for an empty or untrimmed value.
- The `.title` and `.parameter` properties return the stored context. `repr()` and equality ignore them.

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

## Decorators

| Decorator                                            | Import from                       | Purpose                                                 |
| ---------------------------------------------------- | --------------------------------- | ------------------------------------------------------- |
| `@validation(order=None, early_process=False)`       | `value_object_pattern`            | Rejects invalid input; the method returns `None`.       |
| `@process(order=None)`                               | `value_object_pattern`            | Returns the next value; the last result is stored.      |
| `@classproperty`                                     | `value_object_pattern.decorators` | Read-only property computed from the class.             |

Validation and process hooks run parent classes first. Inside one class, hooks with an explicit `order` run in ascending order, then hooks without one run by method name. Give every hook an explicit `order` when one depends on another.

## Work With Semantic Versions

`SemanticVersionValueObject` validates the normal `major.minor.patch` form defined by [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). Each component must be a non-negative ASCII integer without leading zeros. Prefixes such as `v`, pre-release identifiers, build metadata, and surrounding whitespace are rejected.

```python
from value_object_pattern.usables.internet import SemanticVersionValueObject

version = SemanticVersionValueObject(value='1.2.3')

assert (version.major, version.minor, version.patch) == (1, 2, 3)
assert version.increase_patch().value == '1.2.4'
assert version.increase_minor().value == '1.3.0'
assert version.increase_major().value == '2.0.0'
assert version.value == '1.2.3'

# Keep the returned object when the domain should advance to the next version.
version = version.increase_patch()
assert version.value == '1.2.4'
```

Value objects are immutable, so each increment returns a new instance. Increasing minor resets patch to zero; increasing major resets minor and patch to zero. Increment methods preserve the concrete subclass, `title`, and `parameter`, and run construction validation again, including any additional subclass rules.

## Use BaseModel For Aggregates

`BaseModel` helps convert nested value objects to and from primitives:

```python
from value_object_pattern import BaseModel
from value_object_pattern.usables import NotEmptyStringValueObject, PositiveIntegerValueObject


class User(BaseModel):
    def __init__(self, name: NotEmptyStringValueObject, age: PositiveIntegerValueObject) -> None:
        self.name = name
        self.age = age


user = User.from_primitives(primitives={'name': 'Ada', 'age': 42})

assert user.to_primitives() == {'age': 42, 'name': 'Ada'}
```

Double-underscore private attributes are omitted from public representation and primitive output.

Datetime annotations accept ISO-format strings during primitive conversion, including in nested models and collections. The parsed datetime preserves its offset; use domain validation to require an offset or normalize to UTC. Invalid datetime strings raise `ValueError` for a direct datetime annotation. Union candidates are tried in order.

## Use Collection Value Objects

Choose the collection by the outer input contract and canonical exposed value:

| Class                      | Accepted outer input                     | Canonical `.value`                         |
| -------------------------- | ---------------------------------------- | ------------------------------------------ |
| `ListValueObject[T]`       | Exact `list`                             | Defensive `list[T]` copy                   |
| `DictValueObject[K, V]`    | Exact `dict`                             | Defensive `dict[K, V]` copy                |
| `SequenceValueObject[T]`   | Non-text `collections.abc.Sequence`      | `tuple[T, ...]`                            |
| `TupleValueObject[T]`      | Exact `tuple`                            | `tuple[T, ...]`                            |
| `MappingValueObject[K, V]` | Any `collections.abc.Mapping`            | Read-only mapping over a defensive snapshot |
| `SetValueObject[T]`        | Exact `set`                              | Defensive `set[T]` copy                    |
| `FrozenSetValueObject[T]`  | Exact `frozenset`                        | `frozenset[T]`                             |

Each collection supports a named subclass for a domain concept and inline construction for local validation.

```python
from value_object_pattern.models.collections import (
    DictValueObject,
    FrozenSetValueObject,
    ListValueObject,
    MappingValueObject,
    SequenceValueObject,
    SetValueObject,
    TupleValueObject,
)


class Quantities(ListValueObject[int]):
    pass


class StockBySku(DictValueObject[str, int]):
    pass


quantities = Quantities(value=[1, 2])
updated_quantities = quantities.add(item=3)
stock = StockBySku(value={'sku-1': 10}).set(key='sku-2', value=5)
sequence = SequenceValueObject[int](value=range(3))
tuple_value = TupleValueObject[int](value=(1, 2))
read_only_stock = MappingValueObject[str, int](value={'sku-1': 10})
tags = SetValueObject[str](value={'python'}).add(item='typing')
frozen_tags = FrozenSetValueObject[str](value=frozenset({'python'})).add(item='typing')

assert quantities.value == [1, 2]
assert updated_quantities.to_primitives() == [1, 2, 3]
assert stock.to_primitives() == {'sku-1': 10, 'sku-2': 5}
assert sequence.value == (0, 1, 2)
assert tuple_value.value == (1, 2)
assert dict(read_only_stock.value) == {'sku-1': 10}
assert tags.value == {'python', 'typing'}
assert frozen_tags.value == frozenset({'python', 'typing'})
```

Collection constructors and update helpers accept primitive items, already-created typed items, or a mixture of both. Helpers return new value-object instances rather than mutating the original object. `ListValueObject`, `DictValueObject`, `TupleValueObject`, `SetValueObject`, and `FrozenSetValueObject` require their concrete outer collection type. `SequenceValueObject` accepts non-scalar sequences and normalizes them to tuples, while `MappingValueObject` accepts any mapping and exposes a read-only snapshot. Collection inputs and `.value` use shallow defensive boundaries, and set wrappers provide persistent set algebra.

List and sequence wrappers provide `add`, `extend`, `insert`, `replace`, `remove_at`, `delete`, and `delete_all`. Dictionary and mapping wrappers provide `get`, `set`, `merge`, and `delete`. Set wrappers provide `add`, `update`, `remove`, and `discard`.

List, sequence, and tuple wrappers also provide `count(item)` and `index(item, start, stop)`, which convert primitive items like the update helpers. Every collection wrapper provides `is_empty()`.

Set and frozen-set wrappers provide keyword-only set algebra. `union`, `intersection`, `difference`, and `symmetric_difference` return a new wrapper. `issubset`, `issuperset`, and `isdisjoint` return a `bool`. Each accepts `values=` as a set or another set value object. The operators `|`, `&`, `-`, `^`, `<=`, `<`, `>=`, and `>` follow the same rules.

```python
from value_object_pattern.models.collections import ListValueObject, SetValueObject

tags = SetValueObject[str](value={'python', 'typing'})

assert tags.union(values={'mypy'}).value == {'python', 'typing', 'mypy'}
assert tags.symmetric_difference(values={'python', 'ruff'}).value == {'typing', 'ruff'}
assert tags.issubset(values={'python', 'typing', 'mypy'})
assert tags.isdisjoint(values={'ruff'})
assert (tags | {'mypy'}).value == {'python', 'typing', 'mypy'}
assert tags.value == {'python', 'typing'}

numbers = ListValueObject[int](value=[1, 2, 2, 3])
assert numbers.count(2) == 2
assert numbers.index(2) == 1
assert not numbers.is_empty()
```

### Require Unique Or At Least One Item

Compose these markers with a collection value object to add a rule. They work in either inheritance order and can be combined:

| Marker                          | Rule                                 | Error hook                                 |
| ------------------------------- | ------------------------------------ | ------------------------------------------ |
| `UniqueItemsValueObject`        | Rejects duplicated items.            | `_raise_item_is_duplicated(value=, item=)` |
| `NotEmptyCollectionValueObject` | Requires at least one item.          | `_raise_value_is_empty(value=)`            |

```python
from typing import Any, NoReturn

from value_object_pattern.models.collections import (
    ListValueObject,
    NotEmptyCollectionValueObject,
    UniqueItemsValueObject,
)


class DuplicatedTagError(ValueError):
    pass


class Tags(ListValueObject[str], UniqueItemsValueObject, NotEmptyCollectionValueObject):
    def _raise_item_is_duplicated(self, *, value: Any, item: Any) -> NoReturn:
        raise DuplicatedTagError(f'The tag {item} is repeated.')


tags = Tags(value=['python']).add(item='typing')

assert tags.value == ['python', 'typing']

try:
    tags.add(item='python')
except DuplicatedTagError as error:
    assert str(error) == 'The tag python is repeated.'
```

- Without an override, both hooks raise `ValueError`.
- The rules also apply to the result of update helpers. For example, deleting the last item of a `NotEmptyCollectionValueObject` raises.
- Items are compared after conversion, with `==`. As in Python, `1`, `1.0`, and `True` are equal.
- Override `_get_unique_key(item=)` to compare only a part of each item, such as `return item.name`, or several parts, such as `return item.name, item.version`.
- Use `UniqueItemsValueObject` with list, sequence, and tuple wrappers. Sets and mapping keys are already unique, and mapping values are not compared.
- The rules check the items before the `@process` hooks of the collection run.

### Customize Collection Exceptions

Every error raised under a collection value object's control is routed through a protected `_raise_*` hook. Override the relevant hook in a named subclass to replace the exception type or message while keeping validation and collection operations unchanged.

```python
from typing import Any, NoReturn

from value_object_pattern.models.collections import ListValueObject


class InvalidQuantityError(TypeError):
    pass


class Quantities(ListValueObject[int]):
    def _raise_value_is_not_of_type(self, value: Any) -> NoReturn:
        raise InvalidQuantityError(f'invalid quantity: {value}')
```

Generic parameterization errors use class-level hooks such as `_raise_missing_type_arguments()`, `_raise_invalid_type_argument_count()`, and `_raise_type_argument_is_not_type()`. Instance validation and operation hooks cover outer collection types, key/item/value types, missing keys or items, indexes, tuple input, and set operands. Default hooks retain the standard exception classes and messages. Errors produced outside the wrapper's control, such as mutating the read-only `mappingproxy` returned by `MappingValueObject.value`, remain native Python errors.

## Define Class-Level Properties

`classproperty(function)` from `value_object_pattern.decorators` is a read-only descriptor that works like `@property` on the class. It raises `TypeError` when `function` is not callable. The getter receives the class, so the value is available from the class and from its instances.

```python
from value_object_pattern.decorators import classproperty


class Currency:
    _code = 'EUR'

    @classproperty
    def code(cls) -> str:
        return cls._code


assert Currency.code == 'EUR'
assert Currency().code == 'EUR'
```

## Usage Checklist

- Put domain rules in value objects instead of scattering validation across services.
- Use `@validation` for rejection rules.
- Use `@process` for normalization rules.
- Keep value objects small and focused on one wrapped value.
- Use `BaseModel` when you need nested primitive conversion.
- Prefer reusable value objects when the package already provides the needed constraint.
