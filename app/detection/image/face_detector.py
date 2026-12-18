"""Face detection and facial-region forensic analysis using OpenCV Haar cascades."""

from pathlib import Path
import cv2
import numpy as np

MODEL_NAME = "DeepShield-FaceRegion"
MODEL_VERSION = "1.0.0"

_CASCADE_PATH = getattr(getattr(cv2, "data", None), "haarcascades", "") + "haarcascade_frontalface_default.xml"


def detect_and_analyze_faces(rgb: np.ndarray, output_dir: Path | None = None, prefix: str = "face") -> dict:
    """Detect faces, optionally save crops, and compare face vs background sharpness."""
    if not hasattr(cv2, "CascadeClassifier") or not Path(_CASCADE_PATH).exists():
        return {
            "model_name": MODEL_NAME,
            "model_version": MODEL_VERSION,
            "faces_detected": 0,
            "face_boxes": [],
            "crop_paths": [],
            "raw_score": 0.5,
            "reliability": 0.2,
            "note": "Face cascade classifier unavailable in current OpenCV build; abstaining with low reliability.",
        }

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    cascade = cv2.CascadeClassifier(_CASCADE_PATH)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))

    face_boxes = [[int(x), int(y), int(w), int(h)] for (x, y, w, h) in faces]
    crop_paths: list[str] = []

    if len(face_boxes) == 0:
        return {
            "model_name": MODEL_NAME,
            "model_version": MODEL_VERSION,
            "faces_detected": 0,
            "face_boxes": [],
            "crop_paths": [],
            "raw_score": 0.5,
            "reliability": 0.2,
            "note": "No frontal face detected; face-region detector abstains with low reliability.",
        }

    # Compare Laplacian sharpness inside the primary face vs the rest of the image
    x, y, w, h = face_boxes[0]
    face_roi = gray[y : y + h, x : x + w]
    face_sharpness = float(cv2.Laplacian(face_roi, cv2.CV_64F).var())
    global_sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var()) + 1e-5
    sharpness_ratio = face_sharpness / global_sharpness

    # Large mismatch between face sharpness and background sharpness is a classic blending cue
    mismatch = abs(1.0 - sharpness_ratio)
    raw_score = float(np.clip(0.2 + 0.4 * mismatch, 0.05, 0.95))

    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        for idx, (fx, fy, fw, fh) in enumerate(face_boxes[:3]):
            crop = rgb[fy : fy + fh, fx : fx + fw]
            crop_path = output_dir / f"{prefix}_crop_{idx}.png"
            cv2.imwrite(str(crop_path), cv2.cvtColor(crop, cv2.COLOR_RGB2BGR))
            crop_paths.append(str(crop_path))

    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "faces_detected": len(face_boxes),
        "face_boxes": face_boxes,
        "crop_paths": crop_paths,
        "raw_score": round(raw_score, 4),
        "reliability": 0.85,
        "face_sharpness": round(face_sharpness, 3),
        "global_sharpness": round(global_sharpness, 3),
    }
