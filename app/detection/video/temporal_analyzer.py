"""Temporal consistency analyzer across consecutive sampled video frames."""

import cv2
import numpy as np

MODEL_NAME = "DeepShield-TemporalFlow"
MODEL_VERSION = "1.0.0"


def analyze_temporal_consistency(frames: list[dict]) -> dict:
    """Measure frame-to-frame luminance/structural flicker across sampled frames."""
    if len(frames) < 2:
        return {
            "model_name": MODEL_NAME,
            "model_version": MODEL_VERSION,
            "raw_score": 0.5,
            "reliability": 0.25,
            "diffs": [],
            "suspicious_intervals": [],
            "note": "Insufficient frames for temporal analysis.",
        }

    diffs: list[float] = []
    for i in range(1, len(frames)):
        g1 = cv2.cvtColor(frames[i - 1]["rgb"], cv2.COLOR_RGB2GRAY).astype(np.float32)
        g2 = cv2.cvtColor(frames[i]["rgb"], cv2.COLOR_RGB2GRAY).astype(np.float32)
        mad = float(np.mean(np.abs(g2 - g1)))
        diffs.append(round(mad, 3))

    mean_diff = float(np.mean(diffs))
    std_diff = float(np.std(diffs))
    # High temporal jitter (std/mean) can indicate frame-by-frame synthesis artifacts
    jitter_ratio = std_diff / (mean_diff + 1e-5)
    raw_score = float(np.clip((jitter_ratio - 0.3) / 1.2, 0.05, 0.95))

    suspicious_intervals = []
    threshold = mean_diff + 1.25 * std_diff
    for i, d in enumerate(diffs):
        if d > threshold and std_diff > 1.0:
            suspicious_intervals.append(
                {
                    "start_sec": frames[i]["timestamp_sec"],
                    "end_sec": frames[i + 1]["timestamp_sec"],
                    "delta_mad": d,
                }
            )

    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "raw_score": round(raw_score, 4),
        "reliability": 0.80,
        "mean_frame_diff": round(mean_diff, 3),
        "std_frame_diff": round(std_diff, 3),
        "diffs": diffs,
        "suspicious_intervals": suspicious_intervals,
    }
