"""Tests for the MCP server tool functions (HTTP mocked)."""

from __future__ import annotations

from typing import Any

import pytest

from npi_verify import mcp_server

from . import fixtures
from .conftest import FakeResponse


def _patch_session(monkeypatch: pytest.MonkeyPatch, response: FakeResponse) -> None:
    def fake_get(url: str, params: dict[str, Any], timeout: float) -> FakeResponse:
        return response

    monkeypatch.setattr(mcp_server._client._session, "get", fake_get)


def test_lookup_tool_found(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_session(monkeypatch, FakeResponse(fixtures.individual_response()))
    result = mcp_server.lookup_npi(fixtures.INDIVIDUAL_NPI)
    assert result["found"] is True
    assert result["provider"]["name"] == "Jordan A Rivera"


def test_lookup_tool_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_session(monkeypatch, FakeResponse(fixtures.empty_response()))
    result = mcp_server.lookup_npi(fixtures.NOT_FOUND_NPI)
    assert result["found"] is False


def test_lookup_tool_invalid_npi() -> None:
    result = mcp_server.lookup_npi("1234567890")
    assert result["error"] == "invalid_npi"


def test_search_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_session(monkeypatch, FakeResponse(fixtures.search_response()))
    result = mcp_server.search_providers(last_name="Rivera", state="GA")
    assert result["count"] == 2
    assert len(result["providers"]) == 2


def test_search_tool_requires_criterion() -> None:
    result = mcp_server.search_providers()
    assert result["error"] == "invalid_query"
