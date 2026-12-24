from typing import Any

from object_mother_pattern import IntegerMother, StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers import UlidValueObject


@mark.unit_testing
def test_ulid_value_object_normalizes_valid_value() -> None:
    value = StringMother.create(value='01arz3ndektsv4rrffq69g5fav')

    assert UlidValueObject(value=value).value == '01ARZ3NDEKTSV4RRFFQ69G5FAV'


@mark.unit_testing
def test_ulid_value_object_accepts_encoded_boundaries() -> None:
    values = ('00000000000000000000000000', '7ZZZZZZZZZZZZZZZZZZZZZZZZZ')

    for value in values:
        assert UlidValueObject(value=StringMother.create(value=value)).value == value


@mark.unit_testing
def test_ulid_value_object_rejects_invalid_values() -> None:
    invalid_values = (
        '8ZZZZZZZZZZZZZZZZZZZZZZZZZ',
        '01ARZ3NDEKTSV4RRFFQ69G5FAI',
        '01ARZ3NDEKTSV4RRFFQ69G5FA',
    )

    for invalid_value in invalid_values:
        value = StringMother.create(value=invalid_value)

        with assert_raises(
            expected_exception=ValueError,
            match=rf'UlidValueObject value <<<{invalid_value}>>> is not a valid ULID.',
        ):
            UlidValueObject(value=value)


@mark.unit_testing
def test_ulid_value_object_rejects_invalid_type() -> None:
    value: Any = IntegerMother.create(value=1)

    with assert_raises(
        expected_exception=TypeError,
        match=r'UlidValueObject value <<<1>>> must be a string. Got <<<int>>> type.',
    ):
        UlidValueObject(value=value)


@mark.unit_testing
def test_ulid_value_object_operators() -> None:
    lower = UlidValueObject(value='01ARZ3NDEKTSV4RRFFQ69G5FAV')
    higher = UlidValueObject(value='01arz3ndektsv4rrffq69g5faw')

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
