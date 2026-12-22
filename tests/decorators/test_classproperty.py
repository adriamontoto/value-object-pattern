from object_mother_pattern.models import BaseMother
from pytest import mark, raises as assert_raises

from value_object_pattern.decorators import classproperty


class ClassPropertySample:
    prefix = 'hello'

    @classproperty
    def greeting(cls) -> str:  # noqa: N805
        """Classproperty docstring."""
        return cls.prefix.upper()


@mark.unit_testing
def test_classproperty_returns_same_value_for_class() -> None:
    assert ClassPropertySample.greeting == 'HELLO'


@mark.unit_testing
def test_classproperty_returns_same_value_for_instance() -> None:
    assert ClassPropertySample().greeting == 'HELLO'


@mark.unit_testing
def test_classproperty_preserves_docstring() -> None:
    descriptor = ClassPropertySample.__dict__['greeting']

    assert descriptor.__doc__ == 'Classproperty docstring.'


@mark.unit_testing
def test_classproperty_raises_type_error_when_not_callable() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'Wrapped function must be callable\. Got <<<.*>>> instead\.',
    ):
        classproperty(function=BaseMother.invalid_type())
