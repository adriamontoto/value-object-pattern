from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, NoReturn

from pytest import mark, raises as assert_raises

from value_object_pattern import BaseModel, SecretValueObject, validation
from value_object_pattern.models.collections import (
    ListValueObject,
    SequenceValueObject,
    TupleValueObject,
    UniqueItemsValueObject,
)
from value_object_pattern.usables import IntegerValueObject, StringValueObject


class Tags(ListValueObject[str], UniqueItemsValueObject):
    pass


class TagsMarkerFirst(UniqueItemsValueObject, ListValueObject[str]):
    pass


class DuplicatedTagError(ValueError):
    pass


class Component(BaseModel):
    def __init__(self, name: str, version: int) -> None:
        self.name = name
        self.version = version


class Components(ListValueObject[Component], UniqueItemsValueObject):
    @override
    def _get_unique_key(self, *, item: Component) -> str:
        return item.name

    @override
    def _raise_item_is_duplicated(self, *, value: Any, item: Component) -> NoReturn:
        raise DuplicatedTagError(f'The component {item.name} is repeated.')


class TagsWithCustomError(ListValueObject[str], UniqueItemsValueObject):
    @override
    def _raise_item_is_duplicated(self, *, value: Any, item: Any) -> NoReturn:
        raise DuplicatedTagError(f'The tag {item} is repeated in {len(value)} tags.')


@mark.unit_testing
def test_unique_items_value_object_accepts_unique_items() -> None:
    assert Tags(value=['python', 'typing']).value == ['python', 'typing']


@mark.unit_testing
def test_unique_items_value_object_accepts_empty_collection() -> None:
    assert Tags(value=[]).value == []


@mark.unit_testing
def test_unique_items_value_object_raises_when_item_is_duplicated() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r"^Tags value <<<\['python', 'typing', 'python'\]>>> contains the duplicated item <<<python>>>\. Only unique items are allowed\.$",  # noqa: E501
    ):
        Tags(value=['python', 'typing', 'python'])


@mark.unit_testing
def test_unique_items_value_object_raises_when_marker_is_first_base() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r"^TagsMarkerFirst value <<<\['python', 'python'\]>>> contains the duplicated item <<<python>>>\. Only unique items are allowed\.$",  # noqa: E501
    ):
        TagsMarkerFirst(value=['python', 'python'])


@mark.unit_testing
def test_unique_items_value_object_uses_title_and_parameter_in_error() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r"^Article tags <<<\['python', 'python'\]>>> contains the duplicated item <<<python>>>\. Only unique items are allowed\.$",  # noqa: E501
    ):
        Tags(value=['python', 'python'], title='Article', parameter='tags')


@mark.unit_testing
def test_unique_items_value_object_checks_collection_type_first() -> None:
    value: Any = 5

    with assert_raises(
        expected_exception=TypeError,
        match=r'^Tags value <<<5>>> must be a list\. Got <<<int>>> type\.$',
    ):
        Tags(value=value)


@mark.unit_testing
def test_unique_items_value_object_checks_collection_type_first_when_marker_is_first_base() -> None:
    value: Any = 5

    with assert_raises(
        expected_exception=TypeError,
        match=r'^TagsMarkerFirst value <<<5>>> must be a list\. Got <<<int>>> type\.$',
    ):
        TagsMarkerFirst(value=value)


@mark.unit_testing
def test_unique_items_value_object_can_raise_custom_error() -> None:
    with assert_raises(
        expected_exception=DuplicatedTagError,
        match=r'^The tag python is repeated in 2 tags\.$',
    ):
        TagsWithCustomError(value=['python', 'python'])


@mark.unit_testing
def test_unique_items_value_object_raises_when_unique_key_is_duplicated() -> None:
    with assert_raises(expected_exception=DuplicatedTagError, match=r'^The component agent is repeated\.$'):
        Components(value=[Component(name='agent', version=1), Component(name='agent', version=2)])


@mark.unit_testing
def test_unique_items_value_object_accepts_items_with_different_unique_keys() -> None:
    components = Components(value=[Component(name='agent', version=1), Component(name='daemon', version=1)])

    assert [component.name for component in components.value] == ['agent', 'daemon']


@mark.unit_testing
def test_unique_items_value_object_raises_when_update_adds_duplicate() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r"^Tags value <<<\['python', 'python'\]>>> contains the duplicated item <<<python>>>\. Only unique items are allowed\.$",  # noqa: E501
    ):
        Tags(value=['python']).add(item='python')


@mark.unit_testing
def test_unique_items_value_object_compares_converted_items() -> None:
    class Numbers(ListValueObject[IntegerValueObject], UniqueItemsValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Numbers value <<<\[IntegerValueObject\(value=1\), IntegerValueObject\(value=1\)\]>>> contains the duplicated item <<<1>>>\. Only unique items are allowed\.$',  # noqa: E501
    ):
        Numbers(value=[1, IntegerValueObject(value=1)])


@mark.unit_testing
def test_unique_items_value_object_raises_when_unhashable_item_is_duplicated() -> None:
    class Groups(ListValueObject[list[int]], UniqueItemsValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Groups value <<<\[\[1\], \[2\], \[1\]\]>>> contains the duplicated item <<<\[1\]>>>\. Only unique items are allowed\.$',  # noqa: E501
    ):
        Groups(value=[[1], [2], [1]])


@mark.unit_testing
def test_unique_items_value_object_works_with_tuple() -> None:
    class Numbers(TupleValueObject[int], UniqueItemsValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Numbers value <<<\(1, 1\)>>> contains the duplicated item <<<1>>>\. Only unique items are allowed\.$',
    ):
        Numbers(value=(1, 1))


@mark.unit_testing
def test_unique_items_value_object_works_with_sequence() -> None:
    class Numbers(SequenceValueObject[int], UniqueItemsValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Numbers value <<<\(1, 1\)>>> contains the duplicated item <<<1>>>\. Only unique items are allowed\.$',
    ):
        Numbers(value=(1, 1))


@mark.unit_testing
def test_unique_items_value_object_masks_secret_items() -> None:
    class Token(StringValueObject, SecretValueObject):
        pass

    class Tokens(ListValueObject[Token], UniqueItemsValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Tokens value <<<\*\*\*\*\*\*\*\*>>> contains the duplicated item <<<\*\*\*\*\*\*\*\*>>>\. Only unique items are allowed\.$',  # noqa: E501
    ):
        Tokens(value=['hidden', 'hidden'])


@mark.unit_testing
def test_unique_items_value_object_masks_raw_secret_in_custom_error() -> None:
    class Token(StringValueObject, SecretValueObject):
        pass

    class Tokens(ListValueObject[Token], UniqueItemsValueObject):
        @override
        def _raise_item_is_duplicated(self, *, value: Any, item: Any) -> NoReturn:
            raise DuplicatedTagError(f'The token {item.value} is repeated.')

    with assert_raises(expected_exception=DuplicatedTagError, match=r'^Tokens value is not valid\.$'):
        Tokens(value=['hidden', 'hidden'])


@mark.unit_testing
def test_unique_items_value_object_runs_before_hooks_of_composing_class() -> None:
    class LimitedTags(UniqueItemsValueObject, ListValueObject[str]):
        @validation(order=0)
        def _reject(self, value: list[str]) -> None:
            raise ValueError('LimitedTags value is rejected.')

    with assert_raises(
        expected_exception=ValueError,
        match=r"^LimitedTags value <<<\['a', 'a'\]>>> contains the duplicated item <<<a>>>\. Only unique items are allowed\.$",  # noqa: E501
    ):
        LimitedTags(value=['a', 'a'])


@mark.unit_testing
def test_unique_items_value_object_works_when_marker_is_subclassed() -> None:
    class CustomMarker(UniqueItemsValueObject):
        pass

    class CustomTags(CustomMarker, ListValueObject[str]):
        pass

    value: Any = 5

    with assert_raises(
        expected_exception=TypeError,
        match=r'^CustomTags value <<<5>>> must be a list\. Got <<<int>>> type\.$',
    ):
        CustomTags(value=value)
