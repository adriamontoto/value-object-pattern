"""
Shared base for markers that add rules to value objects.
"""

from typing import ClassVar


class _CompositionMarker:
    """
    Run the validation hooks of a marker after the hooks of the value objects it is composed with.

    The marker can then rely on an accepted type and converted items in either inheritance order.
    """

    __slots__ = ()

    _runs_after_composed_bases: ClassVar[bool] = True
