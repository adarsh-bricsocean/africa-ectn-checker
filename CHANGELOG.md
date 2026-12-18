# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-19

### Added

- Bundled indicative data table of 17 African cargo-tracking-note regimes
  (ECTN/BESC/FERI/ACD and related certificates), each with certificate name,
  issuing/validating body type, timing note, status, common ports and notes.
  No fees are included.
- Library API: `check()`, `get_requirement()`, `list_supported()`, with a
  disclaimer on every result and a clear "not in table, verify" result for
  unknown or ambiguous countries.
- `ectn-check` CLI: country name/alias/ISO-code lookup, `--list`, `--json`,
  and documented exit codes.
- Tests, runnable example, README with verified output.
