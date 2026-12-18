"""Digital Evidence Acquisition & Preservation Manager."""

import shutil
import uuid
from pathlib import Path
from typing import Any

from app.config import settings
from app.core.hashing import compute_sha256_file, verify_file_integrity
from app.core.file_validator import validate_uploaded_file, FileValidationResult
from app.core.metadata_extractor import extract_metadata
from app.core.provenance_checker import check_c2pa_provenance


class EvidenceAcquisitionError(ValueError):
    """Raised when uploaded evidence fails validation."""


def acquire_evidence(filename: str, content: bytes) -> dict[str, Any]:
    """Validate, preserve original, create working copy, hash, and extract metadata."""
    settings.ensure_directories()
    validation: FileValidationResult = validate_uploaded_file(
        filename=filename,
        header=content[:64],
        size_bytes=len(content),
        max_size_mb=settings.max_upload_size_mb,
    )
    if not validation.is_valid:
        raise EvidenceAcquisitionError(validation.reason)

    evidence_id = f"EV-{uuid.uuid4().hex[:12].upper()}"
    safe_ext = Path(filename).suffix.lower() or f".{validation.detected_format}"
    original_path = settings.originals_dir / f"{evidence_id}{safe_ext}"
    working_path = settings.working_dir / f"{evidence_id}_work{safe_ext}"

    original_path.write_bytes(content)
    shutil.copy2(original_path, working_path)

    sha256_hash = compute_sha256_file(original_path)
    metadata = extract_metadata(working_path, validation.media_type)
    provenance = check_c2pa_provenance(original_path)

    return {
        "evidence_id": evidence_id,
        "original_filename": filename,
        "media_type": validation.media_type,
        "detected_format": validation.detected_format,
        "size_bytes": len(content),
        "sha256_hash": sha256_hash,
        "original_path": str(original_path),
        "working_path": str(working_path),
        "metadata": metadata,
        "provenance": provenance,
    }


def check_evidence_integrity(original_path: str, expected_sha256: str) -> dict[str, Any]:
    """Verify that the preserved original file has not been modified."""
    path = Path(original_path)
    if not path.exists():
        return {"intact": False, "reason": "Original evidence file is missing.", "actual_sha256": ""}
    intact, actual = verify_file_integrity(path, expected_sha256)
    return {
        "intact": intact,
        "expected_sha256": expected_sha256,
        "actual_sha256": actual,
        "reason": "SHA-256 verified." if intact else "WARNING: SHA-256 hash mismatch detected!",
    }
