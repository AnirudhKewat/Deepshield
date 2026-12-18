"""Forensic analysis, job status, findings, and PDF report endpoints."""

from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import repository as repo
from app.database.models import AnalysisJob, Report
from app.services.analysis_service import run_image_analysis, run_video_analysis, run_audio_analysis
from app.services.report_service import generate_case_pdf_report
from app.core.audit_logger import record_audit_event

router = APIRouter(prefix="/api", tags=["analysis"])


def _serialize_job(job: AnalysisJob) -> dict:
    return {
        "job_id": job.id,
        "evidence_id": job.evidence_id,
        "modality": job.modality,
        "status": job.status,
        "overall_label": job.overall_label,
        "fused_score": job.fused_score,
        "uncertainty": job.uncertainty,
        "summary": job.summary,
        "limitations": job.limitations,
        "error_message": job.error_message,
        "model_runs": [
            {
                "model_name": mr.model_name,
                "model_version": mr.model_version,
                "raw_score": mr.raw_score,
                "calibrated_score": mr.calibrated_score,
                "reliability": mr.reliability,
            }
            for mr in job.model_runs
        ],
        "findings": [
            {
                "category": f.category,
                "severity": f.severity,
                "title": f.title,
                "description": f.description,
                "details": f.details_json,
            }
            for f in job.findings
        ],
    }


@router.post("/analyze/image/{evidence_id}")
def analyze_image_endpoint(evidence_id: str, db: Session = Depends(get_db)):
    ev = repo.get_evidence(db, evidence_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Evidence not found.")
    if ev.media_type != "image":
        raise HTTPException(status_code=400, detail="Evidence is not an image.")
    job = run_image_analysis(db, ev)
    return _serialize_job(job)


@router.post("/analyze/video/{evidence_id}")
def analyze_video_endpoint(evidence_id: str, db: Session = Depends(get_db)):
    ev = repo.get_evidence(db, evidence_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Evidence not found.")
    if ev.media_type != "video":
        raise HTTPException(status_code=400, detail="Evidence is not a video.")
    job = run_video_analysis(db, ev)
    return _serialize_job(job)


@router.post("/analyze/audio/{evidence_id}")
def analyze_audio_endpoint(evidence_id: str, db: Session = Depends(get_db)):
    ev = repo.get_evidence(db, evidence_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Evidence not found.")
    if ev.media_type != "audio":
        raise HTTPException(status_code=400, detail="Evidence is not an audio recording.")
    job = run_audio_analysis(db, ev)
    return _serialize_job(job)


@router.get("/jobs/{job_id}")
def get_job_endpoint(job_id: str, db: Session = Depends(get_db)):
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Analysis job not found.")
    return _serialize_job(job)


@router.get("/findings/{evidence_id}")
def get_findings_endpoint(evidence_id: str, db: Session = Depends(get_db)):
    jobs = db.query(AnalysisJob).filter(AnalysisJob.evidence_id == evidence_id).all()
    return [_serialize_job(j) for j in jobs]


@router.post("/reports/{case_id}")
def generate_report_endpoint(case_id: str, db: Session = Depends(get_db)):
    case = repo.get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    pdf_path = generate_case_pdf_report(case)
    report = repo.create_report_record(db, case_id, str(pdf_path))
    record_audit_event(db, "REPORT_GENERATED", case_id=case_id, details=f"Report={report.id}")
    return {"report_id": report.id, "case_id": case_id, "file_path": report.file_path}


@router.get("/reports/{case_id}")
def download_report_endpoint(case_id: str, db: Session = Depends(get_db)):
    report = (
        db.query(Report).filter(Report.case_id == case_id).order_by(Report.created_at.desc()).first()
    )
    if not report or not Path(report.file_path).exists():
        raise HTTPException(status_code=404, detail="Report not found. Generate it first.")
    return FileResponse(report.file_path, media_type="application/pdf", filename=f"{case_id}_report.pdf")
