from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from typing import Any, NoReturn

from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern import BaseModel, validation
from value_object_pattern.usables.internet import SemanticVersionValueObject


@mark.unit_testing
def test_semantic_version_value_object_happy_path() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='1.2.3'))

    assert version.value == '1.2.3'
    assert version.major == 1
    assert version.minor == 2
    assert version.patch == 3


@mark.unit_testing
def test_semantic_version_value_object_components_are_integers() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='1.2.3'))

    assert type(version.major) is int
    assert type(version.minor) is int
    assert type(version.patch) is int


@mark.unit_testing
def test_semantic_version_value_object_accepts_zero_components() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='0.0.0'))

    assert version.value == '0.0.0'
    assert version.major == 0
    assert version.minor == 0
    assert version.patch == 0


@mark.unit_testing
def test_semantic_version_value_object_accepts_multi_digit_components() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='10.20.300'))

    assert version.value == '10.20.300'
    assert version.major == 10
    assert version.minor == 20
    assert version.patch == 300


@mark.unit_testing
def test_semantic_version_value_object_accepts_arbitrarily_large_components() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='12345678901234567890.20.300'))

    assert version.major == 12_345_678_901_234_567_890


@mark.unit_testing
def test_semantic_version_value_object_invalid_type() -> None:
    value: Any = None

    with assert_raises(
        expected_exception=TypeError,
        match=r'SemanticVersionValueObject value <<<None>>> must be a string. Got <<<NoneType>>> type.',
    ):
        SemanticVersionValueObject(value=value)


@mark.unit_testing
def test_semantic_version_value_object_rejects_bytes() -> None:
    value: Any = b'1.2.3'

    with assert_raises(
        expected_exception=TypeError,
        match=r"SemanticVersionValueObject value <<<b'1\.2\.3'>>> must be a string. Got <<<bytes>>> type.",
    ):
        SemanticVersionValueObject(value=value)


@mark.unit_testing
def test_semantic_version_value_object_rejects_non_string_values() -> None:
    invalid_values: tuple[Any, ...] = (True, 123, 1.2, (1, 2, 3), ['1', '2', '3'])

    for invalid_value in invalid_values:
        with assert_raises(
            expected_exception=TypeError,
            match=r'SemanticVersionValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
        ):
            SemanticVersionValueObject(value=invalid_value)


@mark.unit_testing
def test_semantic_version_value_object_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<>>> is an empty string. Only non-empty strings are allowed.',
    ):
        SemanticVersionValueObject(value=StringMother.create(value=''))


@mark.unit_testing
def test_semantic_version_value_object_not_trimmed() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<< 1\.2\.3>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value=' 1.2.3'))


@mark.unit_testing
def test_semantic_version_value_object_trailing_whitespace() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2\.3 >>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.2.3 '))


@mark.unit_testing
def test_semantic_version_value_object_trailing_newline() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2\.3\n>>> contains leading or trailing whitespaces. Only trimmed values are allowed.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.2.3\n'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_missing_components() -> None:
    invalid_values = ('1', '1.2', '.1.2', '1..2', '1.2.')

    for invalid_value in invalid_values:
        with assert_raises(
            expected_exception=ValueError,
            match=rf'SemanticVersionValueObject value <<<{invalid_value}>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
        ):
            SemanticVersionValueObject(value=StringMother.create(value=invalid_value))


@mark.unit_testing
def test_semantic_version_value_object_rejects_extra_components() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2\.3\.4>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.2.3.4'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_leading_zeros() -> None:
    invalid_values = ('01.2.3', '1.02.3', '1.2.03', '00.0.0')

    for invalid_value in invalid_values:
        with assert_raises(
            expected_exception=ValueError,
            match=rf'SemanticVersionValueObject value <<<{invalid_value}>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
        ):
            SemanticVersionValueObject(value=StringMother.create(value=invalid_value))


@mark.unit_testing
def test_semantic_version_value_object_rejects_signed_components() -> None:
    invalid_values = ('-1.2.3', '1.-2.3', '1.2.-3', '+1.2.3', '1.+2.3', '1.2.+3')

    for invalid_value in invalid_values:
        with assert_raises(
            expected_exception=ValueError,
            match=r'SemanticVersionValueObject value <<<.*>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
        ):
            SemanticVersionValueObject(value=StringMother.create(value=invalid_value))


@mark.unit_testing
def test_semantic_version_value_object_rejects_version_prefix() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<v1\.2\.3>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='v1.2.3'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_pre_release() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2\.3-alpha\.1>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.2.3-alpha.1'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_build_metadata() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2\.3\+build\.1>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.2.3+build.1'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_inner_space() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2\. 3>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.2. 3'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_inner_newline() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.\n2\.3>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value=StringMother.create(value='1.\n2.3'))


@mark.unit_testing
def test_semantic_version_value_object_rejects_non_numeric_components() -> None:
    invalid_values = ('a.b.c', '1,2,3', '1.2.3\x00')

    for invalid_value in invalid_values:
        with assert_raises(
            expected_exception=ValueError,
            match=r'SemanticVersionValueObject value <<<.*>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
        ):
            SemanticVersionValueObject(value=StringMother.create(value=invalid_value))


@mark.unit_testing
def test_semantic_version_value_object_rejects_non_ascii_digits() -> None:
    invalid_values = ('\u0661.\u0662.\u0663', '1.2.\uff13')

    for invalid_value in invalid_values:
        with assert_raises(
            expected_exception=ValueError,
            match=rf'SemanticVersionValueObject value <<<{invalid_value}>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
        ):
            SemanticVersionValueObject(value=StringMother.create(value=invalid_value))


@mark.unit_testing
def test_semantic_version_value_object_increase_patch() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='1.2.3'))

    increased = version.increase_patch()

    assert type(increased) is SemanticVersionValueObject
    assert increased is not version
    assert increased.value == '1.2.4'
    assert version.value == '1.2.3'


@mark.unit_testing
def test_semantic_version_value_object_increase_minor_resets_patch() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='1.2.3'))

    increased = version.increase_minor()

    assert type(increased) is SemanticVersionValueObject
    assert increased is not version
    assert increased.value == '1.3.0'
    assert version.value == '1.2.3'


@mark.unit_testing
def test_semantic_version_value_object_increase_major_resets_minor_and_patch() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='1.2.3'))

    increased = version.increase_major()

    assert type(increased) is SemanticVersionValueObject
    assert increased is not version
    assert increased.value == '2.0.0'
    assert version.value == '1.2.3'


@mark.unit_testing
def test_semantic_version_value_object_increases_from_zero_version() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='0.0.0'))

    assert version.increase_patch().value == '0.0.1'
    assert version.increase_minor().value == '0.1.0'
    assert version.increase_major().value == '1.0.0'


@mark.unit_testing
def test_semantic_version_value_object_increases_carry_to_multi_digit_components() -> None:
    assert SemanticVersionValueObject(value='1.2.9').increase_patch().value == '1.2.10'
    assert SemanticVersionValueObject(value='1.9.9').increase_minor().value == '1.10.0'
    assert SemanticVersionValueObject(value='9.9.9').increase_major().value == '10.0.0'


@mark.unit_testing
def test_semantic_version_value_object_increases_preserve_hash_of_original() -> None:
    version = SemanticVersionValueObject(value=StringMother.create(value='1.2.3'))
    original_hash = hash(version)

    version.increase_patch()
    version.increase_minor()
    version.increase_major()

    assert hash(version) == original_hash


@mark.unit_testing
def test_semantic_version_value_object_increases_preserve_subclass_and_error_metadata() -> None:
    class ReleaseVersion(SemanticVersionValueObject):
        pass

    version = ReleaseVersion(value='1.2.3', title='Release', parameter='version')

    for increased in (version.increase_patch(), version.increase_minor(), version.increase_major()):
        assert type(increased) is ReleaseVersion
        assert increased.title == 'Release'
        assert increased.parameter == 'version'


@mark.unit_testing
def test_semantic_version_value_object_increases_reapply_subclass_validation() -> None:
    class PinnedVersion(SemanticVersionValueObject):
        @validation(order=0)
        def _ensure_value_is_pinned(self, value: str) -> None:
            if value != '1.2.3':
                raise ValueError('PinnedVersion value must remain pinned.')

    version = PinnedVersion(value='1.2.3', title='Release', parameter='version')

    for increase in (version.increase_patch, version.increase_minor, version.increase_major):
        with assert_raises(expected_exception=ValueError, match=r'Release version must remain pinned\.'):
            increase()

    assert version.value == '1.2.3'


@mark.unit_testing
def test_semantic_version_value_object_uses_custom_error_metadata() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Release version <<<01\.2\.3>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        SemanticVersionValueObject(value='01.2.3', title='Release', parameter='version')


@mark.unit_testing
def test_semantic_version_value_object_supports_custom_validation_errors() -> None:
    class ReleaseVersion(SemanticVersionValueObject):
        @override
        def _raise_value_is_not_semantic_version(self, value: str) -> NoReturn:
            raise SyntaxError(f'Invalid release version: {value}')

    with assert_raises(expected_exception=SyntaxError, match=r'Invalid release version: 1\.2'):
        ReleaseVersion(value='1.2')


@mark.unit_testing
def test_semantic_version_value_object_value_is_immutable() -> None:
    version: Any = SemanticVersionValueObject(value='1.2.3')

    with assert_raises(
        expected_exception=AttributeError,
        match=r'Cannot modify attribute "value" of immutable instance.',
    ):
        version.value = '9.9.9'

    assert version.value == '1.2.3'


@mark.unit_testing
def test_semantic_version_value_object_components_are_read_only() -> None:
    version: Any = SemanticVersionValueObject(value='1.2.3')

    for attribute in ('major', 'minor', 'patch'):
        with assert_raises(
            expected_exception=AttributeError,
            match=rf'SemanticVersionValueObject object has no attribute "{attribute}".',
        ):
            setattr(version, attribute, 99)

    assert version.value == '1.2.3'


@mark.unit_testing
def test_semantic_version_value_object_round_trips_as_a_string_primitive() -> None:
    class Release(BaseModel):
        def __init__(self, version: SemanticVersionValueObject) -> None:
            self.version = version

    release = Release.from_primitives(primitives={'version': '1.2.3'})

    assert type(release.version) is SemanticVersionValueObject
    assert release.to_primitives() == {'version': '1.2.3'}
    assert repr(release.version) == "SemanticVersionValueObject(value='1.2.3')"


@mark.unit_testing
def test_semantic_version_value_object_from_primitives_rejects_invalid_version() -> None:
    class Release(BaseModel):
        def __init__(self, version: SemanticVersionValueObject) -> None:
            self.version = version

    with assert_raises(
        expected_exception=ValueError,
        match=r'SemanticVersionValueObject value <<<1\.2>>> must use major\.minor\.patch format with non-negative ASCII integers and no leading zeros\.',  # noqa: E501
    ):
        Release.from_primitives(primitives={'version': '1.2'})


@mark.unit_testing
def test_semantic_version_value_object_operators() -> None:
    lower = SemanticVersionValueObject(value='1.9.0')
    higher = SemanticVersionValueObject(value='1.10.0')

    assert lower < higher
    assert lower <= higher
    assert higher > lower
    assert higher >= lower
    assert not higher < lower
    assert sorted([higher, lower]) == [lower, higher]
