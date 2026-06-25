"""Tests for the NPIClient, with all HTTP mocked (no live network)."""

from __future__ import annotations

from typing import Callable

import pytest
import requests

from npi_verify.client import NPIClient, NPIRegistryError

from . import fixtures
from .conftest import FakeResponse


def test_lookup_npi_parses_individual(
    make_client: Callable[..., NPIClient],
) -> None:
    client = make_client(FakeResponse(fixtures.individual_response()))
    provider = client.lookup_npi(fixtures.INDIVIDUAL_NPI)

    assert provider is not None
    assert provider.npi == fixtures.INDIVIDUAL_NPI
    assert provider.name == "Jordan A Rivera"
    # The validated NPI was sent as the "number" param.
    assert client.last_params["number"] == fixtures.INDIVIDUAL_NPI
    assert client.last_params["version"] == "2.1"


def test_lookup_npi_not_found_returns_none(
    make_client: Callable[..., NPIClient],
) -> None:
    client = make_client(FakeResponse(fixtures.empty_response()))
    assert client.lookup_npi(fixtures.NOT_FOUND_NPI) is None


def test_lookup_npi_invalid_raises_value_error(
    make_client: Callable[..., NPIClient],
) -> None:
    client = make_client(FakeResponse(fixtures.empty_response()))
    with pytest.raises(ValueError):
        client.lookup_npi("1234567890")  # bad checksum


def test_search_parses_list(make_client: Callable[..., NPIClient]) -> None:
    client = make_client(FakeResponse(fixtures.search_response()))
    providers = client.search(last_name="Rivera", state="GA")

    assert len(providers) == 2
    assert providers[0].name == "Jordan A Rivera"
    assert providers[1].entity_type == "Organization"
    assert client.last_params["last_name"] == "Rivera"
    assert client.last_params["state"] == "GA"
    assert client.last_params["limit"] == 10


def test_search_empty_results(make_client: Callable[..., NPIClient]) -> None:
    client = make_client(FakeResponse(fixtures.empty_response()))
    assert client.search(last_name="Nonexistent") == []


def test_search_requires_a_criterion(
    make_client: Callable[..., NPIClient],
) -> None:
    client = make_client(FakeResponse(fixtures.empty_response()))
    with pytest.raises(ValueError):
        client.search()


def test_search_rejects_out_of_range_limit(
    make_client: Callable[..., NPIClient],
) -> None:
    client = make_client(FakeResponse(fixtures.empty_response()))
    with pytest.raises(ValueError):
        client.search(last_name="Rivera", limit=0)
    with pytest.raises(ValueError):
        client.search(last_name="Rivera", limit=500)


def test_http_error_is_wrapped(make_client: Callable[..., NPIClient]) -> None:
    client = make_client(FakeResponse(status_code=503))
    with pytest.raises(NPIRegistryError):
        client.lookup_npi(fixtures.INDIVIDUAL_NPI)


def test_timeout_is_wrapped(make_client: Callable[..., NPIClient]) -> None:
    exc = requests.exceptions.Timeout("timed out")
    client = make_client(FakeResponse(raise_exc=exc))
    with pytest.raises(NPIRegistryError):
        client.lookup_npi(fixtures.INDIVIDUAL_NPI)


def test_nppes_inline_error_is_wrapped(
    make_client: Callable[..., NPIClient],
) -> None:
    client = make_client(FakeResponse(fixtures.error_response()))
    with pytest.raises(NPIRegistryError):
        client.search(last_name="Rivera")


def test_non_json_response_is_wrapped(
    make_client: Callable[..., NPIClient],
) -> None:
    exc = ValueError("No JSON object could be decoded")
    client = make_client(FakeResponse(json_exc=exc))
    with pytest.raises(NPIRegistryError):
        client.lookup_npi(fixtures.INDIVIDUAL_NPI)


def test_context_manager_closes() -> None:
    with NPIClient() as client:
        assert isinstance(client, NPIClient)
