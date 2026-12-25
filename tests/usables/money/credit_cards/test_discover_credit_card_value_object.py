from re import escape

from object_mother_pattern.mothers.money import DiscoverCreditCardMother, VisaCreditCardMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.money.credit_cards import (
    DiscoverCreditCardValueObject,
)


@mark.unit_testing
def test_discover_credit_card_value_object_happy_path() -> None:
    raw_value = '6011-1111-1111-1117'
    expected_value = '6011111111111117'

    card = DiscoverCreditCardValueObject(value=raw_value)

    assert type(card.value) is str
    assert card.value == expected_value
    assert DiscoverCreditCardValueObject.identification_regex().fullmatch(raw_value)
    assert DiscoverCreditCardValueObject.validation_regex().fullmatch(expected_value)


@mark.unit_testing
def test_discover_credit_card_value_object_invalid_value() -> None:
    value = VisaCreditCardMother.create()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'DiscoverCreditCardValueObject value <<<{value}>>> is not a valid Discover credit card number.'),
    ):
        DiscoverCreditCardValueObject(value=value)


@mark.unit_testing
def test_discover_credit_card_value_object_invalid_luhn_checksum() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DiscoverCreditCardValueObject value <<<6011111111111118>>> is not a valid Discover credit card number.',  # noqa: E501
    ):
        DiscoverCreditCardValueObject(value='6011111111111118')


@mark.unit_testing
def test_discover_credit_card_value_object_invalid_processed_value() -> None:
    card = DiscoverCreditCardValueObject(value='6011-1111-1111-1117')

    with assert_raises(
        expected_exception=ValueError,
        match=r'DiscoverCreditCardValueObject value <<<6011111111111117>>> is not a valid Discover credit card number.',  # noqa: E501
    ):
        card._ensure_value_follows_validation_regex(value='6011111111111117', processed_value='INVALID')


@mark.unit_testing
def test_discover_credit_card_value_object_accepts_16_and_19_digits_with_6011_prefix() -> None:
    assert DiscoverCreditCardValueObject(value='6011000000000004').value == '6011000000000004'
    assert DiscoverCreditCardValueObject(value='6011000000000000001').value == '6011000000000000001'


@mark.unit_testing
def test_discover_credit_card_value_object_rejects_20_digits_with_6011_prefix() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DiscoverCreditCardValueObject value <<<60110000000000000004>>> is not a valid Discover credit card number.',  # noqa: E501
    ):
        DiscoverCreditCardValueObject(value='60110000000000000004')


@mark.unit_testing
def test_discover_credit_card_value_object_accepts_16_and_19_digits_with_622126_prefix() -> None:
    assert DiscoverCreditCardValueObject(value='6221260000000000').value == '6221260000000000'
    assert DiscoverCreditCardValueObject(value='6221260000000000001').value == '6221260000000000001'


@mark.unit_testing
def test_discover_credit_card_value_object_rejects_20_digits_with_622126_prefix() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DiscoverCreditCardValueObject value <<<62212600000000000000>>> is not a valid Discover credit card number.',  # noqa: E501
    ):
        DiscoverCreditCardValueObject(value='62212600000000000000')


@mark.unit_testing
def test_discover_credit_card_value_object_accepts_16_and_19_digits_with_644_prefix() -> None:
    assert DiscoverCreditCardValueObject(value='6440000000000005').value == '6440000000000005'
    assert DiscoverCreditCardValueObject(value='6440000000000000002').value == '6440000000000000002'


@mark.unit_testing
def test_discover_credit_card_value_object_rejects_20_digits_with_644_prefix() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DiscoverCreditCardValueObject value <<<64400000000000000005>>> is not a valid Discover credit card number.',  # noqa: E501
    ):
        DiscoverCreditCardValueObject(value='64400000000000000005')


@mark.unit_testing
def test_discover_credit_card_value_object_accepts_16_and_19_digits_with_65_prefix() -> None:
    assert DiscoverCreditCardValueObject(value='6500000000000002').value == '6500000000000002'
    assert DiscoverCreditCardValueObject(value='6500000000000000003').value == '6500000000000000003'


@mark.unit_testing
def test_discover_credit_card_value_object_rejects_20_digits_with_65_prefix() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'DiscoverCreditCardValueObject value <<<65000000000000000002>>> is not a valid Discover credit card number.',  # noqa: E501
    ):
        DiscoverCreditCardValueObject(value='65000000000000000002')


@mark.unit_testing
def test_discover_credit_card_value_object_accepts_separators_with_65_prefix() -> None:
    raw_value = '6500-0000-0000-0002'

    assert DiscoverCreditCardValueObject.identification_regex().fullmatch(raw_value)
    assert DiscoverCreditCardValueObject(value=raw_value).value == '6500000000000002'


@mark.unit_testing
def test_discover_credit_card_value_object_accepts_generated_value() -> None:
    generated_value = DiscoverCreditCardMother.create()

    assert DiscoverCreditCardValueObject(value=generated_value).value == generated_value
