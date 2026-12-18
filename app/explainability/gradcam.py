"""Attribution heatmap generation (ELA / gradient-saliency overlay)."""

from pathlib import Path
import cv2
import numpy as np


def generate_attribution_heatmap(
    rgb: np.ndarray,
    residual_map: np.ndarray,
    output_path: Path,
) -> str:
    """Overlay a normalized residual/saliency map onto the source image."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    gray_res = residual_map.mean(axis=2) if residual_map.ndim == 3 else residual_map
    norm = gray_res - gray_res.min()
    if norm.max() > 0:
        norm = norm / norm.max()
    heat_u8 = (norm * 255).astype(np.uint8)
    colored_heat = cv2.applyColorMap(heat_u8, cv2.COLORMAP_JET)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    if colored_heat.shape[:2] != bgr.shape[:2]:
        colored_heat = cv2.resize(colored_heat, (bgr.shape[1], bgr.shape[0]))
    overlay = cv2.addWeighted(bgr, 0.55, colored_heat, 0.45, 0)
    cv2.imwrite(str(output_path), overlay)
    return str(output_path)
