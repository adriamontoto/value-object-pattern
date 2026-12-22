from typing import Any

from object_mother_pattern import IntegerMother, StringMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.money import CurrencyCodeValueObject


@mark.unit_testing
def test_currency_code_value_object_normalizes_current_code() -> None:
    value = StringMother.create(value='eur')

    assert CurrencyCodeValueObject(value=value).value == 'EUR'


@mark.unit_testing
def test_currency_code_value_object_accepts_current_fund_code() -> None:
    value = StringMother.create(value='XAD')

    assert CurrencyCodeValueObject(value=value).value == value


@mark.unit_testing
def test_currency_code_value_object_rejects_historical_code() -> None:
    value = StringMother.create(value='BGN')

    with assert_raises(
        expected_exception=ValueError,
        match=r'CurrencyCodeValueObject value <<<BGN>>> is not a current ISO 4217 currency code.',
    ):
        CurrencyCodeValueObject(value=value)


@mark.unit_testing
def test_currency_code_value_object_rejects_unknown_code() -> None:
    value = StringMother.create(value='ABC')

    with assert_raises(
        expected_exception=ValueError,
        match=r'CurrencyCodeValueObject value <<<ABC>>> is not a current ISO 4217 currency code.',
    ):
        CurrencyCodeValueObject(value=value)


@mark.unit_testing
def test_currency_code_value_object_rejects_invalid_type() -> None:
    value: Any = IntegerMother.create(value=978)

    with assert_raises(
        expected_exception=TypeError,
        match=r'CurrencyCodeValueObject value <<<978>>> must be a string. Got <<<int>>> type.',
    ):
        CurrencyCodeValueObject(value=value)
