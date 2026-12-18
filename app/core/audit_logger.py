"""Tamper-evident audit logging helper."""

from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database.models import AuditLog


def record_audit_event(
    db: Session,
    action: str,
    actor: str = "investigator",
    case_id: str | None = None,
    evidence_id: str | None = None,
    details: str = "",
) -> AuditLog:
    """Persist an audit log entry for evidence access or analysis operations."""
    entry = AuditLog(
        case_id=case_id,
        evidence_id=evidence_id,
        actor=actor,
        action=action,
        details=details,
        created_at=datetime.now(timezone.utc),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
