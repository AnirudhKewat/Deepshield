"""Spatial forensic detector (Error Level Analysis + local noise residual)."""

from pathlib import Path
import io
import numpy as np
from PIL import Image, ImageChops


MODEL_NAME = "DeepShield-SpatialELA"
MODEL_VERSION = "1.0.0"


def analyze_spatial(image_path: Path) -> dict:
    """Perform Error Level Analysis (ELA) and local noise-inconsistency scoring."""
    with Image.open(image_path) as orig:
        rgb = orig.convert("RGB")
        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=90)
        buf.seek(0)
        with Image.open(buf) as recompressed:
            diff = ImageChops.difference(rgb, recompressed)
            diff_arr = np.asarray(diff, dtype=np.float32)

    mean_ela = float(diff_arr.mean())
    std_ela = float(diff_arr.std())
    # High localized variance in ELA residuals can indicate splicing/manipulation
    ratio = std_ela / (mean_ela + 1e-5)
    raw_score = float(np.clip((ratio - 0.8) / 1.5, 0.05, 0.95))

    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "raw_score": round(raw_score, 4),
        "mean_ela": round(mean_ela, 4),
        "std_ela": round(std_ela, 4),
        "ela_map": diff_arr,
    }
