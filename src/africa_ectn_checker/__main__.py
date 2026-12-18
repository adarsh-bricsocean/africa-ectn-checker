"""Allow ``python -m africa_ectn_checker`` as an alias for ``ectn-check``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
