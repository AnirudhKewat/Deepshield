"""Repository helpers for cases, evidence, jobs, and reports."""

import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database.models import Case, EvidenceFile, AnalysisJob, ModelRun, Finding, EvidenceArtifact, Report, AuditLog


def create_case(db: Session, title: str, description: str = "", investigator: str = "Lead Investigator", notes: str = "") -> Case:
    case = Case(
        id=f"CASE-{uuid.uuid4().hex[:10].upper()}",
        title=title,
        description=description,
        investigator=investigator,
        notes=notes,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def list_cases(db: Session) -> list[Case]:
    return db.query(Case).order_by(Case.created_at.desc()).all()


def get_case(db: Session, case_id: str) -> Case | None:
    return db.query(Case).filter(Case.id == case_id).first()


def create_evidence_record(db: Session, case_id: str, acquired: dict) -> EvidenceFile:
    ev = EvidenceFile(
        id=acquired["evidence_id"],
        case_id=case_id,
        original_filename=acquired["original_filename"],
        media_type=acquired["media_type"],
        detected_format=acquired["detected_format"],
        size_bytes=acquired["size_bytes"],
        sha256_hash=acquired["sha256_hash"],
        original_path=acquired["original_path"],
        working_path=acquired["working_path"],
        metadata_json=acquired["metadata"],
        provenance_json=acquired["provenance"],
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev


def get_evidence(db: Session, evidence_id: str) -> EvidenceFile | None:
    return db.query(EvidenceFile).filter(EvidenceFile.id == evidence_id).first()


def create_analysis_job(db: Session, evidence_id: str, modality: str) -> AnalysisJob:
    job = AnalysisJob(
        id=f"JOB-{uuid.uuid4().hex[:10].upper()}",
        evidence_id=evidence_id,
        modality=modality,
        status="running",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def complete_analysis_job(
    db: Session,
    job: AnalysisJob,
    status: str,
    overall_label: str,
    fused_score: float | None,
    uncertainty: float | None,
    summary: str,
    limitations: str,
    model_runs: list[dict],
    findings: list[dict],
) -> AnalysisJob:
    job.status = status
    job.overall_label = overall_label
    job.fused_score = fused_score
    job.uncertainty = uncertainty
    job.summary = summary
    job.limitations = limitations
    job.completed_at = datetime.now(timezone.utc)

    for mr in model_runs:
        db.add(
            ModelRun(
                id=f"MR-{uuid.uuid4().hex[:10].upper()}",
                job_id=job.id,
                model_name=mr["model_name"],
                model_version=mr["model_version"],
                raw_score=mr["raw_score"],
                calibrated_score=mr["calibrated_score"],
                reliability=mr.get("reliability", 1.0),
                preprocessing_info=mr.get("preprocessing_info", {}),
            )
        )

    for fd in findings:
        db.add(
            Finding(
                id=f"FD-{uuid.uuid4().hex[:10].upper()}",
                job_id=job.id,
                category=fd["category"],
                severity=fd["severity"],
                title=fd["title"],
                description=fd["description"],
                details_json=fd.get("details_json", {}),
            )
        )

    db.commit()
    db.refresh(job)
    return job


def add_artifact(db: Session, evidence_id: str, artifact_type: str, file_path: str, description: str = "") -> EvidenceArtifact:
    artifact = EvidenceArtifact(
        id=f"ART-{uuid.uuid4().hex[:10].upper()}",
        evidence_id=evidence_id,
        artifact_type=artifact_type,
        file_path=file_path,
        description=description,
    )
    db.add(artifact)
    db.commit()
    db.refresh(artifact)
    return artifact


def create_report_record(db: Session, case_id: str, file_path: str) -> Report:
    report = Report(
        id=f"REP-{uuid.uuid4().hex[:10].upper()}",
        case_id=case_id,
        file_path=file_path,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def list_audit_logs(db: Session, case_id: str | None = None) -> list[AuditLog]:
    q = db.query(AuditLog)
    if case_id:
        q = q.filter(AuditLog.case_id == case_id)
    return q.order_by(AuditLog.created_at.desc()).all()
