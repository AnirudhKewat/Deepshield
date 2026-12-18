"""SQLAlchemy ORM models matching the DeepShield forensic schema."""

from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database.connection import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True)
    username = Column(String(64), unique=True, nullable=False)
    role = Column(String(32), default="investigator")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Case(Base):
    __tablename__ = "cases"
    id = Column(String(36), primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="")
    investigator = Column(String(128), default="Lead Investigator")
    notes = Column(Text, default="")
    status = Column(String(32), default="open")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    evidence_files = relationship("EvidenceFile", back_populates="case", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="case", cascade="all, delete-orphan")


class EvidenceFile(Base):
    __tablename__ = "evidence_files"
    id = Column(String(36), primary_key=True)
    case_id = Column(String(36), ForeignKey("cases.id"), nullable=False)
    original_filename = Column(String(255), nullable=False)
    media_type = Column(String(32), nullable=False)
    detected_format = Column(String(32), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    sha256_hash = Column(String(64), nullable=False)
    original_path = Column(String(512), nullable=False)
    working_path = Column(String(512), nullable=False)
    metadata_json = Column(JSON, default=dict)
    provenance_json = Column(JSON, default=dict)
    uploaded_at = Column(DateTime(timezone=True), default=utcnow)

    case = relationship("Case", back_populates="evidence_files")
    analysis_jobs = relationship("AnalysisJob", back_populates="evidence", cascade="all, delete-orphan")
    artifacts = relationship("EvidenceArtifact", back_populates="evidence", cascade="all, delete-orphan")


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"
    id = Column(String(36), primary_key=True)
    evidence_id = Column(String(36), ForeignKey("evidence_files.id"), nullable=False)
    modality = Column(String(32), nullable=False)
    status = Column(String(32), default="queued")  # queued, running, completed, failed, inconclusive
    overall_label = Column(String(64), default="PENDING")
    fused_score = Column(Float, nullable=True)
    uncertainty = Column(Float, nullable=True)
    summary = Column(Text, default="")
    limitations = Column(Text, default="")
    error_message = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    evidence = relationship("EvidenceFile", back_populates="analysis_jobs")
    model_runs = relationship("ModelRun", back_populates="job", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="job", cascade="all, delete-orphan")


class ModelRun(Base):
    __tablename__ = "model_runs"
    id = Column(String(36), primary_key=True)
    job_id = Column(String(36), ForeignKey("analysis_jobs.id"), nullable=False)
    model_name = Column(String(128), nullable=False)
    model_version = Column(String(64), nullable=False)
    raw_score = Column(Float, nullable=False)
    calibrated_score = Column(Float, nullable=False)
    reliability = Column(Float, default=1.0)
    preprocessing_info = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    job = relationship("AnalysisJob", back_populates="model_runs")


class Finding(Base):
    __tablename__ = "findings"
    id = Column(String(36), primary_key=True)
    job_id = Column(String(36), ForeignKey("analysis_jobs.id"), nullable=False)
    category = Column(String(64), nullable=False)
    severity = Column(String(32), nullable=False)  # low, medium, high, info
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    details_json = Column(JSON, default=dict)

    job = relationship("AnalysisJob", back_populates="findings")


class EvidenceArtifact(Base):
    __tablename__ = "evidence_artifacts"
    id = Column(String(36), primary_key=True)
    evidence_id = Column(String(36), ForeignKey("evidence_files.id"), nullable=False)
    artifact_type = Column(String(64), nullable=False)  # heatmap, face_crop, frame, spectrogram
    file_path = Column(String(512), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    evidence = relationship("EvidenceFile", back_populates="artifacts")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(String(36), nullable=True)
    evidence_id = Column(String(36), nullable=True)
    actor = Column(String(128), default="investigator")
    action = Column(String(128), nullable=False)
    details = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Report(Base):
    __tablename__ = "reports"
    id = Column(String(36), primary_key=True)
    case_id = Column(String(36), ForeignKey("cases.id"), nullable=False)
    file_path = Column(String(512), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    case = relationship("Case", back_populates="reports")
