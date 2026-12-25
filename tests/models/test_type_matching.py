import typing
from types import GenericAlias
from typing import Any, cast

from pytest import MonkeyPatch, mark, raises as assert_raises

from value_object_pattern.models.type_matching import matches_expected_type, resolve_type_alias


class FakeTypeAlias:
    def __init__(self, value: Any) -> None:
        self.__value__ = value


@mark.unit_testing
def test_matches_expected_type_non_class_expected_type_with_tuple_is_supported() -> None:
    assert matches_expected_type(value=7, expected_type=(int, str))
    assert not matches_expected_type(value=7.5, expected_type=(int, str))


@mark.unit_testing
def test_matches_expected_type_returns_false_when_isinstance_raises_type_error() -> None:
    assert not matches_expected_type(value='x', expected_type=cast(Any, object()))


@mark.unit_testing
def test_matches_expected_type_rejects_value_with_different_collection_type() -> None:
    assert not matches_expected_type(value=(1, 2), expected_type=list[int])


@mark.unit_testing
def test_matches_expected_type_collection_without_item_types_only_checks_container() -> None:
    assert matches_expected_type(value=[1, 'a'], expected_type=GenericAlias(list, ()))


@mark.unit_testing
def test_matches_expected_type_checks_set_items() -> None:
    assert matches_expected_type(value={1, 2}, expected_type=set[int])
    assert not matches_expected_type(value={1, 'a'}, expected_type=set[int])


@mark.unit_testing
def test_matches_expected_type_checks_dict_keys_and_values() -> None:
    assert matches_expected_type(value={'a': 1}, expected_type=dict[str, int])
    assert not matches_expected_type(value={'a': 'b'}, expected_type=dict[str, int])


@mark.unit_testing
def test_matches_expected_type_checks_every_item_of_variadic_tuple() -> None:
    assert matches_expected_type(value=(1, 2, 3), expected_type=tuple[int, ...])
    assert not matches_expected_type(value=(1, 'a'), expected_type=tuple[int, ...])


@mark.unit_testing
def test_matches_expected_type_empty_tuple_annotation_accepts_empty_tuple() -> None:
    assert matches_expected_type(value=(), expected_type=tuple[()])


@mark.unit_testing
def test_matches_expected_type_empty_tuple_annotation_rejects_non_empty_tuple() -> None:
    assert not matches_expected_type(value=(1,), expected_type=tuple[()])


@mark.unit_testing
def test_matches_expected_type_fixed_tuple_accepts_matching_positions() -> None:
    assert matches_expected_type(value=(1, 'a'), expected_type=tuple[int, str])


@mark.unit_testing
def test_matches_expected_type_fixed_tuple_rejects_different_length() -> None:
    assert not matches_expected_type(value=(1,), expected_type=tuple[int, str])


@mark.unit_testing
def test_matches_expected_type_fixed_tuple_rejects_different_position_types() -> None:
    assert not matches_expected_type(value=('a', 1), expected_type=tuple[int, str])


@mark.unit_testing
def test_resolve_type_alias_returns_non_alias_annotation_unchanged() -> None:
    assert resolve_type_alias(int | str) == int | str


@mark.unit_testing
def test_resolve_type_alias_unwraps_nested_aliases(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(typing, 'TypeAliasType', FakeTypeAlias, raising=False)

    assert resolve_type_alias(FakeTypeAlias(value=FakeTypeAlias(value=int))) is int


@mark.unit_testing
def test_resolve_type_alias_rejects_recursive_aliases(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(typing, 'TypeAliasType', FakeTypeAlias, raising=False)
    first_alias = FakeTypeAlias(value=None)
    second_alias = FakeTypeAlias(value=first_alias)
    first_alias.__value__ = second_alias

    with assert_raises(
        expected_exception=ValueError,
        match=r'Recursive type aliases are not supported\.',
    ):
        resolve_type_alias(first_alias)


@mark.unit_testing
def test_matches_expected_type_resolves_aliases(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(typing, 'TypeAliasType', FakeTypeAlias, raising=False)
    alias = FakeTypeAlias(value=int | str)

    assert matches_expected_type(value='a', expected_type=alias)
    assert not matches_expected_type(value=1.5, expected_type=alias)


@mark.unit_testing
def test_matches_expected_type_returns_false_when_none_type_expected_and_value_is_not_none() -> None:
    assert not matches_expected_type(value=1, expected_type=type(None))


@mark.unit_testing
def test_matches_expected_type_returns_false_when_bool_expected_and_value_is_not_bool() -> None:
    assert not matches_expected_type(value=1, expected_type=bool)
