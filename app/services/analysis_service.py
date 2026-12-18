"""Forensic analysis orchestration service for image, video, and audio evidence."""

from pathlib import Path
from sqlalchemy.orm import Session

from app.config import settings
from app.core.audit_logger import record_audit_event
from app.database import repository as repo
from app.database.models import EvidenceFile, AnalysisJob
from app.detection.image.image_preprocessor import load_image_rgb, assess_image_quality
from app.detection.image.spatial_detector import analyze_spatial
from app.detection.image.frequency_detector import analyze_frequency
from app.detection.image.face_detector import detect_and_analyze_faces
from app.detection.video.video_detector import analyze_video
from app.detection.audio.speech_detector import analyze_audio
from app.detection.fusion.evidence_fusion import ModalityEvidence, fuse_evidence
from app.explainability.gradcam import generate_attribution_heatmap
from app.explainability.visual_evidence import build_finding_item


def run_image_analysis(db: Session, evidence: EvidenceFile) -> AnalysisJob:
    """Execute image forensic detectors, generate heatmaps/crops, and fuse via EAMF."""
    job = repo.create_analysis_job(db, evidence.id, "image")
    try:
        work_path = Path(evidence.working_path)
        rgb = load_image_rgb(work_path)
        quality = assess_image_quality(rgb)

        spatial = analyze_spatial(work_path)
        freq = analyze_frequency(rgb)
        face = detect_and_analyze_faces(rgb, output_dir=settings.artifacts_dir, prefix=evidence.id)

        heatmap_path = settings.artifacts_dir / f"{evidence.id}_heatmap.png"
        generate_attribution_heatmap(rgb, spatial["ela_map"], heatmap_path)
        repo.add_artifact(
            db, evidence.id, "heatmap", str(heatmap_path), "Spatial ELA attribution overlay"
        )
        for crop_path in face.get("crop_paths", []):
            repo.add_artifact(db, evidence.id, "face_crop", crop_path, "Detected facial region crop")

        evidences = [
            ModalityEvidence(
                model_name=spatial["model_name"],
                model_version=spatial["model_version"],
                raw_score=spatial["raw_score"],
                reliability=quality["reliability"],
                preprocessing_info=quality,
            ),
            ModalityEvidence(
                model_name=freq["model_name"],
                model_version=freq["model_version"],
                raw_score=freq["raw_score"],
                reliability=quality["reliability"],
                preprocessing_info={"hf_ratio": freq["hf_ratio"]},
            ),
            ModalityEvidence(
                model_name=face["model_name"],
                model_version=face["model_version"],
                raw_score=face["raw_score"],
                reliability=face["reliability"],
                preprocessing_info={"faces_detected": face["faces_detected"]},
            ),
        ]

        fused = fuse_evidence(evidences)
        findings = [
            build_finding_item(
                "spatial",
                "high" if spatial["raw_score"] > 0.65 else "low",
                "Spatial ELA Residual Analysis",
                f"Mean ELA={spatial['mean_ela']}, Std={spatial['std_ela']}, Score={spatial['raw_score']}.",
                {"mean_ela": spatial["mean_ela"], "std_ela": spatial["std_ela"]},
            ),
            build_finding_item(
                "frequency",
                "medium" if freq["raw_score"] > 0.60 else "low",
                "2D FFT Frequency Spectrum",
                f"High-to-low frequency ratio={freq['hf_ratio']}, Score={freq['raw_score']}.",
                {"hf_ratio": freq["hf_ratio"]},
            ),
            build_finding_item(
                "face",
                "info" if face["faces_detected"] == 0 else ("medium" if face["raw_score"] > 0.6 else "low"),
                "Facial Region Analysis",
                f"Faces detected={face['faces_detected']}. {face.get('note', '')}",
                {"faces_detected": face["faces_detected"]},
            ),
        ]

        repo.complete_analysis_job(
            db=db,
            job=job,
            status="inconclusive" if fused["overall_label"] == "INCONCLUSIVE" else "completed",
            overall_label=fused["overall_label"],
            fused_score=fused["fused_score"],
            uncertainty=fused["uncertainty"],
            summary=fused["summary"],
            limitations=fused["limitations"],
            model_runs=fused["calibrated_runs"],
            findings=findings,
        )
        record_audit_event(db, "IMAGE_ANALYSIS_COMPLETED", case_id=evidence.case_id, evidence_id=evidence.id)
        return job
    except Exception as exc:
        job.status = "failed"
        job.error_message = str(exc)
        db.commit()
        db.refresh(job)
        record_audit_event(
            db, "IMAGE_ANALYSIS_FAILED", case_id=evidence.case_id, evidence_id=evidence.id, details=str(exc)
        )
        return job


def run_video_analysis(db: Session, evidence: EvidenceFile) -> AnalysisJob:
    """Execute video frame sampling, temporal analysis, and EAMF fusion."""
    job = repo.create_analysis_job(db, evidence.id, "video")
    try:
        res = analyze_video(Path(evidence.working_path), settings.artifacts_dir, evidence.id)
        for fr in res["frame_results"]:
            repo.add_artifact(
                db,
                evidence.id,
                "frame",
                fr["file_path"],
                f"Frame {fr['frame_index']} at {fr['timestamp_sec']}s",
            )

        temporal = res["temporal"]
        evidences = [
            ModalityEvidence("DeepShield-VideoFreq", "1.0.0", res["mean_freq_score"], 0.80),
            ModalityEvidence("DeepShield-VideoFace", "1.0.0", res["mean_face_score"], res["face_reliability"]),
            ModalityEvidence(
                temporal["model_name"],
                temporal["model_version"],
                temporal["raw_score"],
                temporal["reliability"],
            ),
        ]
        fused = fuse_evidence(evidences, missing_modalities=["audio_stream"])
        findings = [
            build_finding_item(
                "temporal",
                "medium" if temporal["suspicious_intervals"] else "low",
                "Temporal Frame-to-Frame Consistency",
                f"Analyzed {res['frames_analyzed']} frames; suspicious intervals={len(temporal['suspicious_intervals'])}.",
                {"suspicious_intervals": temporal["suspicious_intervals"], "frame_results": res["frame_results"]},
            ),
            build_finding_item(
                "lip_sync",
                "info",
                "Audio-Visual Synchronization",
                res["lip_sync"]["note"],
                res["lip_sync"],
            ),
        ]

        repo.complete_analysis_job(
            db=db,
            job=job,
            status="inconclusive" if fused["overall_label"] == "INCONCLUSIVE" else "completed",
            overall_label=fused["overall_label"],
            fused_score=fused["fused_score"],
            uncertainty=fused["uncertainty"],
            summary=fused["summary"],
            limitations=fused["limitations"],
            model_runs=fused["calibrated_runs"],
            findings=findings,
        )
        record_audit_event(db, "VIDEO_ANALYSIS_COMPLETED", case_id=evidence.case_id, evidence_id=evidence.id)
        return job
    except Exception as exc:
        job.status = "failed"
        job.error_message = str(exc)
        db.commit()
        db.refresh(job)
        return job


def run_audio_analysis(db: Session, evidence: EvidenceFile) -> AnalysisJob:
    """Execute audio anti-spoofing analysis and spectrogram generation."""
    job = repo.create_analysis_job(db, evidence.id, "audio")
    try:
        res = analyze_audio(Path(evidence.working_path), settings.artifacts_dir, evidence.id)
        if res.get("spectrogram_path"):
            repo.add_artifact(
                db, evidence.id, "spectrogram", res["spectrogram_path"], "STFT Log-Spectrogram"
            )

        evidences = [
            ModalityEvidence(
                res["model_name"],
                res["model_version"],
                res["raw_score"],
                res["reliability"],
            )
        ]
        fused = fuse_evidence(evidences, missing_modalities=["visual_stream"])
        findings = [
            build_finding_item(
                "audio_spectral",
                "medium" if res["raw_score"] > 0.6 else "low",
                "Segment-Level Spectral Anti-Spoofing",
                f"Evaluated {len(res['segments'])} audio segments. {res.get('note', '')}",
                {"segments": res["segments"]},
            )
        ]

        repo.complete_analysis_job(
            db=db,
            job=job,
            status="inconclusive" if fused["overall_label"] == "INCONCLUSIVE" else "completed",
            overall_label=fused["overall_label"],
            fused_score=fused["fused_score"],
            uncertainty=fused["uncertainty"],
            summary=fused["summary"],
            limitations=fused["limitations"],
            model_runs=fused["calibrated_runs"],
            findings=findings,
        )
        record_audit_event(db, "AUDIO_ANALYSIS_COMPLETED", case_id=evidence.case_id, evidence_id=evidence.id)
        return job
    except Exception as exc:
        job.status = "failed"
        job.error_message = str(exc)
        db.commit()
        db.refresh(job)
        return job
