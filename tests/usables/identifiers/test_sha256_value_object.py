"""
Test Sha256ValueObject value object.
"""

from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers import Sha256ValueObject


@mark.unit_testing
def test_sha256_value_object_happy_path() -> None:
    """
    Test Sha256ValueObject value object happy path.
    """
    value = StringMother.hexadecimal(min_length=64, max_length=64)

    sha256 = Sha256ValueObject(value=value)

    assert type(sha256.value) is str
    assert sha256.value == value.lower()


@mark.unit_testing
def test_sha256_value_object_normalizes_value() -> None:
    """
    Test Sha256ValueObject value object normalizes the value to lowercase.
    """
    raw_value = 'E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855'
    expected_value = 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'

    sha256 = Sha256ValueObject(value=raw_value)

    assert sha256.value == expected_value


@mark.unit_testing
def test_sha256_value_object_invalid_type() -> None:
    """
    Test Sha256ValueObject value object raises TypeError when value is not a string.
    """
    with assert_raises(
        expected_exception=TypeError,
        match=r'Sha256ValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        Sha256ValueObject(value=StringMother.invalid_type())


@mark.unit_testing
def test_sha256_value_object_empty_string() -> None:
    """
    Test Sha256ValueObject value object raises ValueError when value is empty string.
    """
    with assert_raises(
        expected_exception=ValueError,
        match=r'Sha256ValueObject value <<<.*>>> is an empty string. Only non-empty strings are allowed.',
    ):
        Sha256ValueObject(value=StringMother.empty())


@mark.unit_testing
def test_sha256_value_object_not_trimmed() -> None:
    """
    Test Sha256ValueObject value object raises ValueError when value is not trimmed.
    """
    with assert_raises(
        expected_exception=ValueError,
        match=r'Sha256ValueObject value <<<.*>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        Sha256ValueObject(value=' e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ')


@mark.unit_testing
def test_sha256_value_object_invalid_length() -> None:
    """
    Test Sha256ValueObject value object raises ValueError when value does not have 64 characters.
    """
    with assert_raises(
        expected_exception=ValueError,
        match=r'Sha256ValueObject value <<<.*>>> is not a valid SHA-256 hash.',
    ):
        Sha256ValueObject(value=StringMother.hexadecimal(min_length=2, max_length=62))


@mark.unit_testing
def test_sha256_value_object_invalid_characters() -> None:
    """
    Test Sha256ValueObject value object raises ValueError when value contains non-hexadecimal characters.
    """
    with assert_raises(
        expected_exception=ValueError,
        match=r'Sha256ValueObject value <<<G3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855>>> is not a valid SHA-256 hash.',  # noqa: E501
    ):
        Sha256ValueObject(value='G3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855')
