from object_mother_pattern import StringMother
from object_mother_pattern.mothers.internet import UserAgentMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import UserAgentValueObject


@mark.unit_testing
def test_user_agent_value_object_happy_path() -> None:
    user_agent = UserAgentMother.create()

    string_value = UserAgentValueObject(value=user_agent)

    assert type(string_value.value) is str
    assert string_value.value == user_agent


@mark.unit_testing
def test_user_agent_value_object_invalid_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UserAgentValueObject value <<<[\s\S]*>>> contains invalid characters. Only printable characters are allowed.',  # noqa: E501
    ):
        UserAgentValueObject(value='Mozilla/5.0\nSafari/605.1.15')


@mark.unit_testing
def test_user_agent_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UserAgentValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        UserAgentValueObject(value=StringMother.empty())


@mark.unit_testing
def test_user_agent_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'UserAgentValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        UserAgentValueObject(value=StringMother.not_trimmed())


@mark.unit_testing
def test_user_agent_value_object_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'UserAgentValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        UserAgentValueObject(value=StringMother.invalid_type())
