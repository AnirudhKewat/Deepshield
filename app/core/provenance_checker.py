"""Digital provenance and C2PA Content Credentials inspection."""

from pathlib import Path
from typing import Any


def check_c2pa_provenance(file_path: Path) -> dict[str, Any]:
    """Inspect file for C2PA Content Credentials / JUMBF boxes.

    Note: Full cryptographic C2PA signature verification requires the `c2pa-python`
    SDK and trust-list certificates. Here we perform structural JUMBF/C2PA marker
    detection and report clearly when credentials are absent or unverified.
    """
    try:
        data = file_path.read_bytes()
    except Exception as exc:
        return {
            "status": "error",
            "has_c2pa": False,
            "verified": False,
            "summary": f"Could not read file for provenance check: {exc}",
        }

    has_c2pa_marker = b"c2pa" in data or b"jumb" in data
    if has_c2pa_marker:
        return {
            "status": "present_unverified",
            "has_c2pa": True,
            "verified": False,
            "summary": (
                "C2PA/JUMBF provenance markers detected, but cryptographic trust-chain "
                "verification requires c2pa-python and configured trust anchors."
            ),
        }

    return {
        "status": "unavailable",
        "has_c2pa": False,
        "verified": False,
        "summary": (
            "No C2PA Content Credentials found. Missing provenance does not establish "
            "that content is fake."
        ),
    }
