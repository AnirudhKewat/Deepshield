"""Video-level deepfake detection orchestrating frame sampling and temporal analysis."""

from pathlib import Path
import numpy as np
from app.detection.video.frame_extractor import extract_sampled_frames
from app.detection.video.temporal_analyzer import analyze_temporal_consistency
from app.detection.video.lip_sync_analyzer import analyze_lip_sync_consistency
from app.detection.image.frequency_detector import analyze_frequency
from app.detection.image.face_detector import detect_and_analyze_faces


def analyze_video(video_path: Path, artifacts_dir: Path, evidence_id: str) -> dict:
    """Run frame sampling, per-frame frequency/face checks, and temporal analysis."""
    frames = extract_sampled_frames(video_path, artifacts_dir, prefix=f"{evidence_id}_frame", max_frames=10)
    if not frames:
        raise ValueError("No frames could be extracted from the video.")

    frame_results: list[dict] = []
    freq_scores: list[float] = []
    face_scores: list[float] = []
    face_detected_count = 0

    for f in frames:
        freq = analyze_frequency(f["rgb"])
        face = detect_and_analyze_faces(f["rgb"])
        freq_scores.append(freq["raw_score"])
        if face["faces_detected"] > 0:
            face_detected_count += 1
            face_scores.append(face["raw_score"])
        frame_results.append(
            {
                "frame_index": f["frame_index"],
                "timestamp_sec": f["timestamp_sec"],
                "file_path": f["file_path"],
                "freq_score": freq["raw_score"],
                "faces_detected": face["faces_detected"],
                "face_score": face["raw_score"] if face["faces_detected"] > 0 else None,
            }
        )

    temporal = analyze_temporal_consistency(frames)
    lip_sync = analyze_lip_sync_consistency(video_path, has_audio_stream=False)

    return {
        "frames_analyzed": len(frames),
        "frame_results": frame_results,
        "mean_freq_score": round(float(np.mean(freq_scores)), 4),
        "mean_face_score": round(float(np.mean(face_scores)), 4) if face_scores else 0.5,
        "face_reliability": 0.85 if face_detected_count > 0 else 0.2,
        "temporal": temporal,
        "lip_sync": lip_sync,
    }
