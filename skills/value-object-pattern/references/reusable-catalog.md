# Reusable Value Object Catalog

Use this file to select built-in validators before writing custom classes. Verify the installed package version when
working in a consuming project.

## Root Public API

```python
from value_object_pattern import (
    BaseModel,
    EnumerationValueObject,
    SecretValueObject,
    UnionValueObject,
    ValueObject,
    process,
    validation,
)
```

Compose non-generic `SecretValueObject` with any typed value-object base that requires display redaction. It works in either inheritance order while the other base retains typing, validation, processing, and raw primitive conversion.

```python
from value_object_pattern import SecretValueObject
from value_object_pattern.usables import BooleanValueObject, StringValueObject


class SecretString(SecretValueObject, StringValueObject):
    pass


class SecretBoolean(BooleanValueObject, SecretValueObject):
    pass
```

## Primitive Imports

Most primitive value objects are re-exported from `value_object_pattern.usables`.

```python
from value_object_pattern.usables import (
    Base16StringValueObject,
    Base32StringValueObject,
    Base36StringValueObject,
    Base56StringValueObject,
    Base58StringValueObject,
    Base64StringValueObject,
    HexadecimalStringValueObject,
    NumberValueObject,
)
```

Category-specific imports are also available:

```python
from value_object_pattern.usables.primitives.string import SnakeCaseStringValueObject
from value_object_pattern.usables.primitives.integer import EvenIntegerValueObject
```

## Primitive Value Objects

Strings:

| Value Object                                               | Rule                                                             |
| ---------------------------------------------------------- | ---------------------------------------------------------------- |
| `StringValueObject`                                        | Exact `str` values.                                              |
| `NotEmptyStringValueObject`                                | Rejects empty strings.                                           |
| `TrimmedStringValueObject`                                 | Rejects leading/trailing whitespace.                             |
| `HexadecimalStringValueObject` / `Base16StringValueObject` | Valid Base16 strings in either letter case.                      |
| `Base32StringValueObject`                                  | Canonical padded Base32 strings in either letter case.           |
| `Base36StringValueObject`                                  | Uppercase Base36 alphabet strings.                               |
| `Base56StringValueObject`                                  | Ambiguity-free Base56 alphabet strings.                          |
| `Base58StringValueObject`                                  | Bitcoin Base58 alphabet strings.                                 |
| `Base64StringValueObject`                                  | Canonical standard Base64 strings, including the empty encoding. |
| `AlphaStringValueObject`                                   | Alphabetic strings.                                              |
| `AlphanumericStringValueObject`                            | Alphabetic and numeric characters.                               |
| `DigitStringValueObject`                                   | Digit-only strings.                                              |
| `PrintableStringValueObject`                               | Printable strings.                                               |
| `LowercaseStringValueObject`                               | Lowercase strings.                                               |
| `UppercaseStringValueObject`                               | Uppercase strings.                                               |
| `SnakeCaseStringValueObject`                               | `snake_case` strings.                                            |
| `ScreamingSnakeCaseStringValueObject`                      | `SCREAMING_SNAKE_CASE` strings.                                  |
| `KebabCaseStringValueObject`                               | `kebab-case` strings.                                            |
| `CamelCaseStringValueObject`                               | `camelCase` strings.                                             |
| `PascalCaseStringValueObject`                              | `PascalCase` strings.                                            |

Numbers, booleans, bytes, and none:

| Value Object                       | Rule                                                               |
| ---------------------------------- | ------------------------------------------------------------------ |
| `IntegerValueObject`               | Exact `int` values.                                                |
| `PositiveIntegerValueObject`       | Integers greater than zero.                                        |
| `PositiveOrZeroIntegerValueObject` | Integers greater than or equal to zero.                            |
| `NegativeIntegerValueObject`       | Integers lower than zero.                                          |
| `NegativeOrZeroIntegerValueObject` | Integers lower than or equal to zero.                              |
| `EvenIntegerValueObject`           | Even integers.                                                     |
| `OddIntegerValueObject`            | Odd integers.                                                      |
| `FloatValueObject`                 | Exact `float` values.                                              |
| `NumberValueObject`                | Finite `int` or `float` input normalized to `float`.               |
| `PositiveNumberValueObject`        | Finite positive `int` or `float` input normalized to `float`.      |
| `PositiveOrZeroNumberValueObject`  | Finite non-negative `int` or `float` input normalized to `float`.  |
| `PositiveFloatValueObject`         | Floats greater than zero.                                          |
| `PositiveOrZeroFloatValueObject`   | Floats greater than or equal to zero.                              |
| `NegativeFloatValueObject`         | Floats lower than zero.                                            |
| `NegativeOrZeroFloatValueObject`   | Floats lower than or equal to zero.                                |
| `BooleanValueObject`               | Exact `bool` values.                                               |
| `TrueValueObject`                  | Only `True`.                                                       |
| `FalseValueObject`                 | Only `False`.                                                      |
| `BytesValueObject`                 | Exact `bytes` values.                                              |
| `NoneValueObject`                  | Only `None`.                                                       |
| `NotNoneValueObject`               | Rejects `None`.                                                    |

## Date And Time

```python
from value_object_pattern.usables.dates import (
    DateValueObject,
    DatetimeValueObject,
    DurationValueObject,
    NegativeDurationValueObject,
    NegativeOrZeroDurationValueObject,
    PositiveDurationValueObject,
    PositiveOrZeroDurationValueObject,
    StringDateValueObject,
    StringDatetimeValueObject,
    StringTimeValueObject,
    StringTimezoneValueObject,
    TimeValueObject,
    TimezoneValueObject,
)
```

| Value Object                        | Rule / Helpers                                                                                             |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `DateValueObject`                   | Exact `datetime.date`; helpers: `is_today`, `is_later_than`, `is_in_range`, `calculate_age`.               |
| `DatetimeValueObject`               | Exact `datetime.datetime`; helpers: `is_now`, `is_today`, `is_later_than`, `is_in_range`, `calculate_age`. |
| `DurationValueObject`               | Exact signed `datetime.timedelta` values; factories and helpers support seconds, minutes, hours, and days. |
| `NegativeDurationValueObject`       | Exact durations lower than zero.                                                                           |
| `NegativeOrZeroDurationValueObject` | Exact durations lower than or equal to zero.                                                               |
| `PositiveDurationValueObject`       | Exact durations greater than zero.                                                                         |
| `PositiveOrZeroDurationValueObject` | Exact durations greater than or equal to zero.                                                             |
| `StringDateValueObject`             | Trimmed ISO strings accepted by `date.fromisoformat`, normalized to calendar dates; same date helpers.     |
| `StringDatetimeValueObject`         | Supported trimmed ISO forms validated with `datetime.fromisoformat`, normalized to UTC; same helpers.    |
| `TimeValueObject`                   | Exact `datetime.time` values, including naive and timezone-aware times.                                    |
| `StringTimeValueObject`             | ISO time strings with hours `00`-`23`, normalized through `datetime.time.isoformat`.                       |
| `TimezoneValueObject`               | `tzinfo` objects.                                                                                          |
| `StringTimezoneValueObject`         | Timezone names as strings.                                                                                 |

Pass explicit `reference_date` or `reference_datetime` in tests.

ISO-only date parsing is a breaking change from earlier permissive releases: convert human-readable, ambiguous,
and incomplete inputs to complete ISO strings before construction. Date-only value objects reject strings with a
time component. `Z` and explicit offsets are supported for datetimes; naive datetimes retain local-time interpretation
before UTC normalization. Calendar-year helpers clamp February 29 anniversaries to February 28 in non-leap years.
Datetime separators are `T`, `t`, or a space; hours are 0 through 23, with fractions allowed only on seconds.
Arbitrary separators, fractional hours/minutes, and end-of-day `24:00` forms are rejected across supported versions.

## UUID Identifiers

```python
from value_object_pattern.usables.identifiers.uuid import StringUuidV4ValueObject, UuidV4ValueObject
```

| Family             | Value Objects                                                                                                                                                                               |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Any supported UUID | `UuidValueObject`, `StringUuidValueObject`                                                                                                                                                  |
| UUID objects       | `UuidV1ValueObject`, `UuidV3ValueObject`, `UuidV4ValueObject`, `UuidV5ValueObject`, `UuidV6ValueObject`, `UuidV7ValueObject`, `UuidV8ValueObject`                                           |
| UUID strings       | `StringUuidV1ValueObject`, `StringUuidV3ValueObject`, `StringUuidV4ValueObject`, `StringUuidV5ValueObject`, `StringUuidV6ValueObject`, `StringUuidV7ValueObject`, `StringUuidV8ValueObject` |

Use exact versioned classes when UUID version matters.

## ULID Identifiers

```python
from value_object_pattern.usables.identifiers import UlidValueObject
```

`UlidValueObject` validates the canonical 26-character Crockford Base32 representation, rejects values above the
128-bit maximum, and stores valid values in uppercase. It validates existing identifiers but does not generate them.

## World Identifiers

```python
from value_object_pattern.usables.identifiers.world import Iso3166Alpha2CodeValueObject, VinValueObject
```

| Value Object                    | Rule / Helpers                                                                      |
| ------------------------------- | ----------------------------------------------------------------------------------- |
| `Bcp47LanguageTagValueObject`      | BCP 47 tags backed by packaged IANA registry data; normalizes recommended casing.   |
| `CountryTldValueObject`            | Country top-level domains; conversion helpers to ISO and phone-code values.          |
| `Iso3166Alpha2CodeValueObject`     | ISO 3166 alpha-2; conversion helpers to alpha-3, numeric, phone code, and TLD.       |
| `Iso3166Alpha3CodeValueObject`     | ISO 3166 alpha-3; conversion helpers to alpha-2, numeric, phone code, and TLD.       |
| `Iso3166NumericCodeValueObject`    | ISO 3166 numeric code; conversion helpers to alpha-2, alpha-3, phone code, and TLD.  |
| `PhoneCodeValueObject`             | International phone calling code; conversion helpers to ISO and TLD values.          |
| `VinValueObject`                   | Vehicle identification numbers; stores uppercase.                                    |

These validators check syntax/catalog/checksum-style rules. They do not prove legal status or ownership.

## Spanish Identifiers

```python
from value_object_pattern.usables.identifiers.world.europe.spain import DniValueObject, NifValueObject
```

| Value Object              | Rule                                        |
| ------------------------- | ------------------------------------------- |
| `DniValueObject`          | Spanish DNI identifiers.                    |
| `NieValueObject`          | Spanish NIE identifiers.                    |
| `NifValueObject`          | Spanish NIF identifiers.                    |
| `NussValueObject`         | Spanish social security identifiers.        |
| `PassportValueObject`     | Spanish passport-like values.               |
| `PhoneNumberValueObject`  | Spanish phone number values.                |
| `VehiclePlateValueObject` | Any supported Spanish vehicle plate format. |

Specific Spanish vehicle plate validators are available from
`value_object_pattern.usables.identifiers.world.europe.spain.plates`, including ordinary, temporary, official, service,
diplomatic, international, historical, provincial, and ministry formats. Use `VehiclePlateValueObject` when any
supported format is acceptable.

| Family                              | Value Objects                                                                                                                                                                                                                                                                                                                                     |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ordinary plates                     | `OrdinaryVehiclePlateValueObject`, `OrdinaryTruckVehiclePlateValueObject`, `TwoWheelsVehiclePlateValueObject`                                                                                                                                                                                                                                     |
| Temporary plates                    | `TemporalCompanyNotRegisteredVehiclePlateValueObject`, `TemporalCompanyRegisteredVehiclePlateValueObject`, `TemporalPrivateIndividualVehiclePlateValueObject`                                                                                                                                                                                     |
| Official and service plates         | `CivilGuardVehiclePlateValueObject`, `NationalPoliceVehiclePlateValueObject`, `StateMotorPoolVehiclePlateValueObject`, `NavyVehiclePlateValueObject`, `ArmyVehiclePlateValueObject`, `AirForceVehiclePlateValueObject`                                                                                                                            |
| Diplomatic and international plates | `DiplomaticCorpsVehiclePlateValueObject`, `ConsularCorpsVehiclePlateValueObject`, `InternationalOrganizationVehiclePlateValueObject`                                                                                                                                                                                                              |
| Other supported formats             | `AdministrativeTechnicianVehiclePlateValueObject`, `CanariasPoliceVehiclePlateValueObject`, `CatalanPoliceVehiclePlateValueObject`, `EspecialVehiclePlateValueObject`, `HistoricalVehiclePlateValueObject`, `MinistryDevelopmentVehiclePlateValueObject`, `MinistryEnvironmentVehiclePlateValueObject`, `ProvincialSystemVehiclePlateValueObject` |

## Internet

```python
from value_object_pattern.usables.internet import (
    DomainOrLocalhostValueObject,
    DomainValueObject,
    EmailAddressValueObject,
    HttpMethodValueObject,
    HttpStatusCodeValueObject,
    IpAddressValueObject,
    IpNetworkValueObject,
    MediaTypeValueObject,
    PortValueObject,
    SemanticVersionValueObject,
)
from value_object_pattern.usables.internet.uri import HttpsUrlValueObject, UrlValueObject
```

URLs, hosts, and domains:

| Value Object                   | Rule                                                                     |
| ------------------------------ | ------------------------------------------------------------------------ |
| `UrlValueObject`               | Validates URL syntax and stores normalized URL form.                     |
| `HttpUrlValueObject`           | HTTP URLs only.                                                          |
| `HttpsUrlValueObject`          | HTTPS URLs only.                                                         |
| `HttpHttpsUrlValueObject`      | HTTP or HTTPS URLs.                                                      |
| `HostValueObject`              | Host values; helpers: `is_domain`, `is_ipv4_address`, `is_ipv6_address`. |
| `DomainOrLocalhostValueObject` | Domain values or `localhost`.                                            |
| `DomainValueObject`            | Domain labels and top-level domains.                                     |

Addresses, networks, and protocol values:

| Value Object             | Rule / Helpers                                                                                                                               |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `IpAddressValueObject`   | IPv4 or IPv6 address values; helpers: `is_ipv4_address`, `is_ipv6_address`.                                                                  |
| `IpNetworkValueObject`   | IPv4 or IPv6 network values; helpers: `is_ipv4_network`, `is_ipv6_network`.                                                                  |
| `Ipv4AddressValueObject` | IPv4 address values; helpers for reserved, private, global, multicast, unspecified, loopback, link-local, plus `UNSPECIFIED` and `LOOPBACK`. |
| `Ipv6AddressValueObject` | IPv6 address values; same address-category helpers and constants.                                                                            |
| `Ipv4NetworkValueObject` | IPv4 network values; helpers: `hosts`, `all_addresses`, `get_network`, `get_broadcast`, `get_mask`, `get_number_addresses`.                  |
| `Ipv6NetworkValueObject` | IPv6 network values; helpers: `hosts`, `all_addresses`, `get_network`, `get_mask`, `get_number_addresses`.                                   |
| `MacAddressValueObject`  | Supported MAC address formats; conversion helpers to raw, universal, Windows, Cisco, and space-separated formats.                            |
| `PortValueObject`           | Valid TCP/UDP port numbers.                                                                                                               |
| `MediaTypeValueObject`      | HTTP media types with optional parameters; normalizes type, subtype, and parameter names; exposes parsed properties and common named constructors. |
| `HttpMethodValueObject`     | Supported case-sensitive HTTP method names; named constructors such as `GET()`, `POST()`, and `QUERY()`.                                 |
| `HttpStatusCodeValueObject` | Integer HTTP response status codes from `100` through `599`; known codes have named constructors and `reason_phrase`.                    |

Semantic versions:

`SemanticVersionValueObject` is exported from `value_object_pattern.usables.internet`. It preserves the input string
and requires non-negative ASCII integer components without leading zeros. It rejects version prefixes, pre-release
identifiers, build metadata, and surrounding whitespace.

```python
from value_object_pattern.usables.internet import SemanticVersionValueObject

version = SemanticVersionValueObject(value='1.2.3')
assert (version.major, version.minor, version.patch) == (1, 2, 3)
assert version.increase_patch().value == '1.2.4'
assert version.increase_minor().value == '1.3.0'
assert version.increase_major().value == '2.0.0'
assert version.value == '1.2.3'
```

Each increment returns a new instance of the same concrete subclass, preserving `title` and `parameter` and rerunning
validation. Increasing minor resets patch to zero; increasing major resets minor and patch to zero. Override
`_raise_value_is_not_semantic_version(value)` to customize format errors.

Keys, slugs, and metadata:

| Value Object                | Rule                                                              |
| --------------------------- | ----------------------------------------------------------------- |
| `SnakeCaseKeyValueObject`   | Snake-case key strings.                                           |
| `KebabCaseKeyValueObject`   | Kebab-case key strings.                                           |
| `SlugValueObject`           | Slug strings.                                                     |
| `EmailAddressValueObject`   | Email address strings; stores lowercase.                          |
| `AwsCloudRegionValueObject` | AWS cloud region identifiers from the package catalog.            |
| `UserAgentValueObject`      | User-agent strings.                                               |
| `ImeiValueObject`           | IMEI values under `value_object_pattern.usables.internet.mobile`. |

MAC format-specific classes live under `value_object_pattern.usables.internet.mac_addresses`.

| Value Object                     | Format                                         |
| -------------------------------- | ---------------------------------------------- |
| `RawMacAddressValueObject`       | 12 hex digits, such as `D5B9EB4DC276`.         |
| `UniversalMacAddressValueObject` | Colon-separated, such as `D5:B9:EB:4D:C2:76`.  |
| `WindowsMacAddressValueObject`   | Hyphen-separated, such as `D5-B9-EB-4D-C2-76`. |
| `CiscoMacAddressValueObject`     | Dot-separated quads, such as `D5B9.EB4D.C276`. |
| `SpaceMacAddressValueObject`     | Space-separated, such as `D5 B9 EB 4D C2 76`.  |

## Money

```python
from value_object_pattern.usables.money import CreditCardValueObject, CurrencyCodeValueObject, IbanValueObject
from value_object_pattern.usables.money.credit_cards import VisaCreditCardValueObject
```

| Value Object                      | Rule                                                          |
| --------------------------------- | ------------------------------------------------------------- |
| `IbanValueObject`                 | IBAN format, MOD-97 checksum, and Spanish CCC control digits. |
| `CurrencyCodeValueObject`         | Currency and fund codes in the packaged ISO 4217 List One catalog; stores uppercase. |
| `CreditCardValueObject`           | Any supported credit-card brand format.                       |
| `VisaCreditCardValueObject`       | Visa shape and Luhn checksum.                                 |
| `MastercardCreditCardValueObject` | Mastercard shape and Luhn checksum.                           |
| `AmexCreditCardValueObject`       | American Express shape and Luhn checksum.                     |
| `DiscoverCreditCardValueObject`   | Discover shape and Luhn checksum.                             |

`validate_luhn_checksum(value=...)` from `value_object_pattern.usables.utils` returns whether a digit string passes the
Luhn checksum; the credit-card value objects use it. It raises `ValueError` on non-digit characters and returns `True`
for an empty string, so validate a non-empty digit string first.

Never treat payment-shaped validation as authorization, ownership proof, or permission to store sensitive payment data.
