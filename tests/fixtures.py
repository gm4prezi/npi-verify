"""Synthetic NPPES-shaped responses for unit tests.

These payloads mirror the structure of real NPPES API responses but contain
no real provider data. NPIs used here are syntactically valid (correct Luhn
checksum) test values.
"""

from __future__ import annotations

from typing import Any

# Valid NPI checksums (verified offline via the Luhn-with-80840-prefix rule).
INDIVIDUAL_NPI = "1234567893"
ORGANIZATION_NPI = "1245319599"
NOT_FOUND_NPI = "1003000126"


def individual_response() -> dict[str, Any]:
    return {
        "result_count": 1,
        "results": [
            {
                "number": INDIVIDUAL_NPI,
                "enumeration_type": "NPI-1",
                "basic": {
                    "first_name": "Jordan",
                    "middle_name": "A",
                    "last_name": "Rivera",
                    "credential": "MD",
                    "status": "A",
                    "enumeration_date": "2008-05-23",
                },
                "taxonomies": [
                    {
                        "code": "207R00000X",
                        "desc": "Internal Medicine",
                        "primary": True,
                        "state": "GA",
                        "license": "GA12345",
                    },
                    {
                        "code": "207Q00000X",
                        "desc": "Family Medicine",
                        "primary": False,
                        "state": "GA",
                        "license": None,
                    },
                ],
                "addresses": [
                    {
                        "address_purpose": "MAILING",
                        "address_1": "PO BOX 1",
                        "city": "ATLANTA",
                        "state": "GA",
                        "postal_code": "30301",
                        "country_code": "US",
                        "telephone_number": "404-555-0100",
                    },
                    {
                        "address_purpose": "LOCATION",
                        "address_1": "123 PEACHTREE ST",
                        "address_2": "SUITE 400",
                        "city": "ATLANTA",
                        "state": "GA",
                        "postal_code": "30303",
                        "country_code": "US",
                        "telephone_number": "404-555-0199",
                    },
                ],
            }
        ],
    }


def organization_response() -> dict[str, Any]:
    return {
        "result_count": 1,
        "results": [
            {
                "number": ORGANIZATION_NPI,
                "enumeration_type": "NPI-2",
                "basic": {
                    "organization_name": "EXAMPLE HEALTH CLINIC LLC",
                    "status": "A",
                    "enumeration_date": "2012-01-10",
                },
                "taxonomies": [
                    {
                        "code": "261QP2300X",
                        "desc": "Primary Care Clinic",
                        "primary": True,
                        "state": "GA",
                        "license": None,
                    }
                ],
                "addresses": [
                    {
                        "address_purpose": "LOCATION",
                        "address_1": "500 MAIN ST",
                        "city": "LAWRENCEVILLE",
                        "state": "GA",
                        "postal_code": "30043",
                        "country_code": "US",
                        "telephone_number": "770-555-0123",
                    }
                ],
            }
        ],
    }


def empty_response() -> dict[str, Any]:
    return {"result_count": 0, "results": []}


def search_response() -> dict[str, Any]:
    return {
        "result_count": 2,
        "results": [
            individual_response()["results"][0],
            organization_response()["results"][0],
        ],
    }


def error_response() -> dict[str, Any]:
    return {
        "Errors": [
            {
                "description": "Criteria is required and cannot be all blank.",
                "field": "number",
                "number": "01",
            }
        ]
    }
