"""Structured visual evidence summary helpers."""

from typing import Any


def build_finding_item(
    category: str,
    severity: str,
    title: str,
    description: str,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "category": category,
        "severity": severity,
        "title": title,
        "description": description,
        "details_json": details or {},
    }
