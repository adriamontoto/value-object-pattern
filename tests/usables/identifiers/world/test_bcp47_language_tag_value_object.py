from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.identifiers.world import Bcp47LanguageTagValueObject


@mark.unit_testing
def test_bcp47_language_tag_value_object_accepts_and_normalizes_registered_tags() -> None:
    expected_tags = {
        'EN': 'en',
        'ES-es': 'es-ES',
        'ZH-cmn-hANS-cn': 'zh-cmn-Hans-CN',
        'DE-de-1901': 'de-DE-1901',
        'DE-ch-1901-X-TEST': 'de-CH-1901-x-test',
        'EN-OXENDICT': 'en-oxendict',
        'ES-419': 'es-419',
        'ES-419-X-TEST': 'es-419-x-test',
        'qaa-Qaaa-QM': 'qaa-Qaaa-QM',
        'I-KLINGON': 'i-klingon',
        'SGN-be-fr': 'sgn-BE-FR',
        'X-ACME': 'x-acme',
        'EN-u-CA-gregory-X-PRIVATE': 'en-u-ca-gregory-x-private',
    }

    for raw_tag, expected_tag in expected_tags.items():
        language_tag = Bcp47LanguageTagValueObject(value=StringMother.create(value=raw_tag))

        assert language_tag.value == expected_tag


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'Bcp47LanguageTagValueObject value <<<.*>>> must be a string. Got <<<.*>>> type.',
    ):
        Bcp47LanguageTagValueObject(value=StringMother.invalid_type())


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_malformed_tags() -> None:
    malformed_tags = (
        'en_US',
        'a',
        'e1',
        'zh-cdo-cjy-cmn-cpx',
        'en-a',
        'en-x',
        'en-x-abcdefghi',
        'x',
        'x-a!',
        'x-é',
        'en--US',
        'éñ',
        'en-abcdefghi',
    )

    for malformed_tag in malformed_tags:
        with assert_raises(
            expected_exception=ValueError,
            match=(
                rf'Bcp47LanguageTagValueObject value <<<{malformed_tag}>>> is not a well-formed BCP 47 language tag.'
            ),
        ):
            Bcp47LanguageTagValueObject(value=StringMother.create(value=malformed_tag))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_invalid_language_subtag() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Bcp47LanguageTagValueObject value <<<zz>>> has an invalid language subtag <<<zz>>>.',
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='zz'))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_invalid_extended_language_subtag() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(
            r'Bcp47LanguageTagValueObject value <<<en-cmn>>> has an invalid extended language subtag <<<cmn>>> '
            r'for language <<<en>>>.'
        ),
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='en-cmn'))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_invalid_script_subtag() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Bcp47LanguageTagValueObject value <<<en-Abcd>>> has an invalid script subtag <<<Abcd>>>.',
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='en-Abcd'))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_invalid_region_subtag() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Bcp47LanguageTagValueObject value <<<en-AB>>> has an invalid region subtag <<<AB>>>.',
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='en-AB'))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_invalid_variant_subtag() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Bcp47LanguageTagValueObject value <<<en-unknown>>> has an invalid variant subtag <<<unknown>>>.',
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='en-unknown'))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_duplicated_variant_subtag() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(r'Bcp47LanguageTagValueObject value <<<en-US-1901-1901>>> has a duplicated variant subtag <<<1901>>>.'),
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='en-US-1901-1901'))


@mark.unit_testing
def test_bcp47_language_tag_value_object_rejects_duplicated_extension_singleton() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=(
            r'Bcp47LanguageTagValueObject value <<<en-a-example-a-second>>> has a duplicated extension singleton '
            r'<<<a>>>.'
        ),
    ):
        Bcp47LanguageTagValueObject(value=StringMother.create(value='en-a-example-a-second'))
