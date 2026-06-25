"""Tests for parsing NPPES JSON into dataclasses."""

from __future__ import annotations

from npi_verify.models import Provider

from . import fixtures


def test_parse_individual() -> None:
    record = fixtures.individual_response()["results"][0]
    provider = Provider.from_api(record)

    assert provider.npi == fixtures.INDIVIDUAL_NPI
    assert provider.entity_type == "Individual"
    assert provider.name == "Jordan A Rivera"
    assert provider.credential == "MD"
    assert provider.status == "A"
    assert provider.enumeration_date == "2008-05-23"

    assert provider.taxonomy is not None
    assert provider.taxonomy.description == "Internal Medicine"
    assert provider.taxonomy.primary is True

    # LOCATION address is preferred over MAILING.
    assert provider.primary_address is not None
    assert provider.primary_address.address_1 == "123 PEACHTREE ST"
    assert provider.primary_address.address_purpose == "LOCATION"


def test_parse_organization() -> None:
    record = fixtures.organization_response()["results"][0]
    provider = Provider.from_api(record)

    assert provider.entity_type == "Organization"
    assert provider.name == "EXAMPLE HEALTH CLINIC LLC"
    assert provider.credential is None
    assert provider.taxonomy is not None
    assert provider.taxonomy.description == "Primary Care Clinic"


def test_provider_is_frozen() -> None:
    record = fixtures.individual_response()["results"][0]
    provider = Provider.from_api(record)
    try:
        provider.npi = "9999999999"  # type: ignore[misc]
    except AttributeError:
        return
    raise AssertionError("Provider should be immutable")


def test_parse_handles_missing_optional_fields() -> None:
    record = {"number": "1234567893", "enumeration_type": "NPI-1", "basic": {}}
    provider = Provider.from_api(record)
    assert provider.name is None
    assert provider.taxonomy is None
    assert provider.primary_address is None
