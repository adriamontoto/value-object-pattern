"""
Shared base for markers that add rules to collection value objects.
"""

from typing import ClassVar


class _CollectionMarker:
    """
    Run the validation hooks of a marker after the hooks of the collection it is composed with.

    The marker can then rely on an accepted outer type and converted items in either inheritance order.
    """

    __slots__ = ()

    _runs_after_composed_bases: ClassVar[bool] = True
