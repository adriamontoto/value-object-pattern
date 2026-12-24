from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, NoReturn

from pytest import mark, raises as assert_raises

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


class Tags(ListValueObject[str], NotEmptyCollectionValueObject):
    pass


class TagsMarkerFirst(NotEmptyCollectionValueObject, ListValueObject[str]):
    pass


class MissingTagsError(ValueError):
    pass


class TagsWithCustomError(ListValueObject[str], NotEmptyCollectionValueObject):
    @override
    def _raise_value_is_empty(self, value: Any) -> NoReturn:
        raise MissingTagsError('Add at least one tag.')


@mark.unit_testing
def test_not_empty_collection_value_object_accepts_collection_with_items() -> None:
    assert Tags(value=['python']).value == ['python']


@mark.unit_testing
def test_not_empty_collection_value_object_raises_when_collection_is_empty() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Tags value <<<\[\]>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Tags(value=[])


@mark.unit_testing
def test_not_empty_collection_value_object_raises_when_marker_is_first_base() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^TagsMarkerFirst value <<<\[\]>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        TagsMarkerFirst(value=[])


@mark.unit_testing
def test_not_empty_collection_value_object_uses_title_and_parameter_in_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Article tags <<<\[\]>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Tags(value=[], title='Article', parameter='tags')


@mark.unit_testing
def test_not_empty_collection_value_object_checks_collection_type_first_when_marker_is_first_base() -> None:
    value: Any = 5

    with assert_raises(
        expected_exception=TypeError,
        match=r'^TagsMarkerFirst value <<<5>>> must be a list\. Got <<<int>>> type\.$',
    ):
        TagsMarkerFirst(value=value)


@mark.unit_testing
def test_not_empty_collection_value_object_can_raise_custom_error() -> None:
    with assert_raises(
        expected_exception=MissingTagsError,
        match=r'^Add at least one tag\.$',
    ):
        TagsWithCustomError(value=[])


@mark.unit_testing
def test_not_empty_collection_value_object_raises_when_update_removes_last_item() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Tags value <<<\[\]>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Tags(value=['python']).delete(item='python')


@mark.unit_testing
def test_not_empty_collection_value_object_works_with_dict() -> None:
    class Items(DictValueObject[str, int], NotEmptyCollectionValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Items value <<<\{\}>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Items(value={})


@mark.unit_testing
def test_not_empty_collection_value_object_works_with_mapping() -> None:
    class Items(MappingValueObject[str, int], NotEmptyCollectionValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Items value <<<\{\}>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Items(value={})


@mark.unit_testing
def test_not_empty_collection_value_object_works_with_sequence() -> None:
    class Items(SequenceValueObject[int], NotEmptyCollectionValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Items value <<<\(\)>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Items(value=())


@mark.unit_testing
def test_not_empty_collection_value_object_works_with_tuple() -> None:
    class Items(TupleValueObject[int], NotEmptyCollectionValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Items value <<<\(\)>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Items(value=())


@mark.unit_testing
def test_not_empty_collection_value_object_works_with_set() -> None:
    class Items(SetValueObject[int], NotEmptyCollectionValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Items value <<<set\(\)>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Items(value=set())


@mark.unit_testing
def test_not_empty_collection_value_object_works_with_frozen_set() -> None:
    class Items(FrozenSetValueObject[int], NotEmptyCollectionValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Items value <<<frozenset\(\)>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        Items(value=frozenset())


@mark.unit_testing
def test_not_empty_collection_value_object_combines_with_unique_items_marker() -> None:
    class RequiredTags(UniqueItemsValueObject, NotEmptyCollectionValueObject, ListValueObject[str]):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^RequiredTags value <<<\[\]>>> is empty\. Only collections with at least one item are allowed\.$',
    ):
        RequiredTags(value=[])
