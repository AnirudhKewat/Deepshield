"""Case management API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import repository as repo
from app.core.audit_logger import record_audit_event

router = APIRouter(prefix="/api/cases", tags=["cases"])


class CaseCreateRequest(BaseModel):
    title: str
    description: str = ""
    investigator: str = "Lead Investigator"
    notes: str = ""


class CaseCloseRequest(BaseModel):
    disposition: str
    closing_notes: str
    investigator: str = "Lead Investigator"


@router.post("")
def create_case_endpoint(payload: CaseCreateRequest, db: Session = Depends(get_db)):
    case = repo.create_case(
        db=db,
        title=payload.title,
        description=payload.description,
        investigator=payload.investigator,
        notes=payload.notes,
    )
    record_audit_event(db, "CASE_CREATED", actor=payload.investigator, case_id=case.id)
    return {
        "id": case.id,
        "title": case.title,
        "description": case.description,
        "investigator": case.investigator,
        "status": case.status,
        "created_at": case.created_at.isoformat(),
    }


@router.get("")
def list_cases_endpoint(db: Session = Depends(get_db)):
    cases = repo.list_cases(db)
    return [
        {
            "id": c.id,
            "title": c.title,
            "investigator": c.investigator,
            "status": c.status,
            "evidence_count": len(c.evidence_files),
            "created_at": c.created_at.isoformat(),
        }
        for c in cases
    ]


@router.get("/{case_id}")
def get_case_endpoint(case_id: str, db: Session = Depends(get_db)):
    case = repo.get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    return {
        "id": case.id,
        "title": case.title,
        "description": case.description,
        "investigator": case.investigator,
        "notes": case.notes,
        "status": case.status,
        "created_at": case.created_at.isoformat(),
        "evidence_files": [
            {
                "id": ev.id,
                "original_filename": ev.original_filename,
                "media_type": ev.media_type,
                "sha256_hash": ev.sha256_hash,
                "uploaded_at": ev.uploaded_at.isoformat(),
            }
            for ev in case.evidence_files
        ],
        "audit_logs": [
            {
                "id": al.id,
                "action": al.action,
                "actor": al.actor,
                "details": al.details,
                "created_at": al.created_at.isoformat(),
            }
            for al in repo.list_audit_logs(db, case.id)
        ],
    }


@router.post("/{case_id}/close")
def close_case_endpoint(case_id: str, payload: CaseCloseRequest, db: Session = Depends(get_db)):
    case = repo.get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    if case.status == "closed":
        raise HTTPException(status_code=400, detail="Case is already closed.")
    if not payload.closing_notes.strip():
        raise HTTPException(status_code=400, detail="Closing notes are required to close a case.")

    case.status = "closed"
    closure_line = f"\n[CLOSED — {payload.disposition}] {payload.closing_notes.strip()}"
    case.notes = (case.notes or "") + closure_line
    db.commit()
    db.refresh(case)
    record_audit_event(
        db,
        "CASE_CLOSED",
        actor=payload.investigator,
        case_id=case.id,
        details=f"Disposition={payload.disposition} | Notes={payload.closing_notes.strip()}",
    )
    return {"id": case.id, "status": case.status, "disposition": payload.disposition}


@router.post("/{case_id}/reopen")
def reopen_case_endpoint(case_id: str, db: Session = Depends(get_db)):
    case = repo.get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    case.status = "open"
    db.commit()
    db.refresh(case)
    record_audit_event(db, "CASE_REOPENED", case_id=case.id, details="Case reopened for further review.")
    return {"id": case.id, "status": case.status}
