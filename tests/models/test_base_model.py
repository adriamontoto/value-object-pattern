from __future__ import annotations

from copy import copy, deepcopy
from typing import Any, ForwardRef

from pytest import MonkeyPatch, mark, raises as assert_raises

from value_object_pattern import BaseModel


class Profile(BaseModel):
    name: str
    _age: int
    __private_note: str

    def __init__(self, name: str, age: int, private_note: str = 'hidden') -> None:
        self.name = name
        self._age = age
        self.__private_note = private_note


class IntOrStrModel(BaseModel):
    payload: int | str

    def __init__(self, payload: int | str) -> None:
        self.payload = payload


class DateRange(BaseModel):
    from_: int
    to: int

    def __init__(self, from_: int, to: int) -> None:
        self.from_ = from_
        self.to = to


class IntListOrStrModel(BaseModel):
    payload: list[int] | str

    def __init__(self, payload: list[int] | str) -> None:
        self.payload = payload


@mark.unit_testing
def test_base_model_repr_filters_private_attributes() -> None:
    assert repr(Profile(name='Ada', age=37, private_note='marker')) == "Profile(age=37, name='Ada')"


@mark.unit_testing
def test_base_model_str_filters_private_attributes() -> None:
    assert str(Profile(name='Ada', age=37, private_note='marker')) == 'Profile(age=37, name=Ada)'


@mark.unit_testing
def test_base_model_hash_uses_public_attributes() -> None:
    profile = Profile(name='Ada', age=37, private_note='marker')
    same_public_profile = Profile(name='Ada', age=37, private_note='another-marker')

    assert hash(profile) == hash(same_public_profile)


@mark.unit_testing
def test_base_model_equality_uses_public_attributes() -> None:
    profile = Profile(name='Ada', age=37, private_note='marker')
    same_public_profile = Profile(name='Ada', age=37, private_note='another-marker')

    assert profile == same_public_profile
    assert profile != object()


@mark.unit_testing
def test_base_model_to_dict_can_include_private_attributes() -> None:
    profile = Profile(name='Ada', age=37, private_note='marker')

    assert profile._to_dict(ignore_private=False) == {'private_note': 'marker', 'age': 37, 'name': 'Ada'}


@mark.unit_testing
def test_base_model_copy() -> None:
    profile = Profile(name='Ada', age=37, private_note='marker')

    shallow_clone = copy(profile)

    assert shallow_clone == profile
    assert shallow_clone is not profile


@mark.unit_testing
def test_base_model_deepcopy() -> None:
    profile = Profile(name='Ada', age=37, private_note='marker')

    deep_clone = deepcopy(profile)

    assert deep_clone == profile
    assert deep_clone is not profile


@mark.unit_testing
def test_base_model_deepcopy_returns_memoized_value() -> None:
    profile = Profile(name='Ada', age=37, private_note='marker')

    assert profile.__deepcopy__({id(profile): 'cached'}) == 'cached'


@mark.unit_testing
def test_base_model_from_primitives_uses_optional_constructor_parameter_default() -> None:
    assert Profile.from_primitives(primitives={'name': 'Ada', 'age': 37}).to_primitives() == {
        'age': 37,
        'name': 'Ada',
    }


@mark.unit_testing
def test_base_model_from_primitives_rejects_non_dictionary_primitives() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'Profile primitives <<<.*>>> must be a dictionary of strings. Got <<<list>>> type.',
    ):
        Profile.from_primitives(primitives=[])  # type: ignore[ty:invalid-argument-type]


@mark.unit_testing
def test_base_model_from_primitives_rejects_non_string_keys() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'Profile primitives <<<.*>>> must be a dictionary of strings. Got <<<dict>>> type.',
    ):
        Profile.from_primitives(primitives={1: 'Ada'})  # type: ignore[ty:invalid-argument-type]


@mark.unit_testing
def test_base_model_from_primitives_rejects_missing_constructor_parameters() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Profile primitives <<<extra, name>>> must contain all constructor parameters.',
    ):
        Profile.from_primitives(primitives={'name': 'Ada', 'extra': True})


@mark.unit_testing
def test_base_model_from_primitives_rejects_union_type_mismatch() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'IntOrStrModel parameter <<<payload>>> value <<<1\.5>>> must be of type <<<int \| str>>> type.',
    ):
        IntOrStrModel.from_primitives(primitives={'payload': 1.5})


@mark.unit_testing
def test_base_model_get_constructor_annotations_returns_empty_dictionary_when_type_hints_fail(
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        'value_object_pattern.models.base_model.get_type_hints',
        lambda _: (_ for _ in ()).throw(RuntimeError),
    )

    assert Profile._get_constructor_annotations() == {}


@mark.unit_testing
def test_base_model_type_label_any() -> None:
    assert BaseModel._type_label(type=Any) == 'Any'


@mark.unit_testing
def test_base_model_type_label_forward_ref() -> None:
    assert BaseModel._type_label(type=ForwardRef('Later')) == "ForwardRef('Later')"


@mark.unit_testing
def test_base_model_from_primitives_maps_keyword_keys_to_trailing_underscore_parameters() -> None:
    date_range = DateRange.from_primitives(primitives={'from': 1, 'to': 2})

    assert date_range.from_ == 1
    assert date_range.to == 2


@mark.unit_testing
def test_base_model_from_primitives_keeps_keyword_key_when_trailing_underscore_key_is_present() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DateRange primitives <<<from, from_, to>>> must contain all constructor parameters\.',
    ):
        DateRange.from_primitives(primitives={'from': 1, 'from_': 1, 'to': 2})


@mark.unit_testing
def test_base_model_from_primitives_accepts_union_collection_with_matching_items() -> None:
    assert IntListOrStrModel.from_primitives(primitives={'payload': [1, 2]}).payload == [1, 2]


@mark.unit_testing
def test_base_model_from_primitives_rejects_union_collection_with_mismatched_items() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"IntListOrStrModel parameter <<<payload>>> value <<<\[1, 'a'\]>>> must be of type <<<list \| str>>> type\.",  # noqa: E501
    ):
        IntListOrStrModel.from_primitives(primitives={'payload': [1, 'a']})


@mark.unit_testing
def test_base_model_cached_constructor_annotations_are_not_cached_when_type_hints_fail(
    monkeypatch: MonkeyPatch,
) -> None:
    class Note(BaseModel):
        def __init__(self, text: str) -> None:
            self.text = text

    monkeypatch.setattr(
        'value_object_pattern.models.base_model.get_type_hints',
        lambda _: (_ for _ in ()).throw(RuntimeError),
    )

    assert Note._get_cached_constructor_annotations() == {}
    assert '_cached_constructor_annotations' not in Note.__dict__


@mark.unit_testing
def test_base_model_cached_constructor_annotations_are_reused_while_init_is_unchanged() -> None:
    class Note(BaseModel):
        def __init__(self, text: str) -> None:
            self.text = text

    first = Note._get_cached_constructor_annotations()

    assert Note._get_cached_constructor_annotations() is first


@mark.unit_testing
def test_base_model_from_primitives_uses_new_init_after_init_is_replaced() -> None:
    class Note(BaseModel):
        def __init__(self, text: str) -> None:
            self.text = text

    Note.from_primitives(primitives={'text': 'a'})

    def replacement_init(self: Note, body: str) -> None:
        object.__setattr__(self, 'body', body)

    type.__setattr__(Note, '__init__', replacement_init)

    assert Note.from_primitives(primitives={'body': 'b'}).to_primitives() == {'body': 'b'}
