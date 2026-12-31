# Primitive Conversion

Value Object Pattern includes recursive conversion helpers for moving between primitives and richer value-object/model types. This is useful at API, persistence, messaging, and test boundaries.

## To Primitives

`to_primitives()` converts public model state recursively:

```python
from value_object_pattern import BaseModel
from value_object_pattern.usables import NotEmptyStringValueObject


class User(BaseModel):
    def __init__(self, name: NotEmptyStringValueObject) -> None:
        self.name = name


user = User(name=NotEmptyStringValueObject(value='Ada'))

assert user.to_primitives() == {'name': 'Ada'}
```

When nested in a model or typed collection, value objects convert through their stored value and enums convert through their member value. A value object composed with `SecretValueObject` redacts `str()` and `repr()` without changing primitive conversion.

Construction errors of a `SecretValueObject`, and of collections, unions, and models that contain one, show `********` instead of the raw value. If the original message contains the value in another place, it is replaced with a generic message. The message is masked, not custom attributes or local variables of the error.

## Hashing collections

`hash()` includes the contents of lists, tuples, mappings, and sets recursively. List and tuple order matters; mapping and set order does not. Cyclic collections and unsupported unhashable objects raise `TypeError`. Hashes are intended for in-process use: they can collide and are not stable fingerprints across Python processes.

Collection boundaries are shallow: nested values and models can still be mutable. A change to participating state can change the hash, so do not mutate an object while using it as a dictionary key or set member. Use equality when an exact change comparison is required.

## From Primitives

`from_primitives()` uses constructor annotations to build nested values:

```python
from value_object_pattern import BaseModel
from value_object_pattern.usables import NotEmptyStringValueObject, PositiveIntegerValueObject


class User(BaseModel):
    def __init__(self, name: NotEmptyStringValueObject, age: PositiveIntegerValueObject) -> None:
        self.name = name
        self.age = age


user = User.from_primitives(primitives={'name': 'Ada', 'age': 42})

assert isinstance(user.name, NotEmptyStringValueObject)
assert isinstance(user.age, PositiveIntegerValueObject)
```

Generic models can be annotated with type arguments, such as `Box[int]` or `list[Box[Any]]`. The dictionary is converted to `Box`, but the type arguments are not applied: an attribute annotated with a type variable keeps its primitive value.

## Collections

Typed collection constructors accept primitive items, already-created typed items, or a mixture of both. Use a named subclass when the collection has domain meaning, or construct an inline collection for local typed-collection validation. `from_primitives()` remains available when an explicit boundary-conversion name is clearer:

Collection updates are immutable: list positional helpers return new instances, and dictionary `merge()` converts and combines multiple typed or primitive entries into a new instance.

| Class                      | Accepted outer input                | `to_primitives()` outer type |
| -------------------------- | ----------------------------------- | ---------------------------- |
| `ListValueObject[T]`       | `list`                              | `list`                       |
| `DictValueObject[K, V]`    | `dict`                              | `dict`                       |
| `SequenceValueObject[T]`   | Non-text sequence                   | `tuple`                      |
| `TupleValueObject[T]`      | `tuple`                             | `tuple`                      |
| `MappingValueObject[K, V]` | Mapping                             | `dict`                       |
| `SetValueObject[T]`        | `set`                               | `set`                        |
| `FrozenSetValueObject[T]`  | `frozenset`                         | `frozenset`                  |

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
from value_object_pattern.usables import PositiveIntegerValueObject


class Quantities(ListValueObject[PositiveIntegerValueObject]):
    pass


three = PositiveIntegerValueObject(value=3)
values = Quantities(value=[1, 2, three]).add(item=4)
inline_values = ListValueObject[PositiveIntegerValueObject](value=[1, 2, three])
inline_stock = DictValueObject[str, PositiveIntegerValueObject](value={'sku-1': 10})
sequence = SequenceValueObject[PositiveIntegerValueObject](value=[1, 2])
tuple_value = TupleValueObject[PositiveIntegerValueObject](value=(1, 2))
mapping = MappingValueObject[str, PositiveIntegerValueObject](value={'sku-1': 10})
set_value = SetValueObject[PositiveIntegerValueObject](value={1, 2})
frozen = FrozenSetValueObject[PositiveIntegerValueObject](value=frozenset({1, 2}))

assert values.to_primitives() == [1, 2, 3, 4]
assert inline_values.to_primitives() == [1, 2, 3]
assert inline_stock.to_primitives() == {'sku-1': 10}
assert sequence.to_primitives() == (1, 2)
assert tuple_value.to_primitives() == (1, 2)
assert mapping.to_primitives() == {'sku-1': 10}
assert set_value.to_primitives() == {1, 2}
assert frozen.to_primitives() == frozenset({1, 2})
```

Mapping and sequence protocol wrappers snapshot their inputs. Concrete list, dictionary, tuple, set, and frozen-set wrappers require the matching outer type. All update helpers return a new wrapper, and set operators preserve the wrapper class.

## Unions

`UnionValueObject` tries union candidates in order and stores the first matching converted value. You can use a named subclass when the union has domain meaning, or construct an inline union for local conversion:

```python
from value_object_pattern import UnionValueObject
from value_object_pattern.usables import PositiveIntegerValueObject


class IdOrName(UnionValueObject[PositiveIntegerValueObject | str]):
    pass


identifier = IdOrName(value=7)
name = IdOrName(value='Ada')
inline_identifier = UnionValueObject[PositiveIntegerValueObject | str](value=7)

assert isinstance(identifier.value, PositiveIntegerValueObject)
assert name.value == 'Ada'
assert isinstance(inline_identifier.value, PositiveIntegerValueObject)
```

## Fallbacks

A value object composed with `FallbackValueObject` can convert an invalid primitive to a fallback. The annotation must allow that fallback:

```python
from typing import Any

from value_object_pattern import BaseModel, FallbackValueObject
from value_object_pattern.usables import NotEmptyStringValueObject


class MachineId(NotEmptyStringValueObject, FallbackValueObject[None]):
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> None:
        return None


class Server(BaseModel):
    def __init__(self, machine_id: MachineId | None) -> None:
        self.machine_id = machine_id


assert Server.from_primitives(primitives={'machine_id': ''}).machine_id is None
```

Annotated as `MachineId`, the same field raises `TypeError`. Unions use fallbacks only when no candidate accepts the value. See the [Usage Guide](../usage/README.md#handle-invalid-values-with-a-fallback) for every rule.

## Pickle

Value objects support `pickle`. The stored value is restored without running validation or processing again. The pickled data contains the raw value, also for secrets. Load only trusted data. An inline class nested inside another inline class, such as `ListValueObject[ListValueObject[int]]`, needs a named subclass.

## Conversion Checklist

- Add constructor annotations to `BaseModel` subclasses if you want `from_primitives()` to build rich types.
- Use primitive conversion at boundaries, not in the middle of domain logic.
- Treat `to_primitives()` output as display/API data, not necessarily secret-safe storage.
- Use explicit tests for nested model, collection, enum, and union conversion paths.
