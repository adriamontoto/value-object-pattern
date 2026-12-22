from sys import version_info
from typing import Generic, TypeVar

if version_info >= (3, 12):
    pass  # pragma: no cover
else:
    pass  # pragma: no cover

from pytest import MonkeyPatch, mark

from value_object_pattern import ValueObject

TItem = TypeVar('TItem')


class GenericFirstValueObject(Generic[TItem], ValueObject[int]):  # noqa: PYI059, UP046
    pass


class OriginSkippingValueObject(ValueObject[int]):
    pass


class NotValueObjectOrigin:
    __origin__ = str


@mark.unit_testing
def test_value_object_type_skips_plain_generic_orig_base() -> None:
    assert GenericFirstValueObject.type() is int


@mark.unit_testing
def test_value_object_type_skips_non_value_object_orig_base(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(
        OriginSkippingValueObject,
        '__orig_bases__',
        (NotValueObjectOrigin(), *OriginSkippingValueObject.__orig_bases__),  # type: ignore[ty:missing-attribute]
    )

    assert OriginSkippingValueObject.type() is int
