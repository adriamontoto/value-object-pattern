"""
Provide a canonical SHA-256 hash string value object.
"""

from re import Pattern, compile as re_compile
from typing import NoReturn

from value_object_pattern.decorators import process, validation
from value_object_pattern.usables import NotEmptyStringValueObject, TrimmedStringValueObject


class Sha256ValueObject(NotEmptyStringValueObject, TrimmedStringValueObject):
    """
    Validate and normalize a SHA-256 hash in its hexadecimal representation.

    SHA-256 digests contain 64 case-insensitive hexadecimal characters. Valid values are stored in lowercase. The value
    object validates an existing digest; it does not hash data.

    References:
        FIPS 180-4 Secure Hash Standard: https://csrc.nist.gov/pubs/fips/180-4/upd1/final

    Example:
    ```python
    from value_object_pattern.usables.identifiers import Sha256ValueObject

    digest = Sha256ValueObject(value='E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855')
    print(repr(digest))
    # >>> Sha256ValueObject(value='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')
    ```
    """

    _SHA256_REGEX: Pattern[str] = re_compile(r'^[0-9a-f]{64}$')

    @process(order=0)
    def _normalize_sha256(self, value: str) -> str:
        """
        Normalize the SHA-256 hash to lowercase.

        Args:
            value (str): The SHA-256 hash string.

        Returns:
            str: The lowercase SHA-256 hash string.
        """
        return value.lower()

    @validation(order=1, early_process=True)
    def _ensure_value_is_sha256(self, value: str, processed_value: str) -> None:
        """
        Ensure the value is a 64-character hexadecimal SHA-256 hash.

        Args:
            value (str): The provided SHA-256 hash string.
            processed_value (str): The lowercase SHA-256 hash string.

        Raises:
            ValueError: If the value is not a valid SHA-256 hash.
        """
        if self._SHA256_REGEX.fullmatch(string=processed_value) is None:
            self._raise_value_is_not_sha256(value=value)

    def _raise_value_is_not_sha256(self, value: str) -> NoReturn:
        """
        Raise an error for an invalid SHA-256 hash string.

        Args:
            value (str): The invalid SHA-256 hash string.

        Raises:
            ValueError: Always raised with the invalid value.
        """
        raise ValueError(f'Sha256ValueObject value <<<{value}>>> is not a valid SHA-256 hash.')
