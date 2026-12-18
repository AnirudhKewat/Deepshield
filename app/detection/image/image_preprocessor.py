"""Image preprocessing and quality assessment for forensic detectors."""

from pathlib import Path
import cv2
import numpy as np


def load_image_rgb(image_path: Path) -> np.ndarray:
    """Load an image in RGB uint8 format."""
    bgr = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError(f"Could not decode image: {image_path}")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def assess_image_quality(rgb: np.ndarray) -> dict[str, float]:
    """Compute basic quality metrics (resolution, sharpness, contrast) for EAMF reliability."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    contrast = float(gray.std())
    height, width = gray.shape
    min_dim = float(min(height, width))
    # Reliability drops for very small or heavily blurred images
    res_factor = min(1.0, min_dim / 256.0)
    sharp_factor = min(1.0, laplacian_var / 100.0)
    reliability = round(0.4 + 0.6 * (0.5 * res_factor + 0.5 * sharp_factor), 4)
    return {
        "width": float(width),
        "height": float(height),
        "sharpness_laplacian_var": round(laplacian_var, 3),
        "contrast_std": round(contrast, 3),
        "reliability": reliability,
    }
