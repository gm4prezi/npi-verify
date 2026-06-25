"""An MCP server exposing the NPPES NPI Registry over stdio.

Run directly (``python -m npi_verify.mcp_server``) or via the installed
``npi-verify-mcp`` entry point. All data served is public CMS provider data
and contains no protected health information (PHI).
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

from .client import NPIClient, NPIRegistryError
from .models import Provider

mcp = FastMCP("npi-verify")
_client = NPIClient()


def _provider_to_dict(provider: Provider) -> dict[str, Any]:
    return asdict(provider)


@mcp.tool()
def lookup_npi(number: str) -> dict[str, Any]:
    """Look up a single healthcare provider by their 10-digit NPI number.

    Returns the provider record from the public CMS NPPES registry, or a
    not-found marker if no provider has that NPI. The NPI is validated
    offline before any network call.
    """
    try:
        provider = _client.lookup_npi(number)
    except ValueError as exc:
        return {"error": "invalid_npi", "message": str(exc)}
    except NPIRegistryError as exc:
        return {"error": "registry_error", "message": str(exc)}

    if provider is None:
        return {"found": False, "npi": number}
    return {"found": True, "provider": _provider_to_dict(provider)}


@mcp.tool()
def search_providers(
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    state: Optional[str] = None,
    taxonomy_description: Optional[str] = None,
    organization_name: Optional[str] = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Search the public CMS NPPES registry for healthcare providers.

    Supply at least one criterion (name, two-letter state, taxonomy
    description such as "Internal Medicine", or organization name). Returns
    a list of matching public provider records.
    """
    try:
        providers = _client.search(
            first_name=first_name,
            last_name=last_name,
            state=state,
            taxonomy_description=taxonomy_description,
            organization_name=organization_name,
            limit=limit,
        )
    except ValueError as exc:
        return {"error": "invalid_query", "message": str(exc)}
    except NPIRegistryError as exc:
        return {"error": "registry_error", "message": str(exc)}

    return {
        "count": len(providers),
        "providers": [_provider_to_dict(p) for p in providers],
    }


def main() -> None:
    """Entry point: run the MCP server over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
