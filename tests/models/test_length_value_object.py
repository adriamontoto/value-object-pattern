from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, NoReturn

from pytest import mark, raises as assert_raises

from value_object_pattern import LengthValueObject, SecretValueObject
from value_object_pattern.models.collections import DictValueObject, ListValueObject, UniqueItemsValueObject
from value_object_pattern.usables import BytesValueObject, StringValueObject


class PlanName(StringValueObject, LengthValueObject):
    MIN_LENGTH = 3
    MAX_LENGTH = 5


class PlanNameMarkerFirst(LengthValueObject, StringValueObject):
    MIN_LENGTH = 3
    MAX_LENGTH = 5


class PlanNameLengthError(ValueError):
    pass


class PlanNameWithCustomErrors(StringValueObject, LengthValueObject):
    MIN_LENGTH = 3
    MAX_LENGTH = 5

    @override
    def _raise_value_is_too_short(self, value: Any) -> NoReturn:
        raise PlanNameLengthError(f'Use at least {self.MIN_LENGTH} characters.')

    @override
    def _raise_value_is_too_long(self, value: Any) -> NoReturn:
        raise PlanNameLengthError(f'Use at most {self.MAX_LENGTH} characters.')


@mark.unit_testing
def test_length_value_object_accepts_minimum_length() -> None:
    assert PlanName(value='abc').value == 'abc'


@mark.unit_testing
def test_length_value_object_accepts_maximum_length() -> None:
    assert PlanName(value='abcde').value == 'abcde'


@mark.unit_testing
def test_length_value_object_exposes_limits() -> None:
    assert PlanName.MIN_LENGTH == 3
    assert PlanName.MAX_LENGTH == 5


@mark.unit_testing
def test_length_value_object_has_no_limits_by_default() -> None:
    class Name(StringValueObject, LengthValueObject):
        pass

    assert Name.MIN_LENGTH is None
    assert Name.MAX_LENGTH is None
    assert Name(value='').value == ''


@mark.unit_testing
def test_length_value_object_raises_when_value_is_too_short() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^PlanName value <<<ab>>> is too short\. Minimum length is <<<3>>>\. Got length <<<2>>>\.$',
    ):
        PlanName(value='ab')


@mark.unit_testing
def test_length_value_object_raises_when_value_is_too_long() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^PlanName value <<<abcdef>>> is too long\. Maximum length is <<<5>>>\. Got length <<<6>>>\.$',
    ):
        PlanName(value='abcdef')


@mark.unit_testing
def test_length_value_object_raises_when_marker_is_first_base() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^PlanNameMarkerFirst value <<<ab>>> is too short\. Minimum length is <<<3>>>\. Got length <<<2>>>\.$',
    ):
        PlanNameMarkerFirst(value='ab')


@mark.unit_testing
def test_length_value_object_checks_type_first_when_marker_is_first_base() -> None:
    value: Any = 5

    with assert_raises(
        expected_exception=TypeError,
        match=r'^PlanNameMarkerFirst value <<<5>>> must be a string\. Got <<<int>>> type\.$',
    ):
        PlanNameMarkerFirst(value=value)


@mark.unit_testing
def test_length_value_object_can_raise_custom_error_when_value_is_too_short() -> None:
    with assert_raises(
        expected_exception=PlanNameLengthError,
        match=r'^Use at least 3 characters\.$',
    ):
        PlanNameWithCustomErrors(value='ab')


@mark.unit_testing
def test_length_value_object_can_raise_custom_error_when_value_is_too_long() -> None:
    with assert_raises(
        expected_exception=PlanNameLengthError,
        match=r'^Use at most 5 characters\.$',
    ):
        PlanNameWithCustomErrors(value='abcdef')


@mark.unit_testing
def test_length_value_object_works_with_bytes() -> None:
    class Payload(BytesValueObject, LengthValueObject):
        MAX_LENGTH = 2

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Payload value <<<b.abc.>>> is too long\. Maximum length is <<<2>>>\. Got length <<<3>>>\.$',
    ):
        Payload(value=b'abc')


@mark.unit_testing
def test_length_value_object_works_with_list() -> None:
    class Numbers(ListValueObject[int], LengthValueObject):
        MAX_LENGTH = 2

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Numbers value <<<\[1, 2, 3\]>>> is too long\. Maximum length is <<<2>>>\. Got length <<<3>>>\.$',
    ):
        Numbers(value=[1, 2, 3])


@mark.unit_testing
def test_length_value_object_raises_when_list_update_exceeds_maximum() -> None:
    class Numbers(ListValueObject[int], LengthValueObject):
        MAX_LENGTH = 2

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Numbers value <<<\[1, 2, 3\]>>> is too long\. Maximum length is <<<2>>>\. Got length <<<3>>>\.$',
    ):
        Numbers(value=[1, 2]).add(item=3)


@mark.unit_testing
def test_length_value_object_works_with_dict() -> None:
    class Stock(DictValueObject[str, int], LengthValueObject):
        MIN_LENGTH = 1

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Stock value <<<\{\}>>> is too short\. Minimum length is <<<1>>>\. Got length <<<0>>>\.$',
    ):
        Stock(value={})


@mark.unit_testing
def test_length_value_object_runs_in_order_of_combined_markers() -> None:
    class Numbers(ListValueObject[int], LengthValueObject, UniqueItemsValueObject):
        MAX_LENGTH = 2

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Numbers value <<<\[1, 1, 1\]>>> is too long\. Maximum length is <<<2>>>\. Got length <<<3>>>\.$',
    ):
        Numbers(value=[1, 1, 1])


@mark.unit_testing
def test_length_value_object_masks_secret() -> None:
    class Password(StringValueObject, SecretValueObject, LengthValueObject):
        MIN_LENGTH = 8

    with assert_raises(
        expected_exception=ValueError,
        match=r'^Password value <<<\*\*\*\*\*\*\*\*>>> is too short\. Minimum length is <<<\*\*\*\*\*\*\*\*>>>\. Got length <<<\*\*\*\*\*\*\*\*>>>\.$',  # noqa: E501
    ):
        Password(value='hidden')


@mark.unit_testing
def test_length_value_object_raises_when_limit_is_not_integer() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'^Name MIN_LENGTH <<<True>>> must be an integer or None\. Got <<<bool>>> type\.$',
    ):

        class Name(StringValueObject, LengthValueObject):
            MIN_LENGTH = True


@mark.unit_testing
def test_length_value_object_raises_when_limit_is_negative() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Name MAX_LENGTH <<<-1>>> must not be negative\.$',
    ):

        class Name(StringValueObject, LengthValueObject):
            MAX_LENGTH = -1


@mark.unit_testing
def test_length_value_object_raises_when_minimum_is_greater_than_maximum() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Name MIN_LENGTH <<<5>>> must be lower than or equal to MAX_LENGTH <<<3>>>\.$',
    ):

        class Name(LengthValueObject, StringValueObject):
            MIN_LENGTH = 5
            MAX_LENGTH = 3
