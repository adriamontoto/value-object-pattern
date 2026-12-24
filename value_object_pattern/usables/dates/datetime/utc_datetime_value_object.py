"""
UtcDatetimeValueObject value object.
"""

from datetime import UTC, datetime
from typing import NoReturn

from value_object_pattern.decorators import process, validation

from .datetime_value_object import DatetimeValueObject


class UtcDatetimeValueObject(DatetimeValueObject):
    """
    UtcDatetimeValueObject value object ensures the provided value is a timezone-aware datetime and stores it in UTC.

    Example:
    ```python
    from datetime import datetime, timedelta, timezone

    from value_object_pattern.usables.dates import UtcDatetimeValueObject

    madrid = timezone(offset=timedelta(hours=2))
    datetime_ = UtcDatetimeValueObject(value=datetime(year=2000, month=5, day=20, hour=8, tzinfo=madrid))

    print(repr(datetime_))
    # >>> UtcDatetimeValueObject(value=datetime.datetime(2000, 5, 20, 6, 0, tzinfo=datetime.timezone.utc))
    ```
    """

    @validation(order=0)
    def _ensure_value_is_timezone_aware(self, value: datetime) -> None:
        """
        Ensures the value object value is a timezone-aware datetime.

        Args:
            value (datetime): The provided value.

        Raises:
            ValueError: If the value is not timezone-aware.
        """
        if value.utcoffset() is None:
            self._raise_value_is_not_timezone_aware(value=value)

    def _raise_value_is_not_timezone_aware(self, value: datetime) -> NoReturn:
        """
        Raises a ValueError if the value object `value` is not timezone-aware.

        Args:
            value (datetime): The provided value.

        Raises:
            ValueError: If the `value` is not timezone-aware.
        """
        raise ValueError(f'UtcDatetimeValueObject value <<<{value.isoformat()}>>> must be timezone-aware.')

    @process(order=0)
    def _ensure_value_is_stored_in_utc(self, value: datetime) -> datetime:
        """
        Ensures the value object value is stored in UTC.

        Args:
            value (datetime): The provided value.

        Returns:
            datetime: The same instant in UTC.
        """
        return value.astimezone(tz=UTC)
