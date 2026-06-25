"""A typed client for the public NPPES NPI Registry API.

The NPPES NPI Registry is a free, public, no-authentication API published by
the Centers for Medicare and Medicaid Services. It returns public provider
demographic data only. It contains no protected health information (PHI).

API reference: https://npiregistry.cms.hhs.gov/api-page
"""

from __future__ import annotations

from typing import Any, Optional

import requests

from .models import Provider
from .validation import validate_npi

DEFAULT_BASE_URL = "https://npiregistry.cms.hhs.gov/api/"
API_VERSION = "2.1"
DEFAULT_TIMEOUT = 10.0
# NPPES caps results per request at 200 and requires limit >= 1.
MAX_LIMIT = 200


class NPIRegistryError(RuntimeError):
    """Raised when the NPPES API returns an error or an unreachable response."""


class NPIClient:
    """Client for the NPPES NPI Registry API.

    Parameters
    ----------
    base_url:
        Override the API base URL (useful for testing).
    timeout:
        Per-request timeout in seconds.
    session:
        An optional pre-configured :class:`requests.Session`.
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout
        self._session = session or requests.Session()
        self._owns_session = session is None

    def close(self) -> None:
        if self._owns_session:
            self._session.close()

    def __enter__(self) -> "NPIClient":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def lookup_npi(self, number: str) -> Optional[Provider]:
        """Look up a single provider by NPI number.

        The NPI is validated offline before any network call. Returns the
        parsed :class:`Provider`, or ``None`` if no record exists.

        Raises
        ------
        ValueError
            If ``number`` is not a structurally valid NPI.
        NPIRegistryError
            If the API request fails.
        """
        normalized = validate_npi(number)
        payload = self._request({"number": normalized})
        results = payload.get("results") or []
        if not results:
            return None
        return Provider.from_api(results[0])

    def search(
        self,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        state: Optional[str] = None,
        taxonomy_description: Optional[str] = None,
        organization_name: Optional[str] = None,
        limit: int = 10,
    ) -> list[Provider]:
        """Search the registry by demographic criteria.

        At least one search criterion must be supplied. Returns a list of
        parsed providers (possibly empty).

        Raises
        ------
        ValueError
            If no criteria are supplied or ``limit`` is out of range.
        NPIRegistryError
            If the API request fails.
        """
        params: dict[str, Any] = {}
        if first_name:
            params["first_name"] = first_name
        if last_name:
            params["last_name"] = last_name
        if state:
            params["state"] = state
        if taxonomy_description:
            params["taxonomy_description"] = taxonomy_description
        if organization_name:
            params["organization_name"] = organization_name

        if not params:
            raise ValueError("search requires at least one criterion.")
        if not 1 <= limit <= MAX_LIMIT:
            raise ValueError(f"limit must be between 1 and {MAX_LIMIT}.")

        params["limit"] = limit
        payload = self._request(params)
        results = payload.get("results") or []
        return [Provider.from_api(record) for record in results]

    def _request(self, params: dict[str, Any]) -> dict[str, Any]:
        query = {"version": API_VERSION, **params}
        try:
            response = self._session.get(
                self.base_url, params=query, timeout=self.timeout
            )
            response.raise_for_status()
            payload = response.json()
        except requests.exceptions.RequestException as exc:
            raise NPIRegistryError(f"NPPES request failed: {exc}") from exc
        except ValueError as exc:  # JSON decode error
            raise NPIRegistryError(
                f"NPPES returned a non-JSON response: {exc}"
            ) from exc

        # NPPES signals query errors inside a 200 response via an "Errors" key.
        errors = payload.get("Errors")
        if errors:
            messages = "; ".join(
                err.get("description", str(err)) for err in errors
            )
            raise NPIRegistryError(f"NPPES query error: {messages}")
        return payload
