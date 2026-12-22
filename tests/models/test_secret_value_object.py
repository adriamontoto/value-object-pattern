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

from value_object_pattern import BaseModel, SecretValueObject, ValueObject, process
from value_object_pattern.models.collections import DictValueObject, ListValueObject
from value_object_pattern.models.primitive_conversion import to_primitive
from value_object_pattern.usables import BooleanValueObject, IntegerValueObject, StringValueObject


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
        match=r'SecretStringBefore value <<<1>>> must be a string\. Got <<<int>>> type\.',
    ):
        SecretStringBefore(value=cast(Any, 1))


@mark.unit_testing
def test_secret_value_object_preserves_validation_when_secret_is_after() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'SecretStringAfter value <<<1>>> must be a string\. Got <<<int>>> type\.',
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
