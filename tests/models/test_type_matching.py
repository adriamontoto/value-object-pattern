from typing import Any, cast

from pytest import mark

from value_object_pattern.models.type_matching import matches_expected_type


@mark.unit_testing
def test_matches_expected_type_non_class_expected_type_with_tuple_is_supported() -> None:
    assert matches_expected_type(value=7, expected_type=(int, str))
    assert not matches_expected_type(value=7.5, expected_type=(int, str))


@mark.unit_testing
def test_matches_expected_type_returns_false_when_isinstance_raises_type_error() -> None:
    assert not matches_expected_type(value='x', expected_type=cast(Any, object()))
