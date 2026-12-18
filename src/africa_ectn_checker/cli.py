"""Command-line interface: the ``ectn-check`` console script."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import DISCLAIMER, CheckResult, check, list_supported


def _format_result(result: CheckResult) -> str:
    lines = [result.message]
    req = result.requirement
    if req is not None:
        lines += [
            f"  Country:       {req.country} ({req.iso_alpha2} / {req.iso_alpha3})",
            f"  Certificate:   {req.certificate}",
            f"  Issued by:     {req.issuing_body_type}",
            f"  Timing:        {req.timing}",
            f"  Status:        {req.status}",
            f"  Common ports:  {', '.join(req.common_ports)}",
            f"  Notes:         {req.notes}",
        ]
    lines.append(f"  Disclaimer:    {result.disclaimer}")
    return "\n".join(lines)


def _format_list() -> str:
    lines = ["Supported countries (bundled indicative table):"]
    for req in list_supported():
        lines.append(
            f"  {req.iso_alpha2}  {req.country:<22} {req.certificate}"
        )
    lines.append(f"Disclaimer: {DISCLAIMER}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ectn-check",
        description=(
            "Check the indicative ECTN/BESC/FERI/ACD cargo-tracking-note "
            "requirement for an African destination country. "
            + DISCLAIMER
        ),
    )
    parser.add_argument(
        "country",
        nargs="*",
        help="destination country name or ISO code, e.g. Cameroon, CM, "
        "'Ivory Coast', CIV",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list all countries in the bundled table",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print machine-readable JSON (still includes the disclaimer)",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)

    if args.list:
        if args.json:
            payload = {
                "supported": [r.to_dict() for r in list_supported()],
                "disclaimer": DISCLAIMER,
            }
            print(json.dumps(payload, indent=2))
        else:
            print(_format_list())
        return 0

    if not args.country:
        parser.print_usage(sys.stderr)
        print(
            "ectn-check: give a country name/code, or use --list",
            file=sys.stderr,
        )
        return 2

    result = check(" ".join(args.country))
    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(_format_result(result))
    return 0 if result.found else 1


if __name__ == "__main__":
    raise SystemExit(main())
