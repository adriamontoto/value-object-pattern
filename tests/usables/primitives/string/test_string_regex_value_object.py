from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from copy import deepcopy
from pickle import dumps, loads
from re import compile, purge
from typing import Any, NoReturn

from pytest import mark, raises as assert_raises

from value_object_pattern import SecretValueObject, process
from value_object_pattern.usables import StringRegexValueObject


class InvalidFilterError(ValueError):
    pass


class InvalidArgumentError(TypeError):
    pass


class Filter(StringRegexValueObject):
    @override
    def _raise_value_is_not_regex(self, value: str) -> NoReturn:
        raise InvalidFilterError(f'Invalid filter {value}.')

    @override
    def _raise_argument_is_not_string(self, argument: Any, parameter: str) -> NoReturn:
        raise InvalidArgumentError(f'Invalid {parameter} {argument}.')


class LowercaseRegex(StringRegexValueObject):
    @process(order=0)
    def _ensure_value_is_lowercase(self, value: str) -> str:
        return value.lower()


class SecretRegex(StringRegexValueObject, SecretValueObject):
    pass


@mark.unit_testing
def test_string_regex_value_object_keeps_original_string() -> None:
    regex = StringRegexValueObject(value=r' [a-z]+ ')

    assert regex.value == ' [a-z]+ '


@mark.unit_testing
def test_string_regex_value_object_raises_when_value_is_not_string() -> None:
    invalid_value: Any = compile(pattern='a')

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject value <<<.*>>> must be a string\. Got <<<Pattern>>> type\.$',
    ):
        StringRegexValueObject(value=invalid_value)


@mark.unit_testing
def test_string_regex_value_object_raises_when_value_is_empty() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^StringRegexValueObject value <<<>>> is an empty string\. Only non-empty strings are allowed\.$',
    ):
        StringRegexValueObject(value='')


@mark.unit_testing
def test_string_regex_value_object_raises_when_syntax_is_invalid() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^StringRegexValueObject value <<<.*>>> is not a valid regular expression\.$',
    ):
        StringRegexValueObject(value='(')


@mark.unit_testing
def test_string_regex_value_object_raises_when_repetition_is_too_large() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^StringRegexValueObject value <<<.*>>> is not a valid regular expression\.$',
    ):
        StringRegexValueObject(value='a{99999999999999999999}')


@mark.unit_testing
def test_string_regex_value_object_raises_when_nesting_is_too_deep() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^StringRegexValueObject value <<<.*>>> is not a valid regular expression\.$',
    ):
        StringRegexValueObject(value='(' * 5000 + ')' * 5000)


@mark.unit_testing
def test_string_regex_value_object_uses_custom_title_and_parameter() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'^Filter expression <<<\(>>> is not a valid regular expression\.$',
    ):
        StringRegexValueObject(value='(', title='Filter', parameter='expression')


@mark.unit_testing
def test_string_regex_value_object_custom_error_hook() -> None:
    with assert_raises(expected_exception=InvalidFilterError, match=r'^Invalid filter \(\.$'):
        Filter(value='(')


@mark.unit_testing
def test_string_regex_value_object_pattern_is_reused() -> None:
    regex = StringRegexValueObject(value='a+')
    pattern = regex.pattern
    purge()

    assert regex.pattern is pattern
    assert pattern.pattern == 'a+'


@mark.unit_testing
def test_string_regex_value_object_pattern_uses_processed_value() -> None:
    regex = LowercaseRegex(value='ABC')

    assert regex.value == 'abc'
    assert regex.matches(text='abc')


@mark.unit_testing
def test_string_regex_value_object_inline_flags() -> None:
    assert StringRegexValueObject(value='(?i)abc').matches(text='ABC')


@mark.unit_testing
def test_string_regex_value_object_matches_whole_text() -> None:
    assert StringRegexValueObject(value='[0-9]+').matches(text='42')


@mark.unit_testing
def test_string_regex_value_object_does_not_match_partial_text() -> None:
    assert not StringRegexValueObject(value='[0-9]+').matches(text='42 apples')


@mark.unit_testing
def test_string_regex_value_object_is_found_in_text() -> None:
    assert StringRegexValueObject(value='[0-9]+').is_found_in(text='42 apples')


@mark.unit_testing
def test_string_regex_value_object_is_not_found_in_text() -> None:
    assert not StringRegexValueObject(value='[0-9]+').is_found_in(text='apples')


@mark.unit_testing
def test_string_regex_value_object_find_first() -> None:
    assert StringRegexValueObject(value='[0-9]+').find_first(text='42 apples, 7 pears') == '42'


@mark.unit_testing
def test_string_regex_value_object_find_first_without_match() -> None:
    assert StringRegexValueObject(value='[0-9]+').find_first(text='apples') is None


@mark.unit_testing
def test_string_regex_value_object_find_all_returns_complete_matches_with_groups() -> None:
    assert StringRegexValueObject(value='([a-z])([0-9])').find_all(text='a1 b2') == ('a1', 'b2')


@mark.unit_testing
def test_string_regex_value_object_find_all_without_match() -> None:
    assert StringRegexValueObject(value='[0-9]+').find_all(text='apples') == ()


@mark.unit_testing
def test_string_regex_value_object_extract_named_groups() -> None:
    regex = StringRegexValueObject(value='(?P<name>[a-z]+)(?:-(?P<number>[0-9]+))?')

    assert regex.extract(text='order-42') == {'name': 'order', 'number': '42'}
    assert regex.extract(text='order') == {'name': 'order', 'number': None}


@mark.unit_testing
def test_string_regex_value_object_extract_without_named_groups() -> None:
    assert StringRegexValueObject(value='([0-9]+)').extract(text='42') == {}


@mark.unit_testing
def test_string_regex_value_object_extract_without_match() -> None:
    assert StringRegexValueObject(value='(?P<number>[0-9]+)').extract(text='apples') is None


@mark.unit_testing
def test_string_regex_value_object_replace_every_match() -> None:
    assert StringRegexValueObject(value='[0-9]').replace(text='pin 1234', replacement='*') == 'pin ****'


@mark.unit_testing
def test_string_regex_value_object_replace_with_group_reference() -> None:
    regex = StringRegexValueObject(value='(?P<name>[a-z]+)-([0-9]+)')

    assert regex.replace(text='order-42', replacement=r'\2-\g<name>') == '42-order'


@mark.unit_testing
def test_string_regex_value_object_replace_raises_when_group_number_is_unknown() -> None:
    regex = StringRegexValueObject(value='a')

    with assert_raises(
        expected_exception=ValueError,
        match=r'^StringRegexValueObject replacement <<<.*>>> is not a valid replacement template\.$',
    ):
        regex.replace(text='a', replacement=r'\1')


@mark.unit_testing
def test_string_regex_value_object_replace_raises_when_group_name_is_unknown() -> None:
    regex = StringRegexValueObject(value='a')

    with assert_raises(
        expected_exception=ValueError,
        match=r'^StringRegexValueObject replacement <<<.*>>> is not a valid replacement template\.$',
    ):
        regex.replace(text='a', replacement=r'\g<name>')


@mark.unit_testing
def test_string_regex_value_object_replace_raises_when_replacement_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_replacement: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject replacement <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.replace(text='a', replacement=invalid_replacement)


@mark.unit_testing
def test_string_regex_value_object_split() -> None:
    assert StringRegexValueObject(value='[,;] *').split(text='a, b;c') == ('a', 'b', 'c')


@mark.unit_testing
def test_string_regex_value_object_split_includes_groups() -> None:
    assert StringRegexValueObject(value='(,)|;').split(text='a,b;c') == ('a', ',', 'b', None, 'c')


@mark.unit_testing
def test_string_regex_value_object_matches_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.matches(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_is_found_in_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.is_found_in(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_find_first_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.find_first(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_find_all_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.find_all(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_extract_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.extract(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_replace_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.replace(text=invalid_text, replacement='b')


@mark.unit_testing
def test_string_regex_value_object_split_raises_when_text_is_not_string() -> None:
    regex = StringRegexValueObject(value='a')
    invalid_text: Any = 1

    with assert_raises(
        expected_exception=TypeError,
        match=r'^StringRegexValueObject text <<<1>>> must be a string\. Got <<<int>>> type\.$',
    ):
        regex.split(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_copy_and_pickle_after_use() -> None:
    regex = StringRegexValueObject(value='a+')
    assert regex.matches(text='aa')

    assert deepcopy(regex) == regex
    assert loads(dumps(regex)) == regex  # noqa: S301
    assert loads(dumps(regex)).matches(text='aa')  # noqa: S301


@mark.unit_testing
def test_string_regex_value_object_equality_ignores_cached_pattern() -> None:
    used_regex = StringRegexValueObject(value='a+')
    assert used_regex.matches(text='aa')

    assert used_regex == StringRegexValueObject(value='a+')
    assert hash(used_regex) == hash(StringRegexValueObject(value='a+'))


@mark.unit_testing
def test_string_regex_value_object_secret_error_hides_value() -> None:
    with assert_raises(expected_exception=ValueError) as error:
        SecretRegex(value='(hidden')

    assert 'hidden' not in str(object=error.value)


@mark.unit_testing
def test_string_regex_value_object_custom_text_error_hook() -> None:
    invalid_text: Any = 1

    with assert_raises(expected_exception=InvalidArgumentError, match=r'^Invalid text 1\.$'):
        Filter(value='a').matches(text=invalid_text)


@mark.unit_testing
def test_string_regex_value_object_custom_replacement_error_hook() -> None:
    invalid_replacement: Any = 1

    with assert_raises(expected_exception=InvalidArgumentError, match=r'^Invalid replacement 1\.$'):
        Filter(value='a').replace(text='a', replacement=invalid_replacement)
