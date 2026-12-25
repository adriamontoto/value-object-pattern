from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from copy import copy, deepcopy
from multiprocessing import Pipe
from typing import Any, ClassVar, cast

from object_mother_pattern import (
    BooleanMother,
    BytesMother,
    DateMother,
    DatetimeMother,
    FloatMother,
    IntegerMother,
    StringDateMother,
    StringDatetimeMother,
    StringMother,
)
from object_mother_pattern.mothers.identifiers import StringUuidMother, UuidMother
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
    ListValueObject as TypedListValueObject,
    MappingValueObject,
    SequenceValueObject,
    SetValueObject,
    TupleValueObject,
)
from value_object_pattern.usables import (
    BooleanValueObject,
    BytesValueObject,
    FloatValueObject,
    IntegerValueObject,
    NotEmptyStringValueObject,
    StringValueObject,
    TrimmedStringValueObject,
)
from value_object_pattern.usables.dates import (
    DateValueObject,
    DatetimeValueObject,
    StringDateValueObject,
    StringDatetimeValueObject,
)
from value_object_pattern.usables.identifiers import StringUuidValueObject, UuidValueObject


class ListValueObject(ValueObject[list[int]]):
    pass


class UntypedValueObject(ValueObject[Any]):
    pass


class ValueObjectA(ValueObject[str]):
    @process(order=0)
    def _concat_one(self, value: str) -> str:
        return value + 'A1'

    @process(order=1)
    def _concat_two(self, value: str) -> str:
        return value + 'A2'

    @process(order=2)
    def _aconcat_three(self, value: str) -> str:
        return value + 'A3'

    @process()
    def _aconcat_four(self, value: str) -> str:
        return value + 'A4'

    @process()
    def _concat_five(self, value: str) -> str:
        return value + 'A5'


class ValueObjectB(ValueObject[str]):
    @process(order=0)
    def _concat_one(self, value: str) -> str:
        return value + 'B1'

    @process(order=1)
    def _concat_two(self, value: str) -> str:
        return value + 'B2'

    @process(order=2)
    def _aconcat_three(self, value: str) -> str:
        return value + 'B3'

    @process()
    def _concat_four(self, value: str) -> str:
        return value + 'B4'

    @process()
    def _aconcat_five(self, value: str) -> str:
        return value + 'B5'


class ValueObjectC(ValueObjectA, ValueObjectB):
    @override
    @process(order=0)
    def _concat_one(self, value: str) -> str:
        return value + 'C1'

    @override
    @process(order=1)
    def _concat_two(self, value: str) -> str:
        return value + 'C2'

    @override
    @process(order=2)
    def _aconcat_three(self, value: str) -> str:
        return value + 'C3'

    @override
    @process()
    def _aconcat_four(self, value: str) -> str:
        return value + 'C4'

    @override
    @process()
    def _concat_five(self, value: str) -> str:
        return value + 'C5'


class ValueObjectD(ValueObjectB, ValueObjectA):
    @override
    @process(order=0)
    def _concat_one(self, value: str) -> str:
        return value + 'D1'

    @override
    @process(order=1)
    def _concat_two(self, value: str) -> str:
        return value + 'D2'

    @override
    @process(order=2)
    def _aconcat_three(self, value: str) -> str:
        return value + 'D3'

    @override
    @process()
    def _aconcat_four(self, value: str) -> str:
        return value + 'D4'

    @override
    @process()
    def _concat_five(self, value: str) -> str:
        return value + 'D5'


class MultiDigitProcessOrderValueObject(ValueObject[str]):
    @process(order=10)
    def _concat_ten(self, value: str) -> str:
        return value + '10'

    @process(order=2)
    def _concat_two(self, value: str) -> str:
        return value + '2'

    @process()
    def _concat_unordered(self, value: str) -> str:
        return value + 'N'


class MultiDigitValidationOrderValueObject(ValueObject[str]):
    _validation_calls: ClassVar[list[str]] = []

    @validation(order=10)
    def _record_ten(self, value: str) -> None:
        self._validation_calls.append('10')

    @validation(order=2)
    def _record_two(self, value: str) -> None:
        self._validation_calls.append('2')

    @validation()
    def _record_unordered(self, value: str) -> None:
        self._validation_calls.append('N')


@mark.unit_testing
def test_value_object_reuses_cached_decorated_methods() -> None:
    class CachedHooksValueObject(ValueObject[str]):
        @validation(order=0)
        def _ensure_value_is_string(self, value: str) -> None:
            if type(value) is not str:
                raise TypeError

        @process(order=0)
        def _append_marker(self, value: str) -> str:
            return value + '-processed'

    assert '_cached_validation_methods' not in CachedHooksValueObject.__dict__
    assert '_cached_process_methods' not in CachedHooksValueObject.__dict__

    first = CachedHooksValueObject(value='first')
    cached_validation_methods = CachedHooksValueObject.__dict__['_cached_validation_methods']
    cached_process_methods = CachedHooksValueObject.__dict__['_cached_process_methods']
    second = CachedHooksValueObject(value='second')

    assert first.value == 'first-processed'
    assert second.value == 'second-processed'
    assert isinstance(cached_validation_methods, tuple)
    assert isinstance(cached_process_methods, tuple)
    assert CachedHooksValueObject.__dict__['_cached_validation_methods'] is cached_validation_methods
    assert CachedHooksValueObject.__dict__['_cached_process_methods'] is cached_process_methods


@mark.unit_testing
def test_value_object_can_disable_decorated_method_cache() -> None:
    class DynamicHooksValueObject(ValueObject[str]):
        _cache_decorated_methods = False

        @validation(order=0)
        def _ensure_value_is_string(self, value: str) -> None:
            if type(value) is not str:
                raise TypeError

        @process(order=0)
        def _append_static_marker(self, value: str) -> str:
            return value + '-static'

    first = DynamicHooksValueObject(value='first')

    @process(order=1)
    def _append_dynamic_marker(self: DynamicHooksValueObject, value: str) -> str:
        return value + '-dynamic'

    cast(Any, DynamicHooksValueObject)._append_dynamic_marker = _append_dynamic_marker
    second = DynamicHooksValueObject(value='second')

    assert first.value == 'first-static'
    assert second.value == 'second-static-dynamic'
    assert '_cached_validation_methods' not in DynamicHooksValueObject.__dict__
    assert '_cached_process_methods' not in DynamicHooksValueObject.__dict__


@mark.unit_testing
def test_value_object_subclass_has_independent_decorated_method_cache() -> None:
    class CachedParentValueObject(ValueObject[str]):
        @process(order=0)
        def _append_parent_marker(self, value: str) -> str:
            return value + '-parent'

    CachedParentValueObject(value='value')
    parent_process_methods = CachedParentValueObject.__dict__['_cached_process_methods']

    class CachedChildValueObject(CachedParentValueObject):
        @process(order=1)
        def _append_child_marker(self, value: str) -> str:
            return value + '-child'

    assert '_cached_process_methods' not in CachedChildValueObject.__dict__

    child = CachedChildValueObject(value='value')
    child_process_methods = CachedChildValueObject.__dict__['_cached_process_methods']

    assert child.value == 'value-parent-child'
    assert child_process_methods is not parent_process_methods
    assert len(child_process_methods) == 2


@mark.unit_testing
def test_value_object_cached_early_process_runs_once_per_instance() -> None:
    class EarlyProcessValueObject(ValueObject[str]):
        calls: ClassVar[list[str]] = []

        @validation(order=0, early_process=True)
        def _ensure_processed_value(self, value: str, processed_value: str) -> None:
            _ = value
            self.calls.append('validation')
            assert processed_value == processed_value.strip()

        @process(order=0)
        def _trim_value(self, value: str) -> str:
            self.calls.append('process')
            return value.strip()

    first = EarlyProcessValueObject(value=' first ')
    second = EarlyProcessValueObject(value=' second ')

    assert first.value == 'first'
    assert second.value == 'second'
    assert EarlyProcessValueObject.calls == ['process', 'validation', 'process', 'validation']


@mark.unit_testing
def test_value_object_string_equal_method() -> None:
    string_value = StringMother.create()

    assert StringValueObject(value=string_value) == StringValueObject(value=string_value)


@mark.unit_testing
def test_value_object_string_equal_method_with_different_values() -> None:
    string_value_a = StringMother.create()
    string_value_b = StringMother.create()

    assert StringValueObject(value=string_value_a) != StringValueObject(value=string_value_b)


@mark.unit_testing
def test_value_object_string_equal_method_different_types() -> None:
    string_value = StringMother.create()

    assert StringValueObject(value=string_value) != string_value


@mark.unit_testing
def test_value_object_bytes_equal_method() -> None:
    bytes_value = BytesMother.create()

    assert BytesValueObject(value=bytes_value) == BytesValueObject(value=bytes_value)


@mark.unit_testing
def test_value_object_bytes_equal_method_with_different_values() -> None:
    bytes_value_a = BytesMother.create()
    bytes_value_b = BytesMother.create()

    assert BytesValueObject(value=bytes_value_a) != BytesValueObject(value=bytes_value_b)


@mark.unit_testing
def test_value_object_bytes_equal_method_different_types() -> None:
    bytes_value = BytesMother.create()

    assert BytesValueObject(value=bytes_value) != bytes_value


@mark.unit_testing
def test_value_object_bool_equal_method() -> None:
    bool_value = BooleanMother.create()

    assert BooleanValueObject(value=bool_value) == BooleanValueObject(value=bool_value)


@mark.unit_testing
def test_value_object_bool_equal_method_with_different_values() -> None:
    assert BooleanValueObject(value=True) != BooleanValueObject(value=False)


@mark.unit_testing
def test_value_object_bool_equal_method_different_types() -> None:
    bool_value = BooleanMother.create()

    assert BooleanValueObject(value=bool_value) != bool_value


@mark.unit_testing
def test_value_object_integer_equal_method() -> None:
    integer_value = IntegerMother.create()

    assert IntegerValueObject(value=integer_value) == IntegerValueObject(value=integer_value)


@mark.unit_testing
def test_value_object_integer_equal_method_with_different_values() -> None:
    integer_value_a = IntegerMother.create(min=0, max=16)
    integer_value_b = IntegerMother.create(min=17, max=32)

    assert IntegerValueObject(value=integer_value_a) != IntegerValueObject(value=integer_value_b)


@mark.unit_testing
def test_value_object_integer_equal_method_different_types() -> None:
    integer_value = IntegerMother.create()

    assert IntegerValueObject(value=integer_value) != integer_value


@mark.unit_testing
def test_value_object_float_equal_method() -> None:
    float_value = FloatMother.create()

    assert FloatValueObject(value=float_value) == FloatValueObject(value=float_value)


@mark.unit_testing
def test_value_object_float_equal_method_with_different_values() -> None:
    float_value_a = FloatMother.create(min=-100, max=100)
    float_value_b = FloatMother.create(min=-100, max=100)

    assert FloatValueObject(value=float_value_a) != FloatValueObject(value=float_value_b)


@mark.unit_testing
def test_value_object_float_equal_method_different_types() -> None:
    float_value = FloatMother.create()

    assert FloatValueObject(value=float_value) != float_value


@mark.unit_testing
def test_value_object_date_equal_method() -> None:
    date_value = DateMother.create()

    assert DateValueObject(value=date_value) == DateValueObject(value=date_value)


@mark.unit_testing
def test_value_object_date_equal_method_with_different_values() -> None:
    date_value_a = DateMother.create()
    date_value_b = DateMother.create()

    assert DateValueObject(value=date_value_a) != DateValueObject(value=date_value_b)


@mark.unit_testing
def test_value_object_date_equal_method_different_types() -> None:
    date_value = DateMother.create()

    assert DateValueObject(value=date_value) != date_value


@mark.unit_testing
def test_value_object_string_date_equal_method() -> None:
    string_date_value = StringDateMother.create()

    assert StringDateValueObject(value=string_date_value) == StringDateValueObject(value=string_date_value)


@mark.unit_testing
def test_value_object_string_date_equal_method_with_different_values() -> None:
    string_date_value_a = StringDateMother.create()
    string_date_value_b = StringDateMother.create()

    assert StringDateValueObject(value=string_date_value_a) != StringDateValueObject(value=string_date_value_b)


@mark.unit_testing
def test_value_object_string_date_equal_method_different_types() -> None:
    string_date_value = StringDateMother.create()

    assert StringDateValueObject(value=string_date_value) != string_date_value


@mark.unit_testing
def test_value_object_datetime_equal_method() -> None:
    datetime_value = DatetimeMother.create()

    assert DatetimeValueObject(value=datetime_value) == DatetimeValueObject(value=datetime_value)


@mark.unit_testing
def test_value_object_datetime_equal_method_with_different_values() -> None:
    datetime_value_a = DatetimeMother.create()
    datetime_value_b = DatetimeMother.create()

    assert DatetimeValueObject(value=datetime_value_a) != DatetimeValueObject(value=datetime_value_b)


@mark.unit_testing
def test_value_object_datetime_equal_method_different_types() -> None:
    datetime_value = DatetimeMother.create()

    assert DatetimeValueObject(value=datetime_value) != datetime_value


@mark.unit_testing
def test_value_object_string_datetime_equal_method() -> None:
    string_datetime_value = StringDatetimeMother.create()

    assert StringDatetimeValueObject(
        value=string_datetime_value,
    ) == StringDatetimeValueObject(
        value=string_datetime_value,
    )


@mark.unit_testing
def test_value_object_string_datetime_equal_method_with_different_values() -> None:
    string_datetime_value_a = StringDatetimeMother.create()
    string_datetime_value_b = StringDatetimeMother.create()

    assert StringDatetimeValueObject(
        value=string_datetime_value_a,
    ) != StringDatetimeValueObject(
        value=string_datetime_value_b,
    )


@mark.unit_testing
def test_value_object_string_datetime_equal_method_different_types() -> None:
    string_datetime_value = StringDatetimeMother.create()

    assert StringDatetimeValueObject(value=string_datetime_value) != string_datetime_value


@mark.unit_testing
def test_value_object_uuid_equal_method() -> None:
    uuid_value = UuidMother.create()

    assert UuidValueObject(value=uuid_value) == UuidValueObject(value=uuid_value)


@mark.unit_testing
def test_value_object_uuid_equal_method_with_different_values() -> None:
    uuid_value_a = UuidMother.create()
    uuid_value_b = UuidMother.create()

    assert UuidValueObject(value=uuid_value_a) != UuidValueObject(value=uuid_value_b)


@mark.unit_testing
def test_value_object_uuid_equal_method_different_types() -> None:
    uuid_value = UuidMother.create()

    assert UuidValueObject(value=uuid_value) != uuid_value


@mark.unit_testing
def test_value_object_string_uuid_equal_method() -> None:
    string_uuid_value = StringUuidMother.create()

    assert StringUuidValueObject(value=string_uuid_value) == StringUuidValueObject(value=string_uuid_value)


@mark.unit_testing
def test_value_object_string_uuid_equal_method_with_different_values() -> None:
    string_uuid_value_a = StringUuidMother.create()
    string_uuid_value_b = StringUuidMother.create()

    assert StringUuidValueObject(value=string_uuid_value_a) != StringUuidValueObject(value=string_uuid_value_b)


@mark.unit_testing
def test_value_object_string_uuid_equal_method_different_types() -> None:
    string_uuid_value = StringUuidMother.create()

    assert StringUuidValueObject(value=string_uuid_value) != string_uuid_value


@mark.unit_testing
def test_value_object_get_attribute() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    value_object.value  # noqa: B018


@mark.unit_testing
def test_value_object_get_title_attribute() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    value_object.title  # noqa: B018


@mark.unit_testing
def test_value_object_get_protected_attribute() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    value_object._value  # noqa: B018


@mark.unit_testing
def test_value_object_cannot_get_unexistent_attribute() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    with assert_raises(
        expected_exception=AttributeError,
        match=f"'{value_object.__class__.__name__}' object has no attribute 'not_existent_attribute'",
    ):
        value_object.not_existent_attribute  # type: ignore[ty:missing-attribute]  # noqa: B018


@mark.unit_testing
def test_value_object_string_hash_method() -> None:
    string_value = StringMother.create()
    string = StringValueObject(value=string_value)

    assert hash(string) == hash(string_value)


@mark.unit_testing
def test_value_object_bytes_hash_method() -> None:
    bytes_value = BytesMother.create()
    bytes_ = BytesValueObject(value=bytes_value)

    assert hash(bytes_) == hash(bytes_value)


@mark.unit_testing
def test_value_object_bool_hash_method() -> None:
    boolean_value = BooleanMother.create()
    boolean = BooleanValueObject(value=boolean_value)

    assert hash(boolean) == hash(boolean_value)


@mark.unit_testing
def test_value_object_integer_hash_method() -> None:
    integer_value = IntegerMother.create()
    integer = IntegerValueObject(value=integer_value)

    assert hash(integer) == hash(integer_value)


@mark.unit_testing
def test_value_object_float_hash_method() -> None:
    float_value = FloatMother.create()
    float_ = FloatValueObject(value=float_value)

    assert hash(float_) == hash(float_value)


@mark.unit_testing
def test_value_object_date_hash_method() -> None:
    date_value = DateMother.create()
    date = DateValueObject(value=date_value)

    assert hash(date) == hash(date_value)


@mark.unit_testing
def test_value_object_string_date_hash_method() -> None:
    string_date_value = StringDateMother.create()
    string_date = StringDateValueObject(value=string_date_value)

    assert hash(string_date) == hash(string_date_value)


@mark.unit_testing
def test_value_object_datetime_hash_method() -> None:
    datetime_value = DatetimeMother.create()
    datetime = DatetimeValueObject(value=datetime_value)

    assert hash(datetime) == hash(datetime_value)


@mark.unit_testing
def test_value_object_string_datetime_hash_method() -> None:
    string_datetime_value = StringDatetimeMother.create()
    string_datetime = StringDatetimeValueObject(value=string_datetime_value)

    assert hash(string_datetime) == hash(string_datetime_value)


@mark.unit_testing
def test_value_object_uuid_hash_method() -> None:
    uuid_value = UuidMother.create()
    uuid = UuidValueObject(value=uuid_value)

    assert hash(uuid) == hash(uuid_value)


@mark.unit_testing
def test_value_object_string_uuid_hash_method() -> None:
    string_uuid_value = StringUuidMother.create()
    string_uuid = StringUuidValueObject(value=string_uuid_value)

    assert hash(string_uuid) == hash(string_uuid_value)


@mark.unit_testing
def test_value_object_parameter_attribute_equals_default_value_object_name() -> None:
    value_object = TrimmedStringValueObject(value=StringMother.create())

    assert value_object.parameter == 'value'


@mark.unit_testing
def test_value_object_parameter_attribute_equals_custom_value_object_name() -> None:
    parameter = StringMother.create()
    value_object = TrimmedStringValueObject(value=StringMother.create(), parameter=parameter)

    assert value_object.parameter == parameter


@mark.unit_testing
def test_value_object_parameter_attribute_accepts_empty_string() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ValueObject parameter <<<.*>>> must not be an empty string.',
    ):
        TrimmedStringValueObject(value=StringMother.create(), parameter=StringMother.empty())


@mark.unit_testing
def test_value_object_parameter_attribute_raises_type_error_when_not_string() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ValueObject parameter <<<.*>>> must be a string. Got <<<.*>>> instead.',
    ):
        TrimmedStringValueObject(value=StringMother.create(), parameter=StringMother.invalid_type())


@mark.unit_testing
def test_value_object_parameter_attribute_can_not_contain_leading_or_trailing_whitespaces() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ValueObject parameter <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        TrimmedStringValueObject(value=StringMother.create(), parameter=StringMother.not_trimmed())


@mark.unit_testing
def test_value_object_process_method_order_happy_path() -> None:
    class UpperStringValueObject(ValueObject[str]):
        @process(order=IntegerMother.create(min=0))
        def ensure_value_is_upper(self, value: str) -> str:
            return value.upper()


@mark.unit_testing
def test_value_object_process_method_order_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'Process order <<<.*>>> must be an integer. Got <<<.*>>> type.',
    ):

        class UpperStringValueObject(ValueObject[str]):
            @process(order=IntegerMother.invalid_type())
            def ensure_value_is_upper(self, value: str) -> str:
                return value.upper()


@mark.unit_testing
def test_value_object_process_method_order_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Process order <<<.*>>> must be equal or greater than 0.',
    ):

        class UpperStringValueObject(ValueObject[str]):
            @process(order=IntegerMother.negative())
            def ensure_value_is_upper(self, value: str) -> str:
                return value.upper()


@mark.unit_testing
def test_value_object_string_representation_method() -> None:
    string_value = StringMother.create()
    string = StringValueObject(value=string_value)

    assert repr(string) == f'StringValueObject(value={string_value!r})'


@mark.unit_testing
def test_value_object_bytes_representation_method() -> None:
    bytes_value = BytesMother.create()
    bytes_ = BytesValueObject(value=bytes_value)

    assert repr(bytes_) == f'BytesValueObject(value={bytes_value!r})'


@mark.unit_testing
def test_value_object_bool_representation_method() -> None:
    boolean_value = BooleanMother.create()
    boolean = BooleanValueObject(value=boolean_value)

    assert repr(boolean) == f'BooleanValueObject(value={boolean_value!r})'


@mark.unit_testing
def test_value_object_integer_representation_method() -> None:
    integer_value = IntegerMother.create()
    integer = IntegerValueObject(value=integer_value)

    assert repr(integer) == f'IntegerValueObject(value={integer_value!r})'


@mark.unit_testing
def test_value_object_float_representation_method() -> None:
    float_value = FloatMother.create()
    float_ = FloatValueObject(value=float_value)

    assert repr(float_) == f'FloatValueObject(value={float_value!r})'


@mark.unit_testing
def test_value_object_date_representation_method() -> None:
    date_value = DateMother.create()
    date = DateValueObject(value=date_value)

    assert repr(date) == f'DateValueObject(value={date_value!r})'


@mark.unit_testing
def test_value_object_string_date_representation_method() -> None:
    string_date_value = StringDateMother.create()
    string_date = StringDateValueObject(value=string_date_value)

    assert repr(string_date) == f'StringDateValueObject(value={string_date_value!r})'


@mark.unit_testing
def test_value_object_datetime_representation_method() -> None:
    datetime_value = DatetimeMother.create()
    datetime = DatetimeValueObject(value=datetime_value)

    assert repr(datetime) == f'DatetimeValueObject(value={datetime_value!r})'


@mark.unit_testing
def test_value_object_string_datetime_representation_method() -> None:
    string_datetime_value = StringDatetimeMother.create()
    string_datetime = StringDatetimeValueObject(value=string_datetime_value)

    assert repr(string_datetime) == f'StringDatetimeValueObject(value={string_datetime_value!r})'


@mark.unit_testing
def test_value_object_uuid_representation_method() -> None:
    uuid_value = UuidMother.create()
    uuid = UuidValueObject(value=uuid_value)

    assert repr(uuid) == f'UuidValueObject(value={uuid_value!r})'


@mark.unit_testing
def test_value_object_string_uuid_representation_method() -> None:
    string_uuid_value = StringUuidMother.create()
    string_uuid = StringUuidValueObject(value=string_uuid_value)

    assert repr(string_uuid) == f'StringUuidValueObject(value={string_uuid_value!r})'


@mark.unit_testing
def test_value_object_cannot_modify_value() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    with assert_raises(
        expected_exception=AttributeError,
        match='Cannot modify attribute "value" of immutable instance',
    ):
        value_object.value = IntegerMother.create()  # type: ignore[ty:invalid-assignment]


@mark.unit_testing
def test_value_object_cannot_modify_title() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    with assert_raises(
        expected_exception=AttributeError,
        match='Cannot modify attribute "title" of immutable instance',
    ):
        value_object.title = StringMother.create()  # type: ignore[ty:invalid-assignment]


@mark.unit_testing
def test_value_object_cannot_modify_protected_value() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    with assert_raises(
        expected_exception=AttributeError,
        match='Cannot modify attribute "_value" of immutable instance',
    ):
        value_object._value = IntegerMother.create()


@mark.unit_testing
def test_value_object_cannot_add_new_attribute() -> None:
    value_object = IntegerValueObject(value=IntegerMother.create())

    with assert_raises(
        expected_exception=AttributeError,
        match=f'{value_object.__class__.__name__} object has no attribute "new_attribute"',
    ):
        value_object.new_attribute = IntegerMother.create()


@mark.unit_testing
def test_value_object_string_string_method() -> None:
    string_value = StringMother.create()
    string = StringValueObject(value=string_value)

    assert str(string) == str(string_value)


@mark.unit_testing
def test_value_object_bytes_string_method() -> None:
    bytes_value = BytesMother.create()
    bytes_ = BytesValueObject(value=bytes_value)

    assert str(bytes_) == str(bytes_value)


@mark.unit_testing
def test_value_object_bool_string_method() -> None:
    boolean_value = BooleanMother.create()
    boolean = BooleanValueObject(value=boolean_value)

    assert str(boolean) == str(boolean_value)


@mark.unit_testing
def test_value_object_integer_string_method() -> None:
    integer_value = IntegerMother.create()
    integer = IntegerValueObject(value=integer_value)

    assert str(integer) == str(integer_value)


@mark.unit_testing
def test_value_object_float_string_method() -> None:
    float_value = FloatMother.create()
    float_ = FloatValueObject(value=float_value)

    assert str(float_) == str(float_value)


@mark.unit_testing
def test_value_object_date_string_method() -> None:
    date_value = DateMother.create()
    date = DateValueObject(value=date_value)

    assert str(date) == str(date_value)


@mark.unit_testing
def test_value_object_string_date_string_method() -> None:
    string_date_value = StringDateMother.create()
    string_date = StringDateValueObject(value=string_date_value)

    assert str(string_date) == str(string_date_value)


@mark.unit_testing
def test_value_object_datetime_string_method() -> None:
    datetime_value = DatetimeMother.create()
    datetime = DatetimeValueObject(value=datetime_value)

    assert str(datetime) == str(datetime_value)


@mark.unit_testing
def test_value_object_string_datetime_string_method() -> None:
    string_datetime_value = StringDatetimeMother.create()
    string_datetime = StringDatetimeValueObject(value=string_datetime_value)

    assert str(string_datetime) == str(string_datetime_value)


@mark.unit_testing
def test_value_object_uuid_string_method() -> None:
    uuid_value = UuidMother.create()
    uuid = UuidValueObject(value=uuid_value)

    assert str(uuid) == str(uuid_value)


@mark.unit_testing
def test_value_object_string_uuid_string_method() -> None:
    string_uuid_value = StringUuidMother.create()
    string_uuid = StringUuidValueObject(value=string_uuid_value)

    assert str(string_uuid) == str(string_uuid_value)


@mark.unit_testing
def test_value_object_title_attribute_equals_default_value_object_name() -> None:
    value_object = TrimmedStringValueObject(value=StringMother.create())

    assert value_object.title == 'TrimmedStringValueObject'


@mark.unit_testing
def test_value_object_title_attribute_equals_custom_value_object_name() -> None:
    title_name = StringMother.create()
    value_object = TrimmedStringValueObject(value=StringMother.create(), title=title_name)

    assert value_object.title == title_name


@mark.unit_testing
def test_value_object_title_attribute_raises_value_error_when_empty_string() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ValueObject title <<<.*>>> must not be an empty string.',
    ):
        TrimmedStringValueObject(value=StringMother.create(), title=StringMother.empty())


@mark.unit_testing
def test_value_object_title_attribute_raises_type_error_when_not_string() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'ValueObject title <<<.*>>> must be a string. Got <<<.*>>> instead.',
    ):
        TrimmedStringValueObject(value=StringMother.create(), title=StringMother.invalid_type())


@mark.unit_testing
def test_value_object_title_attribute_can_not_contain_leading_or_trailing_whitespaces() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'ValueObject title <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',
    ):
        TrimmedStringValueObject(value=StringMother.create(), title=StringMother.not_trimmed())


@mark.unit_testing
def test_value_object_validation_method_order_happy_path() -> None:
    class PositiveIntegerValueObject(ValueObject[int]):
        @validation()
        def ensure_value_is_integer(self, value: int) -> None:
            if type(value) is not int:
                raise TypeError(f'Value object must be an integer, not {type(value).__name__}.')


@mark.unit_testing
def test_value_object_validation_method_order_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'Validation order <<<.*>>> must be an integer. Got <<<.*>>> type.',
    ):

        class PositiveIntegerValueObject(ValueObject[int]):
            @validation(order=IntegerMother.invalid_type())
            def ensure_value_is_integer(self, value: int) -> None:
                if type(value) is not int:
                    raise TypeError(f'Value object must be an integer, not {type(value).__name__}.')


@mark.unit_testing
def test_value_object_validation_method_order_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Validation order <<<.*>>> must be equal or greater than 0.',
    ):

        class PositiveIntegerValueObject(ValueObject[int]):
            @validation(order=IntegerMother.negative())
            def ensure_value_is_integer(self, value: int) -> None:
                if type(value) is not int:
                    raise TypeError(f'Value object must be an integer, not {type(value).__name__}.')


@mark.unit_testing
def test_value_object_a_validation_order() -> None:
    value_object_a = ValueObjectA(value='')
    assert value_object_a.value == 'A1A2A3A4A5'


@mark.unit_testing
def test_value_object_b_validation_order() -> None:
    value_object_b = ValueObjectB(value='')
    assert value_object_b.value == 'B1B2B3B5B4'


@mark.unit_testing
def test_value_object_c_validation_order() -> None:
    value_object_c = ValueObjectC(value='')
    cached_value_object_c = ValueObjectC(value='')

    assert value_object_c.value == 'A1A2A3A4A5B1B2B3B5B4C1C2C3C4C5'
    assert cached_value_object_c.value == value_object_c.value


@mark.unit_testing
def test_value_object_d_validation_order() -> None:
    value_object_d = ValueObjectD(value='')

    assert value_object_d.value == 'B1B2B3B5B4A1A2A3A4A5D1D2D3D4D5'


@mark.unit_testing
def test_value_object_process_order_compares_multi_digit_orders_as_numbers() -> None:
    value_object = MultiDigitProcessOrderValueObject(value='')

    assert value_object.value == '210N'


@mark.unit_testing
def test_value_object_validation_order_compares_multi_digit_orders_as_numbers() -> None:
    MultiDigitValidationOrderValueObject._validation_calls.clear()

    MultiDigitValidationOrderValueObject(value='')

    assert MultiDigitValidationOrderValueObject._validation_calls == ['2', '10', 'N']


@mark.unit_testing
def test_value_object_copy_returns_new_instance_with_same_metadata() -> None:
    value_object = IntegerValueObject(value=7, title='NumberTitle', parameter='number')

    clone = copy(value_object)

    assert clone is not value_object
    assert clone.value == 7
    assert clone.title == 'NumberTitle'
    assert clone.parameter == 'number'


@mark.unit_testing
def test_value_object_deepcopy_creates_independent_value_and_respects_memo() -> None:
    value_object = ListValueObject(value=[1, 2], title='ListTitle', parameter='items')

    deep_clone = deepcopy(value_object)

    assert deep_clone is not value_object
    assert deep_clone.value == [1, 2]
    assert deep_clone.value is not value_object.value
    assert deep_clone.title == value_object.title
    assert deep_clone.parameter == value_object.parameter

    deep_clone.value.append(3)
    assert value_object.value == [1, 2]

    memo: dict[int, Any] = {id(value_object): 'cached'}
    assert value_object.__deepcopy__(memo) == 'cached'


@mark.unit_testing
def test_value_object_type_returns_generic_argument() -> None:
    assert IntegerValueObject.type() is int


@mark.unit_testing
def test_value_object_type_returns_any_when_subclass_is_not_parameterized() -> None:
    assert UntypedValueObject.type() is Any


@mark.unit_testing
def test_value_object_type_returns_any_when_no_generic_arguments_are_available() -> None:
    class _Placeholder:
        __origin__ = ValueObject
        __args__ = ()

    class NoArgsValueObject(ValueObject[int]):
        pass

    original_bases = NoArgsValueObject.__orig_bases__  # type: ignore[ty:missing-attribute]
    NoArgsValueObject.__orig_bases__ = (_Placeholder,)  # type: ignore[ty:missing-attribute]

    try:
        assert NoArgsValueObject.type() is Any  # type: ignore[comparison-overlap]

    finally:
        NoArgsValueObject.__orig_bases__ = original_bases  # type: ignore[ty:missing-attribute]


@mark.unit_testing
def test_value_object_error_message_replaces_composed_class_names_whole() -> None:
    class Subject(NotEmptyStringValueObject, TrimmedStringValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Subject value <<< subject >>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.$',  # noqa: E501
    ):
        Subject(value=' subject ')


@mark.unit_testing
def test_value_object_error_message_does_not_replace_inside_the_inserted_title() -> None:
    class PrefixedTrimmedStringValueObject(NotEmptyStringValueObject, TrimmedStringValueObject):
        pass

    with assert_raises(
        expected_exception=ValueError,
        match=r'^PrefixedTrimmedStringValueObject value <<<>>> is an empty string\. Only non-empty strings are allowed\.$',  # noqa: E501
    ):
        PrefixedTrimmedStringValueObject(value='')


class Exclaimed(StringValueObject):
    @process(order=0)
    def _exclaim(self, value: str) -> str:
        return f'{value}!'


class Token(StringValueObject, SecretValueObject):
    pass


class OptionalName(StringValueObject, FallbackValueObject[None]):
    pass


class Numbers(TypedListValueObject[int]):
    pass


class User(BaseModel):
    def __init__(self, name: StringValueObject) -> None:
        self.name = name


def _restore(*, value: Any) -> Any:
    receiver, sender = Pipe(duplex=False)
    with receiver, sender:
        sender.send(value)

        return receiver.recv()


@mark.unit_testing
def test_value_object_pickle_restores_value_and_error_context() -> None:
    restored = _restore(value=StringValueObject(value='Ada', title='User', parameter='name'))

    assert type(restored) is StringValueObject
    assert (restored.value, restored.title, restored.parameter) == ('Ada', 'User', 'name')


@mark.unit_testing
def test_value_object_pickle_does_not_process_value_again() -> None:
    assert _restore(value=Exclaimed(value='hello')).value == 'hello!'


@mark.unit_testing
def test_value_object_pickle_restored_instance_is_immutable() -> None:
    restored = _restore(value=StringValueObject(value='Ada'))

    with assert_raises(
        expected_exception=AttributeError,
        match=r'^Cannot modify attribute "value" of immutable instance\.$',
    ):
        restored.value = 'Grace'


@mark.unit_testing
def test_value_object_pickle_supports_secret() -> None:
    restored = _restore(value=Token(value='hidden'))

    assert str(restored) == '********'
    assert restored.value == 'hidden'


@mark.unit_testing
def test_value_object_pickle_supports_fallback() -> None:
    assert _restore(value=OptionalName(value='Ada')).value == 'Ada'


@mark.unit_testing
def test_value_object_pickle_supports_model() -> None:
    user = User(name=StringValueObject(value='Ada'))

    assert _restore(value=user) == user


@mark.unit_testing
def test_value_object_pickle_supports_named_collection() -> None:
    assert _restore(value=Numbers(value=[1, 2])) == Numbers(value=[1, 2])


@mark.unit_testing
def test_value_object_pickle_supports_inline_list() -> None:
    values = TypedListValueObject[IntegerValueObject](value=[1, 2])

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_dict() -> None:
    values = DictValueObject[str, int](value={'a': 1})

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_mapping() -> None:
    values = MappingValueObject[str, int](value={'a': 1})

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_sequence() -> None:
    values = SequenceValueObject[int](value=[1, 2])

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_tuple() -> None:
    values = TupleValueObject[int](value=(1, 2))

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_set() -> None:
    values = SetValueObject[int](value={1, 2})

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_frozen_set() -> None:
    values = FrozenSetValueObject[int](value=frozenset({1, 2}))

    assert _restore(value=values) == values


@mark.unit_testing
def test_value_object_pickle_supports_inline_union() -> None:
    value = UnionValueObject[int | str](value='Ada')

    assert _restore(value=value) == value


@mark.unit_testing
def test_value_object_caches_decorated_methods_for_custom_marker_attribute() -> None:
    class Text(ValueObject[str]):
        pass

    value_object = Text(value='a')

    assert value_object._get_cached_decorated_methods(attribute_name='_is_custom') == ()
    assert Text.__dict__['_cached_custom_methods'] == ()
