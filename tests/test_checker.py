import json

import pytest

from africa_ectn_checker import (
    DISCLAIMER,
    check,
    get_requirement,
    list_supported,
)
from africa_ectn_checker.cli import main

EXPECTED_COUNTRIES = {
    "Angola",
    "Benin",
    "Burkina Faso",
    "Cameroon",
    "Chad",
    "Congo (Republic of)",
    "DR Congo",
    "Gabon",
    "Guinea",
    "Ivory Coast",
    "Liberia",
    "Madagascar",
    "Mali",
    "Niger",
    "Senegal",
    "Sierra Leone",
    "Togo",
}


def test_table_contains_expected_countries():
    assert {r.country for r in list_supported()} == EXPECTED_COUNTRIES


def test_list_supported_is_sorted():
    countries = [r.country for r in list_supported()]
    assert countries == sorted(countries)


def test_every_entry_is_complete_and_has_no_fees():
    for req in list_supported():
        assert req.certificate
        assert req.issuing_body_type
        assert req.timing
        assert req.status
        assert req.common_ports
        # Fees are deliberately not bundled: they change and are
        # agent-specific, so no entry may carry a fee field.
        assert not hasattr(req, "fee")


@pytest.mark.parametrize(
    "query, certificate_fragment",
    [
        ("Angola", "CNCA"),
        ("Benin", "BESC"),
        ("Cameroon", "BESC"),
        ("Chad", "ECTN"),
        ("Congo (Republic of)", "ECTN"),
        ("DR Congo", "FERI"),
        ("Gabon", "BESC"),
        ("Guinea", "ECTN"),
        ("Ivory Coast", "BSC"),
        ("Liberia", "CTN"),
        ("Madagascar", "BSC"),
        ("Mali", "ECTN"),
        ("Niger", "ECTN"),
        ("Senegal", "BESC"),
        ("Sierra Leone", "ENS"),
        ("Togo", "ECTN"),
        ("Burkina Faso", "ECTN"),
    ],
)
def test_well_known_regimes(query, certificate_fragment):
    result = check(query)
    assert result.found
    assert certificate_fragment in result.requirement.certificate


def test_lookup_by_iso_codes():
    assert get_requirement("CM").country == "Cameroon"
    assert get_requirement("cmr").country == "Cameroon"
    assert get_requirement("CD").certificate.startswith("FERI")
    assert get_requirement("ao").country == "Angola"


def test_lookup_is_case_and_accent_insensitive():
    assert get_requirement("  CAMEROON ").country == "Cameroon"
    assert get_requirement("Côte d’Ivoire".replace("’", "'")).country == "Ivory Coast"
    assert get_requirement("cote divoire").country == "Ivory Coast"


def test_aliases():
    assert get_requirement("Congo-Brazzaville").country == "Congo (Republic of)"
    assert get_requirement("DRC").country == "DR Congo"
    assert get_requirement("Congo-Kinshasa").country == "DR Congo"
    assert get_requirement("Tchad").country == "Chad"


def test_bare_congo_is_ambiguous_not_guessed():
    result = check("Congo")
    assert not result.found
    assert result.requirement is None
    assert "ambiguous" in result.message


def test_unknown_country_is_not_guessed():
    for query in ("Nigeria", "Guinea-Bissau", "Kenya", "Atlantis"):
        result = check(query)
        assert not result.found
        assert result.requirement is None
        assert "not in the bundled table" in result.message
        assert "verify" in result.message


def test_similar_names_are_not_confused():
    assert get_requirement("Niger").country == "Niger"
    assert get_requirement("Nigeria") is None
    assert get_requirement("Guinea").country == "Guinea"
    assert get_requirement("Guinea-Bissau") is None


def test_empty_query():
    result = check("   ")
    assert not result.found
    assert result.requirement is None


def test_every_result_carries_disclaimer():
    for query in ("Cameroon", "Nigeria", "Congo", ""):
        assert check(query).disclaimer == DISCLAIMER
    assert "verify" in DISCLAIMER
    assert "before shipping" in DISCLAIMER


def test_landlocked_entries_name_transit_route():
    assert "Douala" in " ".join(get_requirement("Chad").common_ports)
    mali_ports = " ".join(get_requirement("Mali").common_ports)
    assert "Dakar" in mali_ports and "Abidjan" in mali_ports


def test_result_to_dict_is_json_serialisable():
    payload = json.loads(json.dumps(check("Cameroon").to_dict()))
    assert payload["found"] is True
    assert payload["requirement"]["country"] == "Cameroon"
    assert payload["disclaimer"] == DISCLAIMER
    unknown = json.loads(json.dumps(check("Kenya").to_dict()))
    assert unknown["found"] is False
    assert unknown["requirement"] is None


def test_cli_country_lookup(capsys):
    assert main(["Cameroon"]) == 0
    out = capsys.readouterr().out
    assert "BESC" in out
    assert "Douala" in out
    assert "Disclaimer:" in out


def test_cli_multi_word_country_and_code(capsys):
    assert main(["Ivory", "Coast"]) == 0
    assert "BSC" in capsys.readouterr().out
    assert main(["TG"]) == 0
    assert "Togo" in capsys.readouterr().out


def test_cli_unknown_country_exit_code(capsys):
    assert main(["Nigeria"]) == 1
    out = capsys.readouterr().out
    assert "not in the bundled table" in out
    assert "Disclaimer:" in out


def test_cli_list(capsys):
    assert main(["--list"]) == 0
    out = capsys.readouterr().out
    for country in EXPECTED_COUNTRIES:
        assert country in out
    assert "Disclaimer:" in out


def test_cli_json(capsys):
    assert main(["--json", "DR", "Congo"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["requirement"]["certificate"].startswith("FERI")
    assert payload["disclaimer"] == DISCLAIMER


def test_cli_no_country_is_usage_error(capsys):
    assert main([]) == 2
