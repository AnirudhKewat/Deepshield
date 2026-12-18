"""Frequency-domain forensic detector (2D FFT high-frequency & spectral roll-off)."""

import numpy as np
import cv2

MODEL_NAME = "DeepShield-FreqFFT"
MODEL_VERSION = "1.0.0"


def analyze_frequency(rgb: np.ndarray) -> dict:
    """Inspect 2D FFT magnitude spectrum for synthetic upsampling or abnormal roll-off."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    f_transform = np.fft.fft2(gray)
    f_shift = np.fft.fftshift(f_transform)
    magnitude = np.log1p(np.abs(f_shift))

    h, w = magnitude.shape
    cy, cx = h // 2, w // 2
    y_idx, x_idx = np.ogrid[:h, :w]
    dist = np.sqrt((y_idx - cy) ** 2 + (x_idx - cx) ** 2)
    max_r = np.sqrt(cy ** 2 + cx ** 2) + 1e-6
    norm_r = dist / max_r

    low_energy = float(magnitude[norm_r < 0.25].mean())
    high_energy = float(magnitude[norm_r > 0.60].mean())
    hf_ratio = high_energy / (low_energy + 1e-5)

    # Synthetic/GAN/diffusion images often exhibit suppressed or anomalous high-frequency ratios
    raw_score = float(np.clip(1.0 - (hf_ratio * 1.4), 0.05, 0.95))
    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "raw_score": round(raw_score, 4),
        "low_freq_energy": round(low_energy, 4),
        "high_freq_energy": round(high_energy, 4),
        "hf_ratio": round(hf_ratio, 4),
    }
