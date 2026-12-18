"""Tests for cryptographic hashing and integrity verification."""

from pathlib import Path
from app.core.hashing import compute_sha256_bytes, compute_sha256_file, verify_file_integrity


def test_sha256_file_and_integrity(tmp_path: Path):
    sample = tmp_path / "sample.bin"
    payload = b"DeepShield forensic evidence payload"
    sample.write_bytes(payload)

    expected = compute_sha256_bytes(payload)
    assert compute_sha256_file(sample) == expected

    intact, actual = verify_file_integrity(sample, expected)
    assert intact is True
    assert actual == expected

    # Tamper with file
    sample.write_bytes(b"Tampered payload")
    intact_after, _ = verify_file_integrity(sample, expected)
    assert intact_after is False
