# Reusable Value Object Catalog

Use this file to select built-in validators before writing custom classes. Verify the installed package version when working in a consuming project.

## Root Public API

```python
from value_object_pattern import (
    BaseModel,
    EnumerationValueObject,
    FallbackValueObject,
    LengthValueObject,
    RangeValueObject,
    SecretValueObject,
    UnionValueObject,
    ValueObject,
    process,
    validation,
)
```

Compose `FallbackValueObject[F]` with any typed value-object base and override `_on_invalid_value()` to choose what the constructor returns for an invalid value. `F` is what it can return besides an instance of the class, such as `None`. See `core-api.md` for its rules.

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
| `MultilinePrintableStringValueObject`                      | Printable strings with line breaks, for several lines.           |
| `LowercaseStringValueObject`                               | Lowercase strings.                                               |
| `UppercaseStringValueObject`                               | Uppercase strings.                                               |
| `SnakeCaseStringValueObject`                               | `snake_case` strings.                                            |
| `ScreamingSnakeCaseStringValueObject`                      | `SCREAMING_SNAKE_CASE` strings.                                  |
| `KebabCaseStringValueObject`                               | `kebab-case` strings.                                            |
| `CamelCaseStringValueObject`                               | `camelCase` strings.                                             |
| `PascalCaseStringValueObject`                              | `PascalCase` strings.                                            |
| `StringRegexValueObject`                                   | Valid regular expressions, with matching helpers.                |

`StringRegexValueObject` accepts any non-empty expression that `re.compile` accepts and keeps the original string, including surrounding whitespace. Write flags inside the expression, such as `(?i)abc`. The instance compiles the expression once and reuses it. Every method takes keyword-only arguments and raises `TypeError` for an argument that is not a string.

| Member                                | Result                                                                                        |
| ------------------------------------- | --------------------------------------------------------------------------------------------- |
| `matches(text=...)`                   | Whether the whole text matches.                                                               |
| `is_found_in(text=...)`               | Whether the expression matches anywhere in the text.                                          |
| `find_first(text=...)`                | First matched text, or `None`.                                                                |
| `find_all(text=...)`                  | Tuple with every complete matched text, also when the expression has groups.                  |
| `extract(text=...)`                   | Dictionary with the named groups of the first match, or `None` without a match.               |
| `replace(text=..., replacement=...)`  | Text with every match replaced; the template supports `\1` and `\g<name>`.                    |
| `split(text=...)`                     | Tuple with the text split at each match, including captured groups.                           |
| `pattern`                             | Compiled `re.Pattern[str]`, for operations without a dedicated method.                        |

```python
from value_object_pattern.usables import StringRegexValueObject

regex = StringRegexValueObject(value=r'(?P<name>[a-z]+)-(?P<number>[0-9]+)')

assert regex.matches(text='order-42')
assert regex.find_all(text='order-42, item-7') == ('order-42', 'item-7')
assert regex.extract(text='order-42') == {'name': 'order', 'number': '42'}
assert regex.replace(text='order-42', replacement=r'\g<number>') == '42'
```

An invalid replacement template raises `ValueError`. Override `_raise_value_is_not_regex(value)`, `_raise_argument_is_not_string(argument, parameter)`, or `_raise_replacement_is_not_valid(replacement)` for custom errors. A valid expression can still take very long on some texts, so this class does not make expressions from untrusted sources safe to run.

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
    CronExpressionValueObject,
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
    UtcDatetimeValueObject,
)
```

| Value Object                        | Rule / Helpers                                                                                             |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `DateValueObject`                   | Exact `datetime.date`; helpers: `is_today`, `is_later_than`, `is_in_range`, `calculate_age`.               |
| `DatetimeValueObject`               | Exact `datetime.datetime`; helpers: `is_now`, `is_today`, `is_later_than`, `is_in_range`, `calculate_age`. |
| `UtcDatetimeValueObject`            | Timezone-aware `datetime.datetime` stored in UTC; same helpers as `DatetimeValueObject`.                   |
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
| `CronExpressionValueObject`         | Five-field cron expressions; exposes the selected numbers and `matches`.                                   |

Pass explicit `reference_date` or `reference_datetime` in tests.

ISO-only date parsing is a breaking change from earlier permissive releases: convert human-readable, ambiguous, and incomplete inputs to complete ISO strings before construction. Date-only value objects reject strings with a time component. `Z` and explicit offsets are supported for datetimes; naive datetimes retain local-time interpretation before UTC normalization. Calendar-year helpers clamp February 29 anniversaries to February 28 in non-leap years. Datetime separators are `T`, `t`, or a space; hours are 0 through 23, with fractions allowed only on seconds. Arbitrary separators, fractional hours/minutes, and end-of-day `24:00` forms are rejected across supported versions.

### Date, datetime, and duration helpers

`DurationValueObject` and its four sign variants provide keyword-only factories: `from_seconds(seconds=...)`, `from_minutes(minutes=...)`, `from_hours(hours=...)`, and `from_days(days=...)`. Each takes an integer, accepts optional `title` and `parameter`, and runs the class validation, so `PositiveDurationValueObject.from_seconds(seconds=0)` raises `ValueError`. `to_seconds()`, `to_minutes()`, `to_hours()`, and `to_days()` return the duration as a `float`; for example, `DurationValueObject.from_hours(hours=36).to_days()` returns `1.5`.

`UtcDatetimeValueObject` rejects a datetime without a UTC offset with `ValueError` and stores the same instant in UTC. Override `_raise_value_is_not_timezone_aware(value)` for a custom error. It inherits every `DatetimeValueObject` helper. Pass UTC references to `is_today()` and `calculate_age()`, because they compare calendar dates.

`DateValueObject` and `StringDateValueObject` provide `is_today(reference_date=...)`, which returns whether the stored date equals `reference_date`, and `is_in_range(start_date=..., end_date=...)`, which returns whether the stored date lies between both dates, inclusive. `DatetimeValueObject` and `StringDatetimeValueObject` provide `is_now(reference_datetime=...)`, which returns whether the stored datetime equals `reference_datetime`, `is_today(reference_datetime=...)`, which compares only the calendar date, and `is_in_range(start_datetime=..., end_datetime=...)`, inclusive. `is_in_range` raises `ValueError` when the start is later than the end, and every helper raises `TypeError` for an argument of the wrong type.

`StringDatetimeValueObject.STRING_DATETIME_ISO_DATETIME_PATTERN` is the regular expression, as a string, that defines the accepted ISO datetime forms before `datetime.fromisoformat` parses them.

### Cron expressions

`CronExpressionValueObject` accepts five fields separated by spaces or tabs: minute (0-59), hour (0-23), day of month (1-31), month (1-12 or `JAN`-`DEC`), and day of week (0-7 or `SUN`-`SAT`, where 0 and 7 are Sunday). Each field accepts `*`, numbers, ranges, comma-separated lists, and steps after `*` or a range. Names are case-insensitive. A step must lie between 1 and the highest number of its field, so `*/90` is rejected for minutes. A step after a single number, such as `5/15`, a range that ends before it starts, macros such as `@daily`, a seconds field, and the `?`, `L`, `W`, and `#` symbols are rejected. The expression is stored in a standard format: one space between fields, numbers instead of names, no leading zeros, no steps of 1, and 0 for a single Sunday. For example, `00  9 * * MON-FRI` is stored as `0 9 * * 1-5`, and both are equal. Lists and ranges are not expanded or reordered, so `1-5` and `1,2,3,4,5` are not equal; compare properties such as `days_of_week` instead.

`minutes`, `hours`, `days_of_month`, `months`, and `days_of_week` return sorted tuples with the selected numbers; Sunday is always 0. The instance parses the expression once and reuses the result. `matches(reference_datetime=...)` returns whether the expression fires in that minute. It ignores seconds and uses the clock time of the datetime without timezone conversion. When both day fields are restricted, one matching day field is enough; when either starts with `*`, both must match. Only syntax and ranges are validated, so `0 0 30 2 *` is accepted although it never fires. Override `_raise_value_is_not_cron_expression(value)` or `_raise_reference_datetime_is_not_datetime(reference_datetime)` for custom errors.

```python
from datetime import datetime

from value_object_pattern.usables.dates import CronExpressionValueObject

cron = CronExpressionValueObject(value='*/15 9-17 * * MON-FRI')

assert cron.value == '*/15 9-17 * * 1-5'
assert cron.minutes == (0, 15, 30, 45)
assert cron.days_of_week == (1, 2, 3, 4, 5)
assert cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=9, minute=30))
```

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

`UlidValueObject` validates the canonical 26-character Crockford Base32 representation, rejects values above the 128-bit maximum, and stores valid values in uppercase. It validates existing identifiers but does not generate them.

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

Country identifiers convert between each other. Each method returns a value object of the target type:

| Value object | Conversion methods |
| ------------ | ------------------ |
| `Iso3166Alpha2CodeValueObject` | `to_alpha3()`, `to_numeric()`, `to_phone_code()`, `to_tld()` |
| `Iso3166Alpha3CodeValueObject` | `to_alpha2()`, `to_numeric()`, `to_phone_code()`, `to_tld()` |
| `Iso3166NumericCodeValueObject` | `to_alpha2_code()`, `to_alpha3_code()`, `to_phone_code()`, `to_tld()` |
| `CountryTldValueObject` | `to_alpha2()`, `to_alpha3()`, `to_numeric()`, `to_phone_code()` |
| `PhoneCodeValueObject` | `to_alpha2()`, `to_alpha3()`, `to_numeric()`, `to_tld()` |

For example, `Iso3166Alpha2CodeValueObject(value='ES').to_alpha3()` returns `Iso3166Alpha3CodeValueObject(value='ESP')`, and `to_tld()` returns `CountryTldValueObject(value='es')`.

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

Specific Spanish vehicle plate validators are available from `value_object_pattern.usables.identifiers.world.europe.spain.plates`, including ordinary, temporary, official, service, diplomatic, international, historical, provincial, and ministry formats. Use `VehiclePlateValueObject` when any supported format is acceptable.

| Family                              | Value Objects                                                                                                                                                                                                                                                                                                                                     |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ordinary plates                     | `OrdinaryVehiclePlateValueObject`, `OrdinaryTruckVehiclePlateValueObject`, `TwoWheelsVehiclePlateValueObject`                                                                                                                                                                                                                                     |
| Temporary plates                    | `TemporalCompanyNotRegisteredVehiclePlateValueObject`, `TemporalCompanyRegisteredVehiclePlateValueObject`, `TemporalPrivateIndividualVehiclePlateValueObject`                                                                                                                                                                                     |
| Official and service plates         | `CivilGuardVehiclePlateValueObject`, `NationalPoliceVehiclePlateValueObject`, `StateMotorPoolVehiclePlateValueObject`, `NavyVehiclePlateValueObject`, `ArmyVehiclePlateValueObject`, `AirForceVehiclePlateValueObject`                                                                                                                            |
| Diplomatic and international plates | `DiplomaticCorpsVehiclePlateValueObject`, `ConsularCorpsVehiclePlateValueObject`, `InternationalOrganizationVehiclePlateValueObject`                                                                                                                                                                                                              |
| Other supported formats             | `AdministrativeTechnicianVehiclePlateValueObject`, `CanariasPoliceVehiclePlateValueObject`, `CatalanPoliceVehiclePlateValueObject`, `EspecialVehiclePlateValueObject`, `HistoricalVehiclePlateValueObject`, `MinistryDevelopmentVehiclePlateValueObject`, `MinistryEnvironmentVehiclePlateValueObject`, `ProvincialSystemVehiclePlateValueObject` |

`PhoneNumberValueObject` stores the number as `34 600000000` and its `phone_code` property returns the country code as a `PhoneCodeValueObject`, for example `PhoneCodeValueObject(value='34')`.

Spanish identifiers, vehicle plates, credit cards, `IbanValueObject`, `ImeiValueObject`, `VinValueObject`, and the format-specific MAC classes provide two class methods that return compiled regular expressions: `validation_regex()` matches a complete normalized value, and `identification_regex()` finds the value inside free text, allowing separators such as spaces or hyphens. For example, `DniValueObject.validation_regex()` returns `re.compile('[0-9]{8}[TRWAGMYFPDXBNJZSQVHLCKE]')`.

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

`SemanticVersionValueObject` is exported from `value_object_pattern.usables.internet`. It preserves the input string and requires non-negative ASCII integer components without leading zeros. It rejects version prefixes, pre-release identifiers, build metadata, and surrounding whitespace.

```python
from value_object_pattern.usables.internet import SemanticVersionValueObject

version = SemanticVersionValueObject(value='1.2.3')
assert (version.major, version.minor, version.patch) == (1, 2, 3)
assert version.increase_patch().value == '1.2.4'
assert version.increase_minor().value == '1.3.0'
assert version.increase_major().value == '2.0.0'
assert version.value == '1.2.3'
```

Each increment returns a new instance of the same concrete subclass, preserving `title` and `parameter` and rerunning validation. Increasing minor resets patch to zero; increasing major resets minor and patch to zero. Override `_raise_value_is_not_semantic_version(value)` to customize format errors.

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

### Internet helpers and named constructors

`UrlValueObject`, `HttpUrlValueObject`, `HttpsUrlValueObject`, and `HttpHttpsUrlValueObject` expose the parsed parts of the stored URL through the `scheme`, `netloc`, `path`, `query`, and `fragment` properties. For `https://example.com:8080/a?x=1#top`, they return `https`, `example.com:8080`, `/a`, `x=1`, and `top`. A missing part returns `None`.

Address and network constants are named constructors that take no arguments:

| Value object | Named constructors |
| ------------ | ------------------ |
| `Ipv4AddressValueObject` | `UNSPECIFIED()` (`0.0.0.0`), `LOOPBACK()` (`127.0.0.1`), `BROADCAST()` (`255.255.255.255`) |
| `Ipv6AddressValueObject` | `UNSPECIFIED()` (`::`), `LOOPBACK()` (`::1`) |
| `MacAddressValueObject` | `NULL()` (`000000000000`), `BROADCAST()` (`FFFFFFFFFFFF`) |

`Ipv4AddressValueObject` and `Ipv6AddressValueObject` provide `is_reserved()`, `is_private()`, `is_global()`, `is_multicast()`, `is_unspecified()`, `is_loopback()`, and `is_link_local()`. Each returns a `bool` with the meaning of the matching `ipaddress` property.

`Ipv4NetworkValueObject` provides `get_network()` and `get_broadcast()`, which return an `Ipv4AddressValueObject`, `get_mask()`, which returns the prefix length as an `int`, `get_number_addresses()`, which returns an `int`, and `hosts()` and `all_addresses()`, which yield `Ipv4AddressValueObject` instances. `hosts()` skips the network and broadcast addresses; `all_addresses()` includes them. `Ipv6NetworkValueObject` provides the same methods except `get_broadcast()`, and yields `Ipv6AddressValueObject` instances.

`IpAddressValueObject` provides `is_ipv4_address()` and `is_ipv6_address()`. `IpNetworkValueObject` provides `is_ipv4_network()` and `is_ipv6_network()`. `HostValueObject` provides `is_domain()`, `is_ipv4_address()`, and `is_ipv6_address()`. Each returns a `bool`.

`MacAddressValueObject` and every format-specific MAC class provide `to_raw()`, `to_universal()`, `to_windows()`, `to_cisco()`, and `to_space()`, which return the address as a string in that format.

`PortValueObject` named constructors take no arguments and return the port shown in parentheses: `FTP_DATA` (20), `FTP_CONTROL` (21), `SSH` (22), `TELNET` (23), `SMTP` (25), `DNS` (53), `DHCP_SERVER` (67), `DHCP_CLIENT` (68), `HTTP` (80), `POP3` (110), `NTP` (123), `IMAP` (143), `SNMP_MONITOR` (161), `SNMP_TRAP` (162), `LDAP` (389), `HTTPS` (443), `DoH` (443), `SMTPS` (465), `DoT` (853), `IMAPS` (993), `POP3S` (995), `OPENVPN` (1194), `MICROSOFT_SQL_SERVER` (1433), `ORACLE` (1521), `MYSQL` (3306), `MARIADB` (3306), `RDP` (3389), `POSTGRESQL` (5432), `REDIS` (6379), `MINECRAFT` (25565), `MONGODB` (27017), `WIREGUARD` (51820).

`PortValueObject.system_ports()` returns `(0, 1023)`, `PortValueObject.user_ports()` returns `(1024, 49151)`, and `PortValueObject.ephemeral_ports()` returns `(1024, 65535)`, the range RFC 6056 recommends. Each returns a tuple of two `PortValueObject` instances: the first and last port of the range.

`HttpMethodValueObject` named constructors: `CONNECT()`, `DELETE()`, `GET()`, `HEAD()`, `OPTIONS()`, `PATCH()`, `POST()`, `PUT()`, `QUERY()`, `TRACE()`.

`HttpStatusCodeValueObject` named constructors:

| Class | Named constructors |
| ----- | ------------------ |
| Informational (1xx) | `CONTINUE` (100), `SWITCHING_PROTOCOLS` (101), `PROCESSING` (102), `EARLY_HINTS` (103), `UPLOAD_RESUMPTION_SUPPORTED` (104) |
| Success (2xx) | `OK` (200), `CREATED` (201), `ACCEPTED` (202), `NON_AUTHORITATIVE_INFORMATION` (203), `NO_CONTENT` (204), `RESET_CONTENT` (205), `PARTIAL_CONTENT` (206), `MULTI_STATUS` (207), `ALREADY_REPORTED` (208), `IM_USED` (226) |
| Redirection (3xx) | `MULTIPLE_CHOICES` (300), `MOVED_PERMANENTLY` (301), `FOUND` (302), `SEE_OTHER` (303), `NOT_MODIFIED` (304), `USE_PROXY` (305), `UNUSED` (306), `TEMPORARY_REDIRECT` (307), `PERMANENT_REDIRECT` (308) |
| Client error (4xx) | `BAD_REQUEST` (400), `UNAUTHORIZED` (401), `PAYMENT_REQUIRED` (402), `FORBIDDEN` (403), `NOT_FOUND` (404), `METHOD_NOT_ALLOWED` (405), `NOT_ACCEPTABLE` (406), `PROXY_AUTHENTICATION_REQUIRED` (407), `REQUEST_TIMEOUT` (408), `CONFLICT` (409), `GONE` (410), `LENGTH_REQUIRED` (411), `PRECONDITION_FAILED` (412), `CONTENT_TOO_LARGE` (413), `URI_TOO_LONG` (414), `UNSUPPORTED_MEDIA_TYPE` (415), `RANGE_NOT_SATISFIABLE` (416), `EXPECTATION_FAILED` (417), `IM_A_TEAPOT` (418), `MISDIRECTED_REQUEST` (421), `UNPROCESSABLE_CONTENT` (422), `LOCKED` (423), `FAILED_DEPENDENCY` (424), `TOO_EARLY` (425), `UPGRADE_REQUIRED` (426), `PRECONDITION_REQUIRED` (428), `TOO_MANY_REQUESTS` (429), `REQUEST_HEADER_FIELDS_TOO_LARGE` (431), `UNAVAILABLE_FOR_LEGAL_REASONS` (451) |
| Server error (5xx) | `INTERNAL_SERVER_ERROR` (500), `NOT_IMPLEMENTED` (501), `BAD_GATEWAY` (502), `SERVICE_UNAVAILABLE` (503), `GATEWAY_TIMEOUT` (504), `HTTP_VERSION_NOT_SUPPORTED` (505), `VARIANT_ALSO_NEGOTIATES` (506), `INSUFFICIENT_STORAGE` (507), `LOOP_DETECTED` (508), `NOT_EXTENDED` (510), `NETWORK_AUTHENTICATION_REQUIRED` (511) |

`MediaTypeValueObject` named constructors:

| Named constructor | Value |
| ----------------- | ----- |
| `APPLICATION_OCTET_STREAM()` | `application/octet-stream` |
| `APPLICATION_PDF()` | `application/pdf` |
| `APPLICATION_XML()` | `application/xml` |
| `APPLICATION_ZIP()` | `application/zip` |
| `AUDIO_MPEG()` | `audio/mpeg` |
| `FORM_URLENCODED()` | `application/x-www-form-urlencoded` |
| `IMAGE_GIF()` | `image/gif` |
| `IMAGE_JPEG()` | `image/jpeg` |
| `IMAGE_PNG()` | `image/png` |
| `IMAGE_SVG_XML()` | `image/svg+xml` |
| `MULTIPART_FORM_DATA()` | `multipart/form-data` |
| `JSON()` | `application/json` |
| `TEXT_CSS()` | `text/css` |
| `TEXT_HTML()` | `text/html` |
| `TEXT_JAVASCRIPT()` | `text/javascript` |
| `TEXT_PLAIN()` | `text/plain` |
| `VIDEO_MP4()` | `video/mp4` |

The `top_level_type`, `subtype`, and `parameters` properties return the parsed parts of the stored media type.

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

`validate_luhn_checksum(value=...)` from `value_object_pattern.usables.utils` returns whether a digit string passes the Luhn checksum; the credit-card value objects use it. It raises `ValueError` on non-digit characters and returns `True` for an empty string, so validate a non-empty digit string first.

Never treat payment-shaped validation as authorization, ownership proof, or permission to store sensitive payment data.
