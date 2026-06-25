"""Frozen dataclasses representing parsed NPPES NPI Registry records.

The NPPES API returns provider data that is public information published by
the Centers for Medicare and Medicaid Services (CMS). None of these fields
contain protected health information (PHI).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class Taxonomy:
    """A provider taxonomy (specialty) classification."""

    code: Optional[str]
    description: Optional[str]
    primary: bool
    state: Optional[str]
    license: Optional[str]

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "Taxonomy":
        return cls(
            code=data.get("code"),
            description=data.get("desc"),
            primary=bool(data.get("primary", False)),
            state=data.get("state"),
            license=data.get("license"),
        )


@dataclass(frozen=True)
class Address:
    """A provider mailing or practice-location address."""

    address_1: Optional[str]
    address_2: Optional[str]
    city: Optional[str]
    state: Optional[str]
    postal_code: Optional[str]
    country_code: Optional[str]
    telephone_number: Optional[str]
    address_purpose: Optional[str]

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "Address":
        return cls(
            address_1=data.get("address_1"),
            address_2=data.get("address_2"),
            city=data.get("city"),
            state=data.get("state"),
            postal_code=data.get("postal_code"),
            country_code=data.get("country_code"),
            telephone_number=data.get("telephone_number"),
            address_purpose=data.get("address_purpose"),
        )


@dataclass(frozen=True)
class Provider:
    """A parsed NPPES provider record.

    ``entity_type`` is "Individual" (NPI-1) or "Organization" (NPI-2).
    For organizations ``name`` is the organization name and ``credential``
    is ``None``.
    """

    npi: str
    entity_type: Optional[str]
    name: Optional[str]
    credential: Optional[str]
    taxonomy: Optional[Taxonomy]
    primary_address: Optional[Address]
    status: Optional[str]
    enumeration_date: Optional[str]

    @classmethod
    def from_api(cls, record: dict[str, Any]) -> "Provider":
        """Build a :class:`Provider` from a single NPPES result record."""
        basic = record.get("basic", {}) or {}
        entity_type_raw = record.get("enumeration_type")
        entity_type = {
            "NPI-1": "Individual",
            "NPI-2": "Organization",
        }.get(entity_type_raw, entity_type_raw)

        if entity_type == "Organization":
            name = basic.get("organization_name")
            credential = None
        else:
            name = _build_individual_name(basic)
            credential = basic.get("credential")

        taxonomies = record.get("taxonomies") or []
        taxonomy = _select_primary_taxonomy(taxonomies)

        addresses = record.get("addresses") or []
        primary_address = _select_location_address(addresses)

        return cls(
            npi=str(record.get("number", "")),
            entity_type=entity_type,
            name=name,
            credential=credential,
            taxonomy=taxonomy,
            primary_address=primary_address,
            status=basic.get("status"),
            enumeration_date=basic.get("enumeration_date"),
        )


def _build_individual_name(basic: dict[str, Any]) -> Optional[str]:
    parts = [
        basic.get("first_name"),
        basic.get("middle_name"),
        basic.get("last_name"),
    ]
    joined = " ".join(p for p in parts if p)
    return joined or None


def _select_primary_taxonomy(taxonomies: list[dict[str, Any]]) -> Optional[Taxonomy]:
    if not taxonomies:
        return None
    for tax in taxonomies:
        if tax.get("primary"):
            return Taxonomy.from_api(tax)
    return Taxonomy.from_api(taxonomies[0])


def _select_location_address(addresses: list[dict[str, Any]]) -> Optional[Address]:
    if not addresses:
        return None
    for addr in addresses:
        if addr.get("address_purpose") == "LOCATION":
            return Address.from_api(addr)
    return Address.from_api(addresses[0])
