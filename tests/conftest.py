"""Shared pytest fixtures and a lightweight requests mock."""

from __future__ import annotations

from typing import Any, Callable, Optional

import pytest
import requests

from npi_verify.client import NPIClient


class FakeResponse:
    """A minimal stand-in for :class:`requests.Response`."""

    def __init__(
        self,
        json_data: Optional[dict[str, Any]] = None,
        status_code: int = 200,
        raise_exc: Optional[Exception] = None,
        json_exc: Optional[Exception] = None,
    ) -> None:
        self._json_data = json_data or {}
        self.status_code = status_code
        self._raise_exc = raise_exc
        self._json_exc = json_exc

    def raise_for_status(self) -> None:
        if self._raise_exc is not None:
            raise self._raise_exc
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(f"status {self.status_code}")

    def json(self) -> dict[str, Any]:
        if self._json_exc is not None:
            raise self._json_exc
        return self._json_data


@pytest.fixture
def make_client(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., NPIClient]:
    """Return a factory that builds an :class:`NPIClient` whose session.get
    is patched to return a caller-supplied :class:`FakeResponse`.

    The factory records the last request params on ``client.last_params`` so
    tests can assert on what was sent without any network access.
    """

    def factory(response: FakeResponse) -> NPIClient:
        client = NPIClient()

        def fake_get(url: str, params: dict[str, Any], timeout: float) -> FakeResponse:
            client.last_url = url  # type: ignore[attr-defined]
            client.last_params = params  # type: ignore[attr-defined]
            client.last_timeout = timeout  # type: ignore[attr-defined]
            return response

        monkeypatch.setattr(client._session, "get", fake_get)
        return client

    return factory
