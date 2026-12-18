# africa-ectn-checker

Indicative ECTN / BESC / FERI / ACD cargo-tracking-note requirement checker
by African destination country, from a small bundled data table. Use it as a
first-pass reminder of which certificate regime commonly applies to a
destination — then confirm the details for your actual shipment.

> **Disclaimer:** Indicative only: cargo-tracking-note requirements change
> and vary by port, cargo and carrier. Always verify the current
> requirement, process and timing with your shipping line and destination
> agent before shipping. This package is not legal or customs advice, and
> it deliberately contains no fees: charges are agent-specific and change,
> so get them from your line or agent for your shipment.

## Features

- Bundled table of 17 well-known regimes: Angola (CNCA/ACD), Benin
  (BESC/ECTN), Burkina Faso (ECTN), Cameroon (BESC), Chad (ECTN via Douala),
  Congo (Republic of) (ECTN), DR Congo (FERI), Gabon (BESC/ECTN), Guinea
  (ECTN), Ivory Coast (BSC), Liberia (CTN), Madagascar (BSC), Mali (ECTN via
  Dakar/Abidjan), Niger (ECTN), Senegal (BESC/ECTN), Sierra Leone (ENS/CTN)
  and Togo (ECTN).
- Each entry gives the certificate name, the issuing/validating body type,
  a conservative timing note (usually arranged at loading and validated
  before vessel arrival), a status field, common ports (including transit
  ports for landlocked countries) and notes.
- Lookup by country name, common alias (for example `Congo-Brazzaville`,
  `DRC`, `Côte d'Ivoire`) or ISO 3166 alpha-2/alpha-3 code (`CM`, `CMR`).
  Matching is exact after normalising case, accents and punctuation — no
  fuzzy matching, so Niger is never confused with Nigeria and Guinea is
  never confused with Guinea-Bissau.
- Unknown countries return a clear "not in the bundled table, verify"
  result, and ambiguous queries (bare `Congo`, which could mean either
  Congo) ask for clarification. The checker never guesses.
- Every result — library, CLI text and CLI JSON — carries the disclaimer
  above.
- No runtime dependencies; Python 3.9+.

## Install

```bash
pip install .
```

For development, with the test dependency:

```bash
pip install -e ".[dev]"
pytest
```

## CLI usage

```bash
ectn-check Cameroon
```

```text
Cameroon: BESC (Bordereau Electronique de Suivi des Cargaisons) - indicative: commonly required.
  Country:       Cameroon (CM / CMR)
  Certificate:   BESC (Bordereau Electronique de Suivi des Cargaisons)
  Issued by:     National shippers' council (Conseil National des Chargeurs du Cameroun) or its authorised agent
  Timing:        Usually obtained at loading and validated before vessel arrival; the BESC number is commonly required on the bill of lading.
  Status:        indicative: commonly required
  Common ports:  Douala, Kribi
  Notes:         Also relevant for Chad transit cargo via Douala; see the Chad entry.
  Disclaimer:    Indicative only: cargo-tracking-note requirements change and vary by port, cargo and carrier. Always verify the current requirement, process and timing with your shipping line and destination agent before shipping.
```

Country names with spaces work with or without quotes
(`ectn-check Ivory Coast`), as do ISO codes (`ectn-check TG`).
`ectn-check --list` lists every country in the table, and
`ectn-check --json "DR Congo"` prints machine-readable JSON (disclaimer
included). `python -m africa_ectn_checker` works as an alias.

An unknown country is reported plainly and exits with status 1:

```bash
ectn-check Nigeria
```

```text
'Nigeria' is not in the bundled table. That does not mean no cargo tracking note is required: verify the current requirement with your shipping line and destination agent before shipping.
  Disclaimer:    Indicative only: cargo-tracking-note requirements change and vary by port, cargo and carrier. Always verify the current requirement, process and timing with your shipping line and destination agent before shipping.
```

Exit codes: `0` found (or `--list`), `1` not in table / ambiguous,
`2` usage error.

## Library usage

```python
from africa_ectn_checker import check, get_requirement, list_supported

result = check("DR Congo")
print(result.found)
print(result.requirement.certificate)
print(check("Nigeria").found)
print(check("Nigeria").message)
```

```text
True
FERI (Fiche Electronique de Renseignement a l'Importation)
False
'Nigeria' is not in the bundled table. That does not mean no cargo tracking note is required: verify the current requirement with your shipping line and destination agent before shipping.
```

`check()` returns a `CheckResult` (`query`, `found`, `requirement`,
`message`, `disclaimer`, plus `to_dict()` for JSON). `get_requirement()`
returns the `Requirement` entry or `None`, and `list_supported()` returns
every entry sorted by country name. See
[`examples/example.py`](examples/example.py) for a runnable example.

## Data sources and limits

The bundled table
(`src/africa_ectn_checker/data/requirements.json`) is a conservative
summary of the well-known cargo-tracking-note regimes as generally
described in freight-forwarder and shippers'-council guidance. Certificate
naming varies between sources and agents (for example CNCA vs ACD for
Angola, BESC vs ECTN for Gabon and Senegal, ENS vs CTN for Sierra Leone);
where that is the case the entry says so. There is no single authoritative,
always-current source for these regimes, entries are marked
`indicative: commonly required`, and no fees are included. Treat the table
as a prompt to ask the right question early — at booking/loading stage,
not after sailing — and verify the current requirement, process, timing
and charges with your shipping line and destination agent before shipping.

## Roadmap

- More destinations and transit combinations, added only where the regime
  is well documented.
- Per-entry "last reviewed" dates and source links as entries are
  re-verified.
- Optional port-level lookup (for example Douala vs Kribi) if reliable
  port-specific differences can be sourced.

## Contributing

Corrections and additions are welcome, especially data fixes. Please:

- cite a source for any requirement change (shipping-line or
  shippers'-council guidance preferred);
- keep entries conservative — if a detail is uncertain, say so in the
  entry's notes rather than stating it as fact;
- do not add fees, agent marketing, or client/shipment data;
- add or update tests (`pytest`) for any behaviour change.

## Licence

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Adarsh Tiwari.
