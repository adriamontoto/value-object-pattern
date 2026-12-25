from re import escape

from object_mother_pattern.mothers.money import MastercardCreditCardMother, VisaCreditCardMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.money.credit_cards import (
    MastercardCreditCardValueObject,
)


@mark.unit_testing
def test_mastercard_credit_card_value_object_happy_path() -> None:
    raw_value = '5555-5555-5555-4444'
    expected_value = '5555555555554444'

    card = MastercardCreditCardValueObject(value=raw_value)

    assert type(card.value) is str
    assert card.value == expected_value
    assert MastercardCreditCardValueObject.identification_regex().fullmatch(raw_value)
    assert MastercardCreditCardValueObject.validation_regex().fullmatch(expected_value)


@mark.unit_testing
def test_mastercard_credit_card_value_object_invalid_value() -> None:
    value = VisaCreditCardMother.create()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(
            f'MastercardCreditCardValueObject value <<<{value}>>> is not a valid Mastercard credit card number.'
        ),
    ):
        MastercardCreditCardValueObject(value=value)


@mark.unit_testing
def test_mastercard_credit_card_value_object_invalid_luhn_checksum() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'MastercardCreditCardValueObject value <<<5555555555554445>>> is not a valid Mastercard credit card number.',  # noqa: E501
    ):
        MastercardCreditCardValueObject(value='5555555555554445')


@mark.unit_testing
def test_mastercard_credit_card_value_object_invalid_processed_value() -> None:
    card = MastercardCreditCardValueObject(value='5555-5555-5555-4444')

    with assert_raises(
        expected_exception=ValueError,
        match=r'MastercardCreditCardValueObject value <<<5555555555554444>>> is not a valid Mastercard credit card number.',  # noqa: E501
    ):
        card._ensure_value_follows_validation_regex(value='5555555555554444', processed_value='INVALID')


@mark.unit_testing
def test_mastercard_credit_card_value_object_accepts_generated_value() -> None:
    generated_value = MastercardCreditCardMother.create()

    assert MastercardCreditCardValueObject(value=generated_value).value == generated_value
