"""Example: check a few generic destinations against the bundled table.

Run from the repository root after installing the package
(``pip install -e .``), or with ``PYTHONPATH=src``:

    python examples/example.py
"""

from africa_ectn_checker import check, list_supported


def main() -> None:
    for destination in ("Cameroon", "DR Congo", "Mali", "Nigeria"):
        result = check(destination)
        print(result.message)
        if result.requirement is not None:
            req = result.requirement
            print(f"  Issued by: {req.issuing_body_type}")
            print(f"  Timing:    {req.timing}")
        print(f"  Disclaimer: {result.disclaimer}")
        print()

    supported = list_supported()
    print(f"{len(supported)} countries in the bundled table:")
    print(", ".join(req.country for req in supported))


if __name__ == "__main__":
    main()
