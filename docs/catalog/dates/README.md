# Date And Time Value Objects

Date and time value objects validate Python date/time objects and common string representations. They are useful at API and persistence boundaries where plain strings should be normalized into explicit domain types.

## Imports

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

## Catalog

| Value Object                        | Rule                                                                                                      |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `DateValueObject`                   | Accepts exact `datetime.date` values and exposes date comparison helpers.                                 |
| `DatetimeValueObject`               | Accepts exact `datetime.datetime` values and exposes datetime comparison helpers.                         |
| `UtcDatetimeValueObject`            | Requires a timezone-aware `datetime.datetime` and stores it in UTC.                                       |
| `DurationValueObject`               | Accepts signed `datetime.timedelta` values; factories and helpers support seconds, minutes, hours, and days. |
| `NegativeDurationValueObject`       | Accepts durations lower than zero.                                                                        |
| `NegativeOrZeroDurationValueObject` | Accepts durations lower than or equal to zero.                                                            |
| `PositiveDurationValueObject`       | Accepts durations greater than zero.                                                                      |
| `PositiveOrZeroDurationValueObject` | Accepts durations greater than or equal to zero.                                                          |
| `StringDateValueObject`             | Accepts ISO dates parsed by `datetime.date.fromisoformat` and stores normalized calendar dates.           |
| `StringDatetimeValueObject`         | Accepts the ISO forms below, validates them with `datetime.datetime.fromisoformat`, and stores UTC.       |
| `TimeValueObject`                   | Accepts exact `datetime.time` values, including naive and timezone-aware times.                            |
| `StringTimeValueObject`             | Accepts `time.fromisoformat` strings with hours `00`-`23` and stores normalized ISO time.                 |
| `TimezoneValueObject`               | Accepts timezone objects.                                                                                 |
| `StringTimezoneValueObject`         | Accepts timezone names as strings.                                                                        |
| `CronExpressionValueObject`         | Accepts five-field cron expressions as strings.                                                           |

## ISO String Inputs

Date and datetime strings use the Python standard-library ISO parsers. Inputs must already be trimmed, and invalid dates retain the value objects' existing validation errors.

```python
from value_object_pattern.usables.dates import StringDateValueObject, StringDatetimeValueObject

assert StringDateValueObject(value='20000520').value == '2000-05-20'
assert StringDateValueObject(value='2000-W20-6').value == '2000-05-20'
assert StringDatetimeValueObject(value='2000-05-20T08:30:00Z').value == '2000-05-20T08:30:00+00:00'
assert StringDatetimeValueObject(value='2000-05-20T08:30:00+02:00').value == '2000-05-20T06:30:00+00:00'
```

Naive ISO datetimes keep the existing local-time interpretation when converted to UTC. Include `Z` or an explicit offset when the result must be independent of the machine's local timezone.

Datetimes accept calendar or ISO week dates, optionally followed by a time separated by `T`, `t`, or a space. Times support hours, hours and minutes, or hours/minutes/seconds, with consistent colon-separated or compact notation. Fractions are accepted on seconds, and UTC `Z` or signed numeric offsets are supported. Fractional hours/minutes, arbitrary separator characters, and end-of-day `24:00` forms are rejected consistently across supported Python versions.

### Migrating From Permissive Parsing

ISO-only parsing is a breaking input-format change for the next major release. Human-readable inputs such as `May 20, 2000`, ambiguous slash-separated dates, and partial dates such as `2000-05` are rejected. Convert them to a complete ISO representation before construction; for example, replace `May 20, 2000` with `2000-05-20`.

`StringDateValueObject` also rejects datetime strings instead of discarding their time component. Use `StringDatetimeValueObject` when the input includes a time.

### Calendar Years

`calculate_age()` counts completed calendar years and preserves the time of day for datetime values. A February 29 anniversary falls on February 28 in a non-leap year and on February 29 in a leap year. Calendar calculations use internal standard-library helpers and do not require `python-dateutil`.

## Helpers

`DurationValueObject` and its four sign variants provide keyword-only factories: `from_seconds(seconds=...)`, `from_minutes(minutes=...)`, `from_hours(hours=...)`, and `from_days(days=...)`. Each takes an integer, accepts optional `title` and `parameter`, and runs the class validation, so `PositiveDurationValueObject.from_seconds(seconds=0)` raises `ValueError`. `to_seconds()`, `to_minutes()`, `to_hours()`, and `to_days()` return the duration as a `float`; for example, `DurationValueObject.from_hours(hours=36).to_days()` returns `1.5`.

`DateValueObject` and `StringDateValueObject` provide `is_today(reference_date=...)`, which returns whether the stored date equals `reference_date`, and `is_in_range(start_date=..., end_date=...)`, which returns whether the stored date lies between both dates, inclusive. `DatetimeValueObject` and `StringDatetimeValueObject` provide `is_now(reference_datetime=...)`, which returns whether the stored datetime equals `reference_datetime`, `is_today(reference_datetime=...)`, which compares only the calendar date, and `is_in_range(start_datetime=..., end_datetime=...)`, inclusive. `is_in_range` raises `ValueError` when the start is later than the end, and every helper raises `TypeError` for an argument of the wrong type.

`StringDatetimeValueObject.STRING_DATETIME_ISO_DATETIME_PATTERN` is the regular expression, as a string, that defines the accepted ISO datetime forms before `datetime.fromisoformat` parses them.

`UtcDatetimeValueObject` rejects a datetime without a UTC offset with `ValueError` and stores the same instant in UTC. Override `_raise_value_is_not_timezone_aware(value)` for a custom error. It inherits every `DatetimeValueObject` helper. Pass UTC references to `is_today()` and `calculate_age()`, because they compare calendar dates.

```python
from datetime import datetime, timedelta, timezone

from value_object_pattern.usables.dates import UtcDatetimeValueObject

created_datetime = UtcDatetimeValueObject(
    value=datetime(year=2000, month=5, day=20, hour=8, tzinfo=timezone(offset=timedelta(hours=2))),
)

assert created_datetime.value.isoformat() == '2000-05-20T06:00:00+00:00'
```

## Cron Expressions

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

## Example

```python
from datetime import date, time

from value_object_pattern.usables.dates import (
    DateValueObject,
    PositiveDurationValueObject,
    StringTimeValueObject,
    TimeValueObject,
)

birthday = DateValueObject(value=date(year=1990, month=5, day=1))

assert birthday.is_later_than(reference_date=date(year=1980, month=1, day=1))

timeout = PositiveDurationValueObject.from_minutes(minutes=5)
assert timeout.to_seconds() == 300.0

meeting_time = TimeValueObject(value=time(hour=14, minute=30))
text_time = StringTimeValueObject(value="14:30")

assert meeting_time.value == time(hour=14, minute=30)
assert text_time.value == "14:30:00"
```

## Guidance

- Use object-backed date/time value objects inside domain models.
- Use string-backed date/time value objects at text-oriented boundaries.
- Use a sign-constrained duration for domain values such as positive timeouts; use `DurationValueObject` when signed differences are valid and `TimeValueObject` for a time of day.
- Pass explicit reference dates in tests instead of relying on the current date.
- Keep timezone validation separate from business scheduling rules such as working days or service windows.
