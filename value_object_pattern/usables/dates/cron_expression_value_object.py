"""
CronExpressionValueObject value object.
"""

from datetime import datetime
from re import Match, Pattern, compile as re_compile
from typing import Any, NoReturn

from value_object_pattern.decorators import process, validation
from value_object_pattern.usables import NotEmptyStringValueObject, TrimmedStringValueObject


class CronExpressionValueObject(NotEmptyStringValueObject, TrimmedStringValueObject):
    """
    CronExpressionValueObject value object ensures the provided value is a cron expression with five fields: minute,
    hour, day of month, month, and day of week.

    Each field accepts `*`, numbers, ranges, comma-separated lists, and steps after `*` or a range. Month and weekday
    names such as `JAN` and `MON` are case-insensitive, and both 0 and 7 mean Sunday. Macros such as `@daily`, a seconds
    field, and the `?`, `L`, `W`, and `#` symbols are not accepted.

    The expression is stored in a standard format: one space between fields, numbers instead of names, no leading zeros,
    no steps of 1, and 0 for a single Sunday. Lists and ranges are not expanded or reordered.

    Only syntax and ranges are validated, so an expression can select a date that never occurs, such as February 30.

    References:
        crontab: https://man7.org/linux/man-pages/man5/crontab.5.html

    Example:
    ```python
    from value_object_pattern.usables.dates import CronExpressionValueObject

    cron = CronExpressionValueObject(value='*/15 9-17 * * MON-FRI')

    print(repr(cron))
    # >>> CronExpressionValueObject(value='*/15 9-17 * * 1-5')
    ```
    """

    _FIELD_SEPARATOR: Pattern[str] = re_compile(pattern=r'[ \t]+')
    _FIELD_ITEM: Pattern[str] = re_compile(pattern=r'(?:\*|(?P<start>[0-9]{1,2}|[A-Za-z]{3})(?:-(?P<end>[0-9]{1,2}|[A-Za-z]{3}))?)(?:/(?P<step>[0-9]{1,2}))?')  # noqa: E501  # fmt: skip
    _MONTH_NAMES: tuple[str, ...] = ('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC')
    _WEEKDAY_NAMES: tuple[str, ...] = ('SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT')

    _internal_minutes: tuple[int, ...]
    _internal_hours: tuple[int, ...]
    _internal_days_of_month: tuple[int, ...]
    _internal_months: tuple[int, ...]
    _internal_days_of_week: tuple[int, ...]
    _internal_requires_both_days: bool

    @process(order=0)
    def _ensure_value_is_normalized(self, value: str) -> str:
        """
        Ensures the value object `value` is stored in the standard format.

        The selected numbers do not change. The end of a range keeps Sunday as 7, and lists keep their order, because a
        day field that starts with `*` changes how both day fields are combined.

        Args:
            value (str): The provided value.

        Returns:
            str: The cron expression in the standard format.
        """
        minute, hour, day_of_month, month, day_of_week = self._FIELD_SEPARATOR.split(value)
        days_of_week = self._normalize_field(field=day_of_week, minimum=0, names=self._WEEKDAY_NAMES).split(',')

        return ' '.join(
            (
                self._normalize_field(field=minute, minimum=0),
                self._normalize_field(field=hour, minimum=0),
                self._normalize_field(field=day_of_month, minimum=1),
                self._normalize_field(field=month, minimum=1, names=self._MONTH_NAMES),
                ','.join('0' if day == '7' else day for day in days_of_week),
            )
        )

    @validation(order=0)
    def _ensure_value_is_cron_expression(self, value: str) -> None:
        """
        Ensures the value object `value` is a cron expression.

        Args:
            value (str): The provided value.

        Raises:
            ValueError: If the `value` is not a cron expression.
        """
        try:
            self._parse_cron_expression(expression=value)

        except ValueError:
            self._raise_value_is_not_cron_expression(value=value)

    def _raise_value_is_not_cron_expression(self, value: str) -> NoReturn:
        """
        Raises a ValueError if the value object `value` is not a cron expression.

        Args:
            value (str): The provided value.

        Raises:
            ValueError: If the `value` is not a cron expression.
        """
        raise ValueError(f'CronExpressionValueObject value <<<{value}>>> is not a valid cron expression with minute, hour, day of month, month, and day of week fields.')  # noqa: E501  # fmt: skip

    @property
    def minutes(self) -> tuple[int, ...]:
        """
        Returns the selected minutes, from 0 to 59.

        Returns:
            tuple[int, ...]: The sorted minutes.

        Example:
        ```python
        from value_object_pattern.usables.dates import CronExpressionValueObject

        print(CronExpressionValueObject(value='*/30 * * * *').minutes)
        # >>> (0, 30)
        ```
        """
        self._ensure_fields_are_parsed()

        return self._internal_minutes

    @property
    def hours(self) -> tuple[int, ...]:
        """
        Returns the selected hours, from 0 to 23.

        Returns:
            tuple[int, ...]: The sorted hours.

        Example:
        ```python
        from value_object_pattern.usables.dates import CronExpressionValueObject

        print(CronExpressionValueObject(value='0 9-11 * * *').hours)
        # >>> (9, 10, 11)
        ```
        """
        self._ensure_fields_are_parsed()

        return self._internal_hours

    @property
    def days_of_month(self) -> tuple[int, ...]:
        """
        Returns the selected days of the month, from 1 to 31.

        Returns:
            tuple[int, ...]: The sorted days of the month.

        Example:
        ```python
        from value_object_pattern.usables.dates import CronExpressionValueObject

        print(CronExpressionValueObject(value='0 0 1,15 * *').days_of_month)
        # >>> (1, 15)
        ```
        """
        self._ensure_fields_are_parsed()

        return self._internal_days_of_month

    @property
    def months(self) -> tuple[int, ...]:
        """
        Returns the selected months, from 1 to 12.

        Returns:
            tuple[int, ...]: The sorted months.

        Example:
        ```python
        from value_object_pattern.usables.dates import CronExpressionValueObject

        print(CronExpressionValueObject(value='0 0 1 JAN,JUL *').months)
        # >>> (1, 7)
        ```
        """
        self._ensure_fields_are_parsed()

        return self._internal_months

    @property
    def days_of_week(self) -> tuple[int, ...]:
        """
        Returns the selected days of the week, from 0 to 6, where 0 is Sunday.

        Returns:
            tuple[int, ...]: The sorted days of the week.

        Example:
        ```python
        from value_object_pattern.usables.dates import CronExpressionValueObject

        print(CronExpressionValueObject(value='0 0 * * MON-FRI').days_of_week)
        # >>> (1, 2, 3, 4, 5)
        ```
        """
        self._ensure_fields_are_parsed()

        return self._internal_days_of_week

    def matches(self, *, reference_datetime: datetime) -> bool:
        """
        Determines whether the expression fires in the minute of the reference datetime.

        Seconds are ignored, and the clock time of the datetime is used without timezone conversion. When both day
        fields are restricted, one matching day field is enough. A day field that starts with `*` is not restricted, so
        in that case both day fields must match.

        Args:
            reference_datetime (datetime): The datetime to check.

        Raises:
            TypeError: If the `reference_datetime` is not a datetime.

        Returns:
            bool: True if the expression fires in that minute, False otherwise.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern.usables.dates import CronExpressionValueObject

        cron = CronExpressionValueObject(value='30 8 * * MON-FRI')

        print(cron.matches(reference_datetime=datetime(year=2000, month=5, day=19, hour=8, minute=30)))
        # >>> True
        ```
        """
        if type(reference_datetime) is not datetime:
            self._raise_reference_datetime_is_not_datetime(reference_datetime=reference_datetime)

        if (
            reference_datetime.minute not in self.minutes
            or reference_datetime.hour not in self.hours
            or reference_datetime.month not in self.months
        ):
            return False

        is_day_of_month = reference_datetime.day in self.days_of_month
        is_day_of_week = reference_datetime.isoweekday() % 7 in self.days_of_week
        if self._internal_requires_both_days:
            return is_day_of_month and is_day_of_week

        return is_day_of_month or is_day_of_week

    def _raise_reference_datetime_is_not_datetime(self, reference_datetime: Any) -> NoReturn:
        """
        Raises a TypeError if the `reference_datetime` is not a datetime.

        Args:
            reference_datetime (Any): The provided reference datetime.

        Raises:
            TypeError: If the `reference_datetime` is not a datetime.
        """
        raise TypeError(f'{self.title} reference_datetime <<<{reference_datetime}>>> must be a datetime. Got <<<{type(reference_datetime).__name__}>>> type.')  # noqa: E501  # fmt: skip

    def _ensure_fields_are_parsed(self) -> None:
        """
        Ensures the stored expression is parsed. The fields are parsed on first use and then reused.
        """
        if hasattr(self, '_internal_requires_both_days'):
            return

        minutes, hours, days_of_month, months, days_of_week = self._parse_cron_expression(expression=self.value)
        _, _, day_of_month, _, day_of_week = self._FIELD_SEPARATOR.split(self.value)

        self._internal_minutes = minutes
        self._internal_hours = hours
        self._internal_days_of_month = days_of_month
        self._internal_months = months
        self._internal_days_of_week = days_of_week
        # Assigned last, because its presence means that every field is ready
        self._internal_requires_both_days = day_of_month.startswith('*') or day_of_week.startswith('*')

    def _parse_cron_expression(self, *, expression: str) -> tuple[tuple[int, ...], ...]:
        """
        Parse a cron expression with minute, hour, day of month, month, and day of week fields.

        Args:
            expression (str): The cron expression.

        Raises:
            ValueError: If the expression does not have five valid fields.

        Returns:
            tuple[tuple[int, ...], ...]: The numbers selected by each field, in the order of the expression. Every
            field is sorted and without duplicates, and Sunday is always 0.
        """
        fields = self._FIELD_SEPARATOR.split(expression)
        if len(fields) != 5:
            raise ValueError(f'Expected 5 cron fields. Got {len(fields)} instead.')

        minute, hour, day_of_month, month, day_of_week = fields
        days_of_week = self._parse_field(field=day_of_week, minimum=0, maximum=7, names=self._WEEKDAY_NAMES)

        return (
            self._parse_field(field=minute, minimum=0, maximum=59),
            self._parse_field(field=hour, minimum=0, maximum=23),
            self._parse_field(field=day_of_month, minimum=1, maximum=31),
            self._parse_field(field=month, minimum=1, maximum=12, names=self._MONTH_NAMES),
            tuple(sorted({day % 7 for day in days_of_week})),
        )

    def _normalize_field(self, *, field: str, minimum: int, names: tuple[str, ...] = ()) -> str:
        """
        Write one valid field in its standard format.

        Args:
            field (str): The field text.
            minimum (int): The number of the first name.
            names (tuple[str, ...], optional): Names of the numbers, starting at `minimum`. Defaults to no names.

        Raises:
            ValueError: If an item is not valid.

        Returns:
            str: The field in its standard format.
        """
        items: list[str] = []
        for item in field.split(','):
            start_text, end_text, step_text = self._match_item(item=item).group('start', 'end', 'step')
            text = '*' if start_text is None else str(self._parse_number(text=start_text, minimum=minimum, names=names))
            if end_text is not None:
                text += f'-{self._parse_number(text=end_text, minimum=minimum, names=names)}'

            if step_text is not None and int(step_text) != 1:
                text += f'/{int(step_text)}'

            items.append(text)

        return ','.join(items)

    def _parse_field(self, *, field: str, minimum: int, maximum: int, names: tuple[str, ...] = ()) -> tuple[int, ...]:
        """
        Parse one field, made of comma-separated items.

        Args:
            field (str): The field text.
            minimum (int): The lowest number the field accepts.
            maximum (int): The highest number the field accepts.
            names (tuple[str, ...], optional): Names of the numbers, starting at `minimum`. Defaults to no names.

        Raises:
            ValueError: If an item is not valid.

        Returns:
            tuple[int, ...]: The selected numbers, sorted and without duplicates.
        """
        numbers: set[int] = set()
        for item in field.split(','):
            numbers.update(self._parse_item(item=item, minimum=minimum, maximum=maximum, names=names))

        return tuple(sorted(numbers))

    def _parse_item(self, *, item: str, minimum: int, maximum: int, names: tuple[str, ...]) -> range:
        """
        Parse `*`, a number, or a range, with an optional step after `*` or a range.

        Args:
            item (str): The item text.
            minimum (int): The lowest number the field accepts.
            maximum (int): The highest number the field accepts.
            names (tuple[str, ...]): Names of the numbers, starting at `minimum`.

        Raises:
            ValueError: If the item is not valid.

        Returns:
            range: The selected numbers.
        """
        start_text, end_text, step_text = self._match_item(item=item).group('start', 'end', 'step')
        if step_text is not None and start_text is not None and end_text is None:
            raise ValueError(f'Cron item <<<{item}>>> has a step without a range.')

        start, end = minimum, maximum
        if start_text is not None:
            start = self._parse_number(text=start_text, minimum=minimum, names=names)
            end = start if end_text is None else self._parse_number(text=end_text, minimum=minimum, names=names)

        step = 1 if step_text is None else int(step_text)
        if not minimum <= start <= end <= maximum or not 1 <= step <= maximum:
            raise ValueError(f'Cron item <<<{item}>>> is out of range.')

        return range(start, end + 1, step)

    def _match_item(self, *, item: str) -> Match[str]:
        """
        Match the `start`, `end`, and `step` parts of an item.

        Args:
            item (str): The item text.

        Raises:
            ValueError: If the item does not have a valid form.

        Returns:
            Match[str]: The match, with None for each missing part.
        """
        match = self._FIELD_ITEM.fullmatch(item)
        if match is None:
            raise ValueError(f'Cron item <<<{item}>>> is not valid.')

        return match

    def _parse_number(self, *, text: str, minimum: int, names: tuple[str, ...]) -> int:
        """
        Parse a number or a name.

        Args:
            text (str): The number or name.
            minimum (int): The number of the first name.
            names (tuple[str, ...]): Accepted names, in order.

        Raises:
            ValueError: If the name is unknown.

        Returns:
            int: The number.
        """
        if text.isdigit():
            return int(text)

        return names.index(text.upper()) + minimum
