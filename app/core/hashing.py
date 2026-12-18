"""Cryptographic hashing utilities for digital evidence integrity."""

import hashlib
from pathlib import Path

CHUNK_SIZE = 1024 * 1024  # 1 MiB


def compute_sha256_bytes(data: bytes) -> str:
    """Compute SHA-256 hex digest from raw bytes."""
    return hashlib.sha256(data).hexdigest()


def compute_sha256_file(file_path: Path) -> str:
    """Compute SHA-256 hex digest of a file on disk."""
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def verify_file_integrity(file_path: Path, expected_sha256: str) -> tuple[bool, str]:
    """Recompute SHA-256 and compare against expected digest."""
    actual = compute_sha256_file(file_path)
    return actual == expected_sha256, actual
