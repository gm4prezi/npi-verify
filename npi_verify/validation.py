"""NPI number validation.

An NPI is a 10-digit number. The tenth digit is a checksum computed with
the Luhn algorithm applied to the 9-digit identifier prefixed with the
constant ``80840`` (the ISO 7812 issuer prefix CMS assigns to NPIs). This
matches the validation NPPES itself performs.
"""

from __future__ import annotations

import re

_NPI_RE = re.compile(r"^\d{10}$")
_NPI_PREFIX = "80840"


def is_valid_npi(npi: str) -> bool:
    """Return ``True`` if ``npi`` is a structurally valid 10-digit NPI.

    Validation is purely offline: format check plus the Luhn checksum over
    the ``80840``-prefixed identifier.
    """
    if not isinstance(npi, str) or not _NPI_RE.match(npi):
        return False
    return _luhn_is_valid(_NPI_PREFIX + npi)


def validate_npi(npi: str) -> str:
    """Return the normalized NPI string, or raise ``ValueError`` if invalid."""
    candidate = npi.strip() if isinstance(npi, str) else str(npi)
    if not is_valid_npi(candidate):
        raise ValueError(
            f"Invalid NPI: {npi!r}. An NPI must be 10 digits with a valid "
            "Luhn checksum."
        )
    return candidate


def _luhn_is_valid(number: str) -> bool:
    total = 0
    # Process digits right to left; double every second digit.
    for index, char in enumerate(reversed(number)):
        digit = ord(char) - ord("0")
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0
