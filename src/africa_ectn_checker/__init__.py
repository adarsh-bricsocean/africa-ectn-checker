"""Africa ECTN checker.

Indicative ECTN/BESC/FERI/ACD cargo-tracking-note requirement lookup by
African destination country, from a small bundled data table.

Disclaimer: requirements change and vary by port, cargo and carrier.
Always verify the current requirement, process and timing with your
shipping line and destination agent before shipping.
"""

from .core import (
    DISCLAIMER,
    CheckResult,
    Requirement,
    check,
    get_requirement,
    list_supported,
)

__version__ = "0.1.0"

__all__ = [
    "DISCLAIMER",
    "CheckResult",
    "Requirement",
    "__version__",
    "check",
    "get_requirement",
    "list_supported",
]
