"""Core lookup logic for the Africa ECTN checker.

The bundled table is indicative only. Requirements change and vary by
port, cargo and carrier, so every result carries a disclaimer and an
unknown country is reported as "not in table, verify" rather than guessed.
"""

from __future__ import annotations

import json
import unicodedata
from dataclasses import asdict, dataclass
from functools import lru_cache
from importlib import resources

DISCLAIMER = (
    "Indicative only: cargo-tracking-note requirements change and vary by "
    "port, cargo and carrier. Always verify the current requirement, "
    "process and timing with your shipping line and destination agent "
    "before shipping."
)

# Bare "Congo" could mean either Congo, which have different regimes
# (ECTN vs FERI), so it is reported as ambiguous instead of guessed.
_AMBIGUOUS = {
    "congo": ("Congo (Republic of)", "DR Congo"),
}


@dataclass(frozen=True)
class Requirement:
    """One indicative cargo-tracking-note regime from the bundled table."""

    country: str
    iso_alpha2: str
    iso_alpha3: str
    certificate: str
    issuing_body_type: str
    timing: str
    status: str
    common_ports: tuple[str, ...]
    notes: str
    aliases: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        data = asdict(self)
        data["common_ports"] = list(self.common_ports)
        data["aliases"] = list(self.aliases)
        return data


@dataclass(frozen=True)
class CheckResult:
    """Result of checking one country query against the bundled table."""

    query: str
    found: bool
    requirement: Requirement | None
    message: str
    disclaimer: str = DISCLAIMER

    def to_dict(self) -> dict:
        return {
            "query": self.query,
            "found": self.found,
            "requirement": (
                self.requirement.to_dict() if self.requirement else None
            ),
            "message": self.message,
            "disclaimer": self.disclaimer,
        }


def _normalise(text: str) -> str:
    """Lower-case, strip accents/punctuation and collapse whitespace."""
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(c for c in decomposed if not unicodedata.combining(c))
    cleaned = "".join(
        c if (c.isalnum() or c in " -'") else " " for c in ascii_text.lower()
    )
    return " ".join(cleaned.split())


@lru_cache(maxsize=1)
def _load_table() -> tuple[Requirement, ...]:
    raw = (
        resources.files("africa_ectn_checker")
        .joinpath("data/requirements.json")
        .read_text(encoding="utf-8")
    )
    entries = json.loads(raw)["requirements"]
    return tuple(
        Requirement(
            country=e["country"],
            iso_alpha2=e["iso_alpha2"],
            iso_alpha3=e["iso_alpha3"],
            certificate=e["certificate"],
            issuing_body_type=e["issuing_body_type"],
            timing=e["timing"],
            status=e["status"],
            common_ports=tuple(e["common_ports"]),
            notes=e["notes"],
            aliases=tuple(e.get("aliases", ())),
        )
        for e in entries
    )


@lru_cache(maxsize=1)
def _index() -> dict[str, Requirement]:
    index: dict[str, Requirement] = {}
    for req in _load_table():
        keys = {
            _normalise(req.country),
            req.iso_alpha2.lower(),
            req.iso_alpha3.lower(),
            *(_normalise(a) for a in req.aliases),
        }
        for key in keys:
            index[key] = req
    return index


def list_supported() -> tuple[Requirement, ...]:
    """Return every country in the bundled table, sorted by country name."""
    return tuple(sorted(_load_table(), key=lambda r: r.country))


def get_requirement(country: str) -> Requirement | None:
    """Return the table entry for a country name or ISO code, or None.

    Matching is exact after normalisation (case, accents, punctuation):
    there is no fuzzy matching, so similar names such as Niger/Nigeria
    or Guinea/Guinea-Bissau are never confused.
    """
    if not isinstance(country, str) or not country.strip():
        return None
    return _index().get(_normalise(country))


def check(country: str) -> CheckResult:
    """Check a destination country against the bundled table.

    Unknown or ambiguous countries return ``found=False`` with a clear
    "not in table, verify" message; the checker never guesses.
    """
    query = country.strip() if isinstance(country, str) else ""
    if not query:
        return CheckResult(
            query=query,
            found=False,
            requirement=None,
            message="No country given: nothing to check. Verify with your "
            "shipping line and destination agent before shipping.",
        )
    ambiguous = _AMBIGUOUS.get(_normalise(query))
    if ambiguous:
        options = " or ".join(ambiguous)
        return CheckResult(
            query=query,
            found=False,
            requirement=None,
            message=(
                f"'{query}' is ambiguous: it could mean {options}, which "
                "have different cargo-tracking-note regimes. Please specify "
                "which country, and verify with your shipping line and "
                "destination agent before shipping."
            ),
        )
    requirement = get_requirement(query)
    if requirement is None:
        return CheckResult(
            query=query,
            found=False,
            requirement=None,
            message=(
                f"'{query}' is not in the bundled table. That does not mean "
                "no cargo tracking note is required: verify the current "
                "requirement with your shipping line and destination agent "
                "before shipping."
            ),
        )
    return CheckResult(
        query=query,
        found=True,
        requirement=requirement,
        message=(
            f"{requirement.country}: {requirement.certificate} - "
            f"{requirement.status}."
        ),
    )
