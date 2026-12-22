from object_mother_pattern import StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import MediaTypeValueObject


@mark.unit_testing
def test_media_type_value_object_normalizes_case_insensitive_components() -> None:
    value = StringMother.create(value='Application/JSON; Charset="UTF-8"')

    media_type = MediaTypeValueObject(value=value)

    assert media_type.value == 'application/json; charset="UTF-8"'
    assert media_type.top_level_type == 'application'
    assert media_type.subtype == 'json'
    assert media_type.parameters == {'charset': 'UTF-8'}


@mark.unit_testing
def test_media_type_value_object_accepts_extensible_token_syntax() -> None:
    value = StringMother.create(value='application/vnd.example+json; version=2')

    media_type = MediaTypeValueObject(value=value)

    assert media_type.value == value
    assert media_type.top_level_type == 'application'
    assert media_type.subtype == 'vnd.example+json'
    assert media_type.parameters == {'version': '2'}


@mark.unit_testing
def test_media_type_value_object_parses_quoted_parameter_separators_and_escapes() -> None:
    value = StringMother.create(value='multipart/form-data; boundary="part;\\"one"')

    media_type = MediaTypeValueObject(value=value)

    assert media_type.value == value
    assert media_type.parameters == {'boundary': 'part;"one'}


@mark.unit_testing
def test_media_type_value_object_application_octet_stream_named_constructor() -> None:
    assert MediaTypeValueObject.APPLICATION_OCTET_STREAM().value == 'application/octet-stream'


@mark.unit_testing
def test_media_type_value_object_application_pdf_named_constructor() -> None:
    assert MediaTypeValueObject.APPLICATION_PDF().value == 'application/pdf'


@mark.unit_testing
def test_media_type_value_object_application_xml_named_constructor() -> None:
    assert MediaTypeValueObject.APPLICATION_XML().value == 'application/xml'


@mark.unit_testing
def test_media_type_value_object_application_zip_named_constructor() -> None:
    assert MediaTypeValueObject.APPLICATION_ZIP().value == 'application/zip'


@mark.unit_testing
def test_media_type_value_object_audio_mpeg_named_constructor() -> None:
    assert MediaTypeValueObject.AUDIO_MPEG().value == 'audio/mpeg'


@mark.unit_testing
def test_media_type_value_object_form_urlencoded_named_constructor() -> None:
    assert MediaTypeValueObject.FORM_URLENCODED().value == 'application/x-www-form-urlencoded'


@mark.unit_testing
def test_media_type_value_object_image_gif_named_constructor() -> None:
    assert MediaTypeValueObject.IMAGE_GIF().value == 'image/gif'


@mark.unit_testing
def test_media_type_value_object_image_jpeg_named_constructor() -> None:
    assert MediaTypeValueObject.IMAGE_JPEG().value == 'image/jpeg'


@mark.unit_testing
def test_media_type_value_object_image_png_named_constructor() -> None:
    assert MediaTypeValueObject.IMAGE_PNG().value == 'image/png'


@mark.unit_testing
def test_media_type_value_object_image_svg_xml_named_constructor() -> None:
    assert MediaTypeValueObject.IMAGE_SVG_XML().value == 'image/svg+xml'


@mark.unit_testing
def test_media_type_value_object_json_named_constructor() -> None:
    assert MediaTypeValueObject.JSON().value == 'application/json'


@mark.unit_testing
def test_media_type_value_object_multipart_form_data_named_constructor() -> None:
    assert MediaTypeValueObject.MULTIPART_FORM_DATA().value == 'multipart/form-data'


@mark.unit_testing
def test_media_type_value_object_text_css_named_constructor() -> None:
    assert MediaTypeValueObject.TEXT_CSS().value == 'text/css'


@mark.unit_testing
def test_media_type_value_object_text_html_named_constructor() -> None:
    assert MediaTypeValueObject.TEXT_HTML().value == 'text/html'


@mark.unit_testing
def test_media_type_value_object_text_javascript_named_constructor() -> None:
    assert MediaTypeValueObject.TEXT_JAVASCRIPT().value == 'text/javascript'


@mark.unit_testing
def test_media_type_value_object_text_plain_named_constructor() -> None:
    assert MediaTypeValueObject.TEXT_PLAIN().value == 'text/plain'


@mark.unit_testing
def test_media_type_value_object_video_mp4_named_constructor() -> None:
    assert MediaTypeValueObject.VIDEO_MP4().value == 'video/mp4'


@mark.unit_testing
def test_media_type_value_object_has_empty_parameters_without_parameter_section() -> None:
    media_type = MediaTypeValueObject(value=StringMother.create(value='text/plain'))

    assert media_type.parameters == {}


@mark.unit_testing
def test_media_type_value_object_rejects_missing_subtype() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MediaTypeValueObject value <<<application>>> is not a valid HTTP media type\.',
    ):
        MediaTypeValueObject(value=StringMother.create(value='application'))


@mark.unit_testing
def test_media_type_value_object_rejects_space_before_parameter_equals() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MediaTypeValueObject value <<<application/json; charset =utf-8>>> is not a valid HTTP media type\.',
    ):
        MediaTypeValueObject(value=StringMother.create(value='application/json; charset =utf-8'))


@mark.unit_testing
def test_media_type_value_object_rejects_unterminated_quoted_parameter() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MediaTypeValueObject value <<<application/json; charset="utf-8>>> is not a valid HTTP media type\.',
    ):
        MediaTypeValueObject(value=StringMother.create(value='application/json; charset="utf-8'))


@mark.unit_testing
def test_media_type_value_object_rejects_repeated_parameter_name() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MediaTypeValueObject value <<<application/json; charset=utf-8; Charset=ascii>>> is not a valid HTTP media type\.',  # noqa: E501
    ):
        MediaTypeValueObject(value=StringMother.create(value='application/json; charset=utf-8; Charset=ascii'))


@mark.unit_testing
def test_media_type_value_object_normalizes_parameter_whitespace() -> None:
    media_type = MediaTypeValueObject(value=StringMother.create(value='text/plain\t;\tcharset=utf-8'))

    assert media_type.value == 'text/plain; charset=utf-8'
    assert media_type.parameters == {'charset': 'utf-8'}


@mark.unit_testing
def test_media_type_value_object_rejects_invalid_type() -> None:
    with assert_raises(
        expected_exception=TypeError,
        match=r'MediaTypeValueObject value <<<.*>>> must be a string\. Got <<<.*>>> type\.',
    ):
        MediaTypeValueObject(value=StringMother.invalid_type())


@mark.unit_testing
def test_media_type_value_object_rejects_empty_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MediaTypeValueObject value <<<>>> is an empty string\. Only non-empty strings are allowed\.',
    ):
        MediaTypeValueObject(value='')


@mark.unit_testing
def test_media_type_value_object_rejects_untrimmed_value() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MediaTypeValueObject value <<< text/plain>>> contains leading or trailing whitespaces\. Only trimmed values are allowed\.',  # noqa: E501
    ):
        MediaTypeValueObject(value=' text/plain')


@mark.unit_testing
def test_media_type_value_object_uses_custom_title_and_parameter_in_errors() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'Upload content_type <<<application>>> is not a valid HTTP media type\.',
    ):
        MediaTypeValueObject(value='application', title='Upload', parameter='content_type')
