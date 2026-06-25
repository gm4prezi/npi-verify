"""Live smoke test. Skipped by default.

Run explicitly against the real NPPES API with:

    pytest -m live

This makes a real network call to the public CMS NPPES registry and queries
only public, non-PHI provider data.
"""

from __future__ import annotations

import pytest

from npi_verify.client import NPIClient


@pytest.mark.live
def test_live_search_returns_providers() -> None:
    with NPIClient() as client:
        providers = client.search(last_name="Smith", state="CA", limit=5)
    assert len(providers) >= 1
    for provider in providers:
        assert provider.npi
        assert provider.entity_type in {"Individual", "Organization"}
