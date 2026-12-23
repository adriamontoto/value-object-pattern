from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, cast

from object_mother_pattern import BooleanMother, IntegerMother, StringMother
from object_mother_pattern.models import DictMother, ListMother
from pytest import mark, raises as assert_raises

from value_object_pattern import (
    BaseModel,
    FallbackValueObject,
    SecretValueObject,
    UnionValueObject,
    ValueObject,
    process,
    validation,
)
from value_object_pattern.models.collections import (
    DictValueObject,
    FrozenSetValueObject,
    ListValueObject,
    MappingValueObject,
    SequenceValueObject,
    SetValueObject,
    TupleValueObject,
)
from value_object_pattern.models.primitive_conversion import to_primitive
from value_object_pattern.usables import (
    BooleanValueObject,
    IntegerValueObject,
    StringValueObject,
    TrimmedStringValueObject,
)


class SecretStringBefore(SecretValueObject, StringValueObject):
    pass


class SecretStringAfter(StringValueObject, SecretValueObject):
    pass


class SecretIntegerBefore(SecretValueObject, IntegerValueObject):
    pass


class SecretIntegerAfter(IntegerValueObject, SecretValueObject):
    pass


class SecretBooleanBefore(SecretValueObject, BooleanValueObject):
    pass


class SecretBooleanAfter(BooleanValueObject, SecretValueObject):
    pass


class SecretListBefore(SecretValueObject, ListValueObject[str]):
    pass


class SecretListAfter(ListValueObject[str], SecretValueObject):
    pass


class SecretDictBefore(SecretValueObject, DictValueObject[str, str]):
    pass


class SecretDictAfter(DictValueObject[str, str], SecretValueObject):
    pass


class AnyListValueObject(ListValueObject[Any]):
    pass


class SecretHolder(BaseModel):
    def __init__(self, *, secret: ValueObject[Any]) -> None:
        self.secret = secret


class ProcessedStringValueObject(StringValueObject):
    @process(order=0)
    def _uppercase(self, value: str) -> str:
        return value.upper()


class SecretProcessedStringBefore(SecretValueObject, ProcessedStringValueObject):
    pass


class SecretProcessedStringAfter(ProcessedStringValueObject, SecretValueObject):
    pass


class CustomDisplayStringValueObject(StringValueObject):
    @override
    def _value_for_display(self) -> str:
        return 'custom-display'


class SecretCustomDisplayString(CustomDisplayStringValueObject, SecretValueObject):
    pass


class CustomMaskSecretString(SecretValueObject, StringValueObject):
    _MASK = '[REDACTED]'


@mark.unit_testing
def test_secret_value_object_redacts_string_before() -> None:
    secret = SecretStringBefore(value=StringMother.create())

    assert str(secret) == '********'
    assert repr(secret) == "SecretStringBefore(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_string_after() -> None:
    secret = SecretStringAfter(value=StringMother.create())

    assert str(secret) == '********'
    assert repr(secret) == "SecretStringAfter(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_integer_before() -> None:
    secret = SecretIntegerBefore(value=IntegerMother.create())

    assert str(secret) == '********'
    assert repr(secret) == "SecretIntegerBefore(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_integer_after() -> None:
    secret = SecretIntegerAfter(value=IntegerMother.create())

    assert str(secret) == '********'
    assert repr(secret) == "SecretIntegerAfter(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_boolean_before() -> None:
    secret = SecretBooleanBefore(value=BooleanMother.create())

    assert str(secret) == '********'
    assert repr(secret) == "SecretBooleanBefore(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_boolean_after() -> None:
    secret = SecretBooleanAfter(value=BooleanMother.create())

    assert str(secret) == '********'
    assert repr(secret) == "SecretBooleanAfter(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_list_before() -> None:
    secret = SecretListBefore(value=ListMother.of_length(length=3, item_mother=StringMother.create))

    assert str(secret) == '********'
    assert repr(secret) == "SecretListBefore(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_list_after() -> None:
    secret = SecretListAfter(value=ListMother.of_length(length=3, item_mother=StringMother.create))

    assert str(secret) == '********'
    assert repr(secret) == "SecretListAfter(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_dict_before() -> None:
    secret = SecretDictBefore(
        value=DictMother.of_length(length=3, key_mother=StringMother.create, value_mother=StringMother.create)
    )

    assert str(secret) == '********'
    assert repr(secret) == "SecretDictBefore(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_redacts_dict_after() -> None:
    secret = SecretDictAfter(
        value=DictMother.of_length(length=3, key_mother=StringMother.create, value_mother=StringMother.create)
    )

    assert str(secret) == '********'
    assert repr(secret) == "SecretDictAfter(value='********')"
    assert to_primitive(value=secret) == secret.value


@mark.unit_testing
def test_secret_value_object_preserves_wrapped_value_types() -> None:
    string_before: str = SecretStringBefore(value=StringMother.create()).value
    string_after: str = SecretStringAfter(value=StringMother.create()).value
    integer_before: int = SecretIntegerBefore(value=IntegerMother.create()).value
    integer_after: int = SecretIntegerAfter(value=IntegerMother.create()).value
    boolean_before: bool = SecretBooleanBefore(value=BooleanMother.create()).value
    boolean_after: bool = SecretBooleanAfter(value=BooleanMother.create()).value
    list_before: list[str] = SecretListBefore(value=ListMother.create(item_mother=StringMother.create)).value
    list_after: list[str] = SecretListAfter(value=ListMother.create(item_mother=StringMother.create)).value
    dict_before: dict[str, str] = SecretDictBefore(
        value=DictMother.create(key_mother=StringMother.create, value_mother=StringMother.create)
    ).value
    dict_after: dict[str, str] = SecretDictAfter(
        value=DictMother.create(key_mother=StringMother.create, value_mother=StringMother.create)
    ).value

    assert type(string_before) is type(string_after) is str
    assert type(integer_before) is type(integer_after) is int
    assert type(boolean_before) is type(boolean_after) is bool
    assert type(list_before) is type(list_after) is list
    assert type(dict_before) is type(dict_after) is dict


@mark.unit_testing
def test_secret_value_object_preserves_validation_when_secret_is_before() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SecretStringBefore value <<<\*{8}>>> must be a string\. Got <<<int>>> type\.',
    ):
        SecretStringBefore(value=cast(Any, 1))


@mark.unit_testing
def test_secret_value_object_preserves_validation_when_secret_is_after() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SecretStringAfter value <<<\*{8}>>> must be a string\. Got <<<int>>> type\.',
    ):
        SecretStringAfter(value=cast(Any, 1))


@mark.unit_testing
def test_secret_value_object_preserves_processing_when_secret_is_before() -> None:
    secret = SecretProcessedStringBefore(value=StringMother.create(value='hidden-value'))

    assert secret.value == 'HIDDEN-VALUE'
    assert str(secret) == '********'


@mark.unit_testing
def test_secret_value_object_preserves_processing_when_secret_is_after() -> None:
    secret = SecretProcessedStringAfter(value=StringMother.create(value='hidden-value'))

    assert secret.value == 'HIDDEN-VALUE'
    assert str(secret) == '********'


@mark.unit_testing
def test_secret_value_object_redaction_precedes_custom_display_hooks() -> None:
    raw_value = StringMother.create()
    secret = SecretCustomDisplayString(value=raw_value)

    assert secret.value == raw_value
    assert str(secret) == '********'
    assert repr(secret) == "SecretCustomDisplayString(value='********')"


@mark.unit_testing
def test_secret_value_object_supports_custom_masks() -> None:
    raw_value = StringMother.create()
    secret = CustomMaskSecretString(value=raw_value)

    assert secret.value == raw_value
    assert str(secret) == '[REDACTED]'
    assert repr(secret) == "CustomMaskSecretString(value='[REDACTED]')"


@mark.unit_testing
def test_secret_value_object_redacts_nested_model_display_paths() -> None:
    raw_value = StringMother.create(value='hidden-value')
    holder = SecretHolder(secret=SecretStringAfter(value=raw_value))

    assert holder.to_primitives() == {'secret': raw_value}
    assert str(holder) == 'SecretHolder(secret=********)'
    assert repr(holder) == "SecretHolder(secret=SecretStringAfter(value='********'))"


@mark.unit_testing
def test_secret_value_object_redacts_nested_collection_display_paths() -> None:
    raw_value = StringMother.create(value='hidden-value')
    sequence = AnyListValueObject(value=['first', SecretStringAfter(value=raw_value), 'last'])

    assert sequence.to_primitives() == ['first', raw_value, 'last']
    assert raw_value not in str(sequence)
    assert '********' in str(sequence)
    assert raw_value not in repr(sequence)
    assert '********' in repr(sequence)


RAW_VALUE: Any = ' my-password '


class Token(TrimmedStringValueObject, SecretValueObject):
    pass


class Credentials(BaseModel):
    def __init__(self, token: Token, parent: Credentials | None = None) -> None:
        self.token = token
        self.parent = parent


@mark.unit_testing
def test_secret_error_masks_value_and_keeps_reason() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        Token(value=RAW_VALUE)


@mark.unit_testing
def test_secret_error_keeps_title_parameter_and_type_names() -> None:
    value: Any = 12345

    with assert_raises(
        expected_exception=TypeError,
        match=r'^Login token <<<\*\*\*\*\*\*\*\*>>> must be a string\. Got <<<int>>> type\.$',
    ):
        Token(value=value, title='Login', parameter='token')


@mark.unit_testing
def test_secret_error_is_replaced_when_processing_error_contains_value() -> None:
    class Pin(ValueObject[Any], SecretValueObject):
        @process(order=0)
        def _convert(self, value: Any) -> int:
            return int(value)

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Pin value is not valid\.$',
    ):
        Pin(value=RAW_VALUE)


@mark.unit_testing
def test_secret_error_masks_sections_derived_from_value() -> None:
    class Key(ValueObject[str], SecretValueObject):
        @validation(order=0)
        def _reject(self, value: str) -> None:
            raise ValueError(f'Key value starts with <<<{value[:4]}>>> characters.')

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Key value starts with <<<\*\*\*\*\*\*\*\*>>> characters\.$',
    ):
        Key(value='abcdefgh')


@mark.unit_testing
def test_secret_error_masks_values_inside_mappings() -> None:
    class Settings(ValueObject[dict[str, str]], SecretValueObject):
        @validation(order=0)
        def _reject(self, value: dict[str, str]) -> None:
            raise ValueError(f'Settings value contains {value["token"]} text.')

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Settings value is not valid\.$',
    ):
        Settings(value={'token': RAW_VALUE})


@mark.unit_testing
def test_secret_error_masks_non_string_error_arguments() -> None:
    class Key(ValueObject[str], SecretValueObject):
        @validation(order=0)
        def _reject(self, value: str) -> None:
            raise ValueError('Key value is rejected.')

        @process(order=0)
        def _process_key(self, value: str) -> str:
            raise ValueError('Key failed.', [value], 7)

        @override
        def _validate(self, value: str) -> None:
            return None

    with assert_raises(
        expected_exception=ValueError, match=r"^\('Key failed\.', 'Key value is not valid\.', 7\)$"
    ) as error:
        Key(value=RAW_VALUE)

    assert error.value.args == ('Key failed.', 'Key value is not valid.', 7)


@mark.unit_testing
def test_secret_error_keeps_related_error_without_value() -> None:
    class Key(ValueObject[str], SecretValueObject):
        @validation(order=0)
        def _reject(self, value: str) -> None:
            raise ValueError('Key value is rejected.') from RuntimeError('Service <<<vault>>> is offline.')

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Key value is rejected\.$',
    ) as error:
        Key(value=RAW_VALUE)

    assert str(error.value.__cause__) == 'Service <<<vault>>> is offline.'


@mark.unit_testing
def test_secret_error_is_masked_in_secret_list() -> None:
    class Tokens(ListValueObject[TrimmedStringValueObject], SecretValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^TrimmedStringValueObject value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        Tokens(value=[RAW_VALUE])


@mark.unit_testing
def test_secret_error_is_masked_in_list_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        ListValueObject[Token](value=[RAW_VALUE])


@mark.unit_testing
def test_secret_error_keeps_type_name_of_collection_item() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> must be a string\. Got <<<int>>> type\.$',
    ):
        ListValueObject[Token](value=[12345])


@mark.unit_testing
def test_secret_error_is_masked_when_list_of_secrets_has_wrong_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'^ListValueObject\[Token\] value <<<\*\*\*\*\*\*\*\*>>> must be a list\. Got <<<str>>> type\.$',
    ):
        ListValueObject[Token](value=RAW_VALUE)


@mark.unit_testing
def test_secret_error_is_masked_in_dict_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        DictValueObject[str, Token](value={'key': RAW_VALUE})


@mark.unit_testing
def test_secret_error_is_masked_in_mapping_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        MappingValueObject[str, Token](value={'key': RAW_VALUE})


@mark.unit_testing
def test_secret_error_is_masked_in_sequence_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        SequenceValueObject[Token](value=[RAW_VALUE])


@mark.unit_testing
def test_secret_error_is_masked_in_tuple_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        TupleValueObject[Token](value=(RAW_VALUE,))


@mark.unit_testing
def test_secret_error_is_masked_in_set_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        SetValueObject[Token](value={RAW_VALUE})


@mark.unit_testing
def test_secret_error_is_masked_in_frozen_set_of_secrets() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Token value <<<\*\*\*\*\*\*\*\*>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        FrozenSetValueObject[Token](value=frozenset({RAW_VALUE}))


@mark.unit_testing
def test_secret_error_is_masked_in_union_with_secret() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'^UnionValueObject\[Token \| int\] value <<<\*\*\*\*\*\*\*\*>>> must be of type <<<Token \| int>>> type\. Got <<<str>>> type\.$',  # noqa: E501
    ) as error:
        UnionValueObject[Token | int](value=RAW_VALUE)

    assert str(error.value.__cause__) == (
        'UnionValueObject value <<<********>>> must be of type <<<int>>> type. Got <<<str>>> type.'
    )


@mark.unit_testing
def test_secret_error_is_masked_in_optional_model_field() -> None:
    class Login(BaseModel):
        def __init__(self, token: Token | None) -> None:
            self.token = token

    with assert_raises(
        expected_exception=TypeError,
        match=r'^Login parameter <<<token>>> value <<<\*\*\*\*\*\*\*\*>>> must be of type <<<Token \| NoneType>>> type\. Got <<<str>>> type\.$',  # noqa: E501
    ):
        Login.from_primitives(primitives={'token': RAW_VALUE})


@mark.unit_testing
def test_secret_error_is_masked_in_optional_model_with_secret_field() -> None:
    class Login(BaseModel):
        def __init__(self, credentials: Credentials | None) -> None:
            self.credentials = credentials

    with assert_raises(
        expected_exception=TypeError,
        match=r'^Login parameter <<<credentials>>> value <<<\*\*\*\*\*\*\*\*>>> must be of type <<<Credentials \| NoneType>>> type\. Got <<<dict>>> type\.$',  # noqa: E501
    ):
        Login.from_primitives(primitives={'credentials': {'token': RAW_VALUE}})


@mark.unit_testing
def test_secret_error_given_to_fallback_hook_is_masked() -> None:
    class SafeToken(TrimmedStringValueObject, SecretValueObject, FallbackValueObject[str]):
        @override
        @classmethod
        def _on_invalid_value(cls, *, value: Any, error: Exception) -> str:
            return str(error)

    assert SafeToken(value=RAW_VALUE) == (
        'SafeToken value <<<********>>> contains leading or trailing whitespaces. Only trimmed values are allowed.'
    )


@mark.unit_testing
def test_secret_fallback_of_another_type_is_masked() -> None:
    class RawToken(TrimmedStringValueObject, SecretValueObject, FallbackValueObject[str]):
        @override
        @classmethod
        def _on_invalid_value(cls, *, value: Any, error: Exception) -> str:
            return str(value)

    with assert_raises(
        expected_exception=TypeError,
        match=r'^RawToken fallback <<<\*\*\*\*\*\*\*\*>>> must be of type <<<RawToken>>> type\. Got <<<str>>> type\.$',
    ):
        ListValueObject[RawToken](value=[RAW_VALUE])


@mark.unit_testing
def test_error_without_secret_keeps_raw_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^TrimmedStringValueObject value <<< my-password >>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        TrimmedStringValueObject(value=RAW_VALUE)
