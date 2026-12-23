from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from copy import copy, deepcopy
from typing import Any, Never, cast

from pytest import mark, raises as assert_raises

from value_object_pattern import (
    BaseModel,
    FallbackValueObject,
    SecretValueObject,
    UnionValueObject,
    ValueObject,
    process,
)
from value_object_pattern.models.collections import ListValueObject
from value_object_pattern.usables import NotEmptyStringValueObject


class MachineId(NotEmptyStringValueObject, FallbackValueObject[None]):
    @override
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> None:
        return None


class MachineIdMarkerFirst(FallbackValueObject[None], NotEmptyStringValueObject):
    @override
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> None:
        return None


class MachineIdWithoutHook(NotEmptyStringValueObject, FallbackValueObject[Never]):
    pass


class MachineIdWithDefault(NotEmptyStringValueObject, FallbackValueObject[Never]):
    @override
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> Any:
        return cls(value='unknown')


class MachineIdWithInvalidDefault(NotEmptyStringValueObject, FallbackValueObject[Never]):
    @override
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> Any:
        return cls(value='')


class MachineIdWithDetails(NotEmptyStringValueObject, FallbackValueObject[tuple[Any, Exception]]):
    @override
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> tuple[Any, Exception]:
        return value, error


class MachineIdWithCustomError(NotEmptyStringValueObject, FallbackValueObject[Never]):
    @override
    @classmethod
    def _on_invalid_value(cls, *, value: Any, error: Exception) -> Any:
        raise LookupError('Machine id is not available.') from error


@mark.unit_testing
def test_fallback_value_object_returns_instance_when_value_is_valid() -> None:
    machine_id = MachineId(value='machine-1', title='Machine', parameter='id')

    assert type(machine_id) is MachineId
    assert machine_id.value == 'machine-1'
    assert machine_id.title == 'Machine'
    assert machine_id.parameter == 'id'


@mark.unit_testing
def test_fallback_value_object_returns_none_from_hook() -> None:
    assert MachineId(value='') is None


@mark.unit_testing
def test_fallback_value_object_works_when_marker_is_first_base() -> None:
    assert MachineIdMarkerFirst(value='') is None

    machine_id = MachineIdMarkerFirst(value='machine-1')
    assert machine_id is not None
    assert machine_id.value == 'machine-1'


@mark.unit_testing
def test_fallback_value_object_returns_default_instance_from_hook() -> None:
    machine_id = MachineIdWithDefault(value='')

    assert type(machine_id) is MachineIdWithDefault
    assert machine_id.value == 'unknown'


@mark.unit_testing
def test_fallback_value_object_raises_original_error_when_hook_is_not_overridden() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Machine id <<<>>> is an empty string\. Only non-empty strings are allowed\.$',
    ):
        MachineIdWithoutHook(value='', title='Machine', parameter='id')


@mark.unit_testing
def test_fallback_value_object_passes_raw_value_and_error_to_hook() -> None:
    result = MachineIdWithDetails(value='', title='Machine', parameter='id')

    assert isinstance(result, tuple)
    value, error = result
    assert value == ''
    assert type(error) is ValueError
    assert str(error) == 'Machine id <<<>>> is an empty string. Only non-empty strings are allowed.'


@mark.unit_testing
def test_fallback_value_object_propagates_error_raised_by_hook() -> None:
    with assert_raises(expected_exception=LookupError, match=r'^Machine id is not available\.$') as error:
        MachineIdWithCustomError(value='')

    assert type(error.value.__cause__) is ValueError
    assert str(error.value.__cause__) == (
        'MachineIdWithCustomError value <<<>>> is an empty string. Only non-empty strings are allowed.'
    )


@mark.unit_testing
def test_fallback_value_object_raises_when_hook_builds_another_invalid_instance() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^MachineIdWithInvalidDefault value <<<>>> is an empty string\. Only non-empty strings are allowed\.$',
    ):
        MachineIdWithInvalidDefault(value='')


@mark.unit_testing
def test_fallback_value_object_handles_new_failures_after_hook_raises() -> None:
    with assert_raises(expected_exception=LookupError, match=r'^Machine id is not available\.$'):
        MachineIdWithCustomError(value='')

    with assert_raises(expected_exception=LookupError, match=r'^Machine id is not available\.$'):
        MachineIdWithCustomError(value='')


@mark.unit_testing
def test_fallback_value_object_uses_hook_when_processing_fails() -> None:
    class Port(ValueObject[Any], FallbackValueObject[int]):
        @process(order=0)
        def _convert(self, value: Any) -> int:
            return int(value)

        @override
        @classmethod
        def _on_invalid_value(cls, *, value: Any, error: Exception) -> int:
            return 0

    assert Port(value='invalid') == 0


@mark.unit_testing
def test_fallback_value_object_uses_hook_when_collection_item_is_invalid() -> None:
    class Names(ListValueObject[NotEmptyStringValueObject], FallbackValueObject[list[Any]]):
        @override
        @classmethod
        def _on_invalid_value(cls, *, value: Any, error: Exception) -> list[Any]:
            return []

    assert Names(value=['Ada', '']) == []


@mark.unit_testing
def test_fallback_value_object_raises_when_title_is_invalid() -> None:
    with assert_raises(
        expected_exception=ValueError, match=r'^ValueObject title <<<>>> must not be an empty string\.$'
    ):
        MachineId(value='machine-1', title='')


@mark.unit_testing
def test_fallback_value_object_raises_when_parameter_is_invalid() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^ValueObject parameter <<<>>> must not be an empty string\.$',
    ):
        MachineId(value='machine-1', parameter='')


@mark.unit_testing
def test_fallback_value_object_raises_when_value_argument_is_missing() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^missing a required (keyword-only )?argument: 'value'$",
    ):
        cast(Any, MachineId)()


@mark.unit_testing
def test_fallback_value_object_raises_when_value_is_positional() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'^too many positional arguments$',
    ):
        cast(Any, MachineId)('machine-1')


@mark.unit_testing
def test_fallback_value_object_raises_when_argument_is_unknown() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r"^got an unexpected keyword argument 'unknown'$",
    ):
        cast(Any, MachineId)(value='machine-1', unknown=True)


@mark.unit_testing
def test_fallback_value_object_copies_are_equal_instances() -> None:
    machine_id = MachineId(value='machine-1')

    assert copy(machine_id) == machine_id
    assert deepcopy(machine_id) == machine_id


@mark.unit_testing
def test_fallback_value_object_composes_with_secret_marker() -> None:
    class Token(NotEmptyStringValueObject, SecretValueObject, FallbackValueObject[None]):
        @override
        @classmethod
        def _on_invalid_value(cls, *, value: Any, error: Exception) -> None:
            return None

    assert str(Token(value='hidden')) == '********'
    assert Token(value='') is None


@mark.unit_testing
def test_fallback_value_object_default_instance_is_used_by_base_model() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineIdWithDefault) -> None:
            self.machine_id = machine_id

    server = Server.from_primitives(primitives={'machine_id': ''})

    assert server.machine_id.value == 'unknown'


@mark.unit_testing
def test_fallback_value_object_none_is_used_by_optional_model_field() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineId | None) -> None:
            self.machine_id = machine_id

    assert Server.from_primitives(primitives={'machine_id': ''}).machine_id is None


@mark.unit_testing
def test_fallback_value_object_none_is_rejected_by_required_model_field() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineId) -> None:
            self.machine_id = machine_id

    with assert_raises(
        expected_exception=TypeError,
        match=r'^MachineId fallback <<<None>>> must be of type <<<MachineId>>> type\. Got <<<NoneType>>> type\.$',
    ):
        Server.from_primitives(primitives={'machine_id': ''})


@mark.unit_testing
def test_fallback_value_object_none_from_nested_field_does_not_replace_optional_model() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineId) -> None:
            self.machine_id = machine_id

    class Rack(BaseModel):
        def __init__(self, server: Server | None) -> None:
            self.server = server

    with assert_raises(
        expected_exception=TypeError,
        match=r"^Rack parameter <<<server>>> value <<<\{'machine_id': ''\}>>> must be of type <<<Server \| NoneType>>> type\. Got <<<dict>>> type\.$",  # noqa: E501
    ):
        Rack.from_primitives(primitives={'server': {'machine_id': ''}})


@mark.unit_testing
def test_fallback_value_object_none_is_used_inside_nested_optional_model() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineId | None) -> None:
            self.machine_id = machine_id

    class Rack(BaseModel):
        def __init__(self, server: Server | None) -> None:
            self.server = server

    rack = Rack.from_primitives(primitives={'server': {'machine_id': ''}})

    assert type(rack.server) is Server
    assert rack.server.machine_id is None


@mark.unit_testing
def test_fallback_value_object_hook_is_not_called_for_missing_optional_model_field() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineIdWithDefault | None) -> None:
            self.machine_id = machine_id

    assert Server.from_primitives(primitives={'machine_id': None}).machine_id is None


@mark.unit_testing
def test_fallback_value_object_none_is_rejected_by_typed_list() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'^MachineId fallback <<<None>>> must be of type <<<MachineId>>> type\. Got <<<NoneType>>> type\.$',
    ):
        ListValueObject[MachineId](value=['machine-1', ''])


@mark.unit_testing
def test_fallback_value_object_none_is_used_by_optional_list_item() -> None:
    machine_ids = ListValueObject[MachineId | None](value=['machine-1', ''])

    assert machine_ids.value == [MachineId(value='machine-1'), None]


@mark.unit_testing
def test_fallback_value_object_union_prefers_candidate_that_accepts_the_value() -> None:
    assert UnionValueObject[MachineIdWithDefault | str](value='').value == ''
    assert UnionValueObject[MachineId | str](value='').value == ''


@mark.unit_testing
def test_fallback_value_object_union_uses_default_instance_when_no_candidate_matches() -> None:
    value: Any = ''
    machine_id = UnionValueObject[MachineIdWithDefault | int](value=value).value

    assert machine_id == MachineIdWithDefault(value='unknown')


@mark.unit_testing
def test_fallback_value_object_union_uses_none_when_no_candidate_matches() -> None:
    value: Any = ''

    assert UnionValueObject[MachineId | None](value=value).value is None


@mark.unit_testing
def test_fallback_value_object_union_raises_when_fallback_is_not_a_candidate() -> None:
    value: Any = ''

    with assert_raises(
        expected_exception=TypeError,
        match=r'^UnionValueObject\[MachineId \| int\] value <<<>>> must be of type <<<MachineId \| int>>> type\. Got <<<str>>> type\.$',  # noqa: E501
    ):
        UnionValueObject[MachineId | int](value=value)


@mark.unit_testing
def test_fallback_value_object_model_raises_when_fallback_is_not_a_candidate() -> None:
    class Server(BaseModel):
        def __init__(self, machine_id: MachineId | int) -> None:
            self.machine_id = machine_id

    with assert_raises(
        expected_exception=TypeError,
        match=r'^Server parameter <<<machine_id>>> value <<<>>> must be of type <<<MachineId \| int>>> type\. Got <<<str>>> type\.$',  # noqa: E501
    ):
        Server.from_primitives(primitives={'machine_id': ''})


@mark.unit_testing
def test_fallback_value_object_marker_does_not_change_wrapped_type() -> None:
    class Marked(FallbackValueObject[None], ValueObject[int]):
        pass

    assert Marked.type() is int
