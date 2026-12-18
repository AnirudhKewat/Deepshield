"""Evidence upload, retrieval, and integrity verification endpoints."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import repository as repo
from app.core.evidence_manager import acquire_evidence, check_evidence_integrity, EvidenceAcquisitionError
from app.core.audit_logger import record_audit_event

router = APIRouter(prefix="/api/evidence", tags=["evidence"])


@router.post("/upload")
async def upload_evidence_endpoint(
    case_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    case = repo.get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")

    content = await file.read()
    try:
        acquired = acquire_evidence(file.filename or "upload.bin", content)
    except EvidenceAcquisitionError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    ev = repo.create_evidence_record(db, case_id, acquired)
    record_audit_event(
        db,
        "EVIDENCE_UPLOADED",
        case_id=case_id,
        evidence_id=ev.id,
        details=f"SHA-256={ev.sha256_hash}",
    )
    return {
        "id": ev.id,
        "case_id": ev.case_id,
        "original_filename": ev.original_filename,
        "media_type": ev.media_type,
        "detected_format": ev.detected_format,
        "size_bytes": ev.size_bytes,
        "sha256_hash": ev.sha256_hash,
        "metadata": ev.metadata_json,
        "provenance": ev.provenance_json,
    }


@router.get("/{evidence_id}")
def get_evidence_endpoint(evidence_id: str, db: Session = Depends(get_db)):
    ev = repo.get_evidence(db, evidence_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Evidence not found.")
    integrity = check_evidence_integrity(ev.original_path, ev.sha256_hash)
    return {
        "id": ev.id,
        "case_id": ev.case_id,
        "original_filename": ev.original_filename,
        "media_type": ev.media_type,
        "detected_format": ev.detected_format,
        "size_bytes": ev.size_bytes,
        "sha256_hash": ev.sha256_hash,
        "integrity": integrity,
        "metadata": ev.metadata_json,
        "provenance": ev.provenance_json,
        "artifacts": [
            {"id": a.id, "type": a.artifact_type, "file_path": a.file_path, "description": a.description}
            for a in ev.artifacts
        ],
    }
