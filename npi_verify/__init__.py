"""npi-verify: a typed client and MCP server for the public NPPES NPI Registry.

The NPPES NPI Registry is a free, public, no-authentication CMS API that
returns public healthcare provider data. It contains no protected health
information (PHI).
"""

from __future__ import annotations

from .client import NPIClient, NPIRegistryError
from .models import Address, Provider, Taxonomy
from .validation import is_valid_npi, validate_npi

__version__ = "0.1.0"

__all__ = [
    "NPIClient",
    "NPIRegistryError",
    "Provider",
    "Address",
    "Taxonomy",
    "is_valid_npi",
    "validate_npi",
    "__version__",
]
