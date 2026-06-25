"""Tests for offline NPI validation."""

from __future__ import annotations

import pytest

from npi_verify.validation import is_valid_npi, validate_npi


@pytest.mark.parametrize(
    "npi",
    ["1234567893", "1245319599", "1003000126"],
)
def test_valid_npis_pass(npi: str) -> None:
    assert is_valid_npi(npi) is True
    assert validate_npi(npi) == npi


@pytest.mark.parametrize(
    "npi",
    [
        "1234567890",  # wrong checksum
        "123",  # too short
        "12345678901",  # too long
        "abcdefghij",  # non-numeric
        "",  # empty
        "123456789X",  # mixed
    ],
)
def test_invalid_npis_fail(npi: str) -> None:
    assert is_valid_npi(npi) is False


def test_validate_npi_raises_on_invalid() -> None:
    with pytest.raises(ValueError):
        validate_npi("0000000000")


def test_validate_npi_strips_whitespace() -> None:
    assert validate_npi("  1234567893  ") == "1234567893"


def test_is_valid_npi_rejects_non_string() -> None:
    assert is_valid_npi(1234567893) is False  # type: ignore[arg-type]
