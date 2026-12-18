"""Frequency-domain & chroma-correlation forensic detector."""

import numpy as np
import cv2

MODEL_NAME = "DeepShield-FreqFFT"
MODEL_VERSION = "1.1.0"


def analyze_frequency(rgb: np.ndarray) -> dict:
    """Inspect 2D FFT spectrum and RGB noise-residual correlation for synthetic cues."""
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

    # High-frequency spectral variance (AI upsampling often creates uneven spikes)
    hf_std = float(magnitude[norm_r > 0.55].std())

    # Chroma-channel high-pass noise correlation (real camera sensors correlate R/G/B noise)
    blur = cv2.GaussianBlur(rgb.astype(np.float32), (5, 5), 0)
    noise = rgb.astype(np.float32) - blur
    r_n, g_n, b_n = noise[:, :, 0].ravel(), noise[:, :, 1].ravel(), noise[:, :, 2].ravel()
    rg_corr = float(np.corrcoef(r_n, g_n)[0, 1]) if r_n.std() > 1e-5 and g_n.std() > 1e-5 else 0.5
    if np.isnan(rg_corr):
        rg_corr = 0.5

    # Combine spectral roll-off, HF spike variance, and chroma decorrelation
    spectral_cue = np.clip(abs(hf_ratio - 0.55) * 1.4, 0.0, 1.0)
    spike_cue = np.clip((hf_std - 0.75) / 1.2, 0.0, 1.0)
    chroma_cue = np.clip(1.0 - abs(rg_corr), 0.0, 1.0)

    raw_score = float(np.clip(0.35 * spectral_cue + 0.35 * spike_cue + 0.30 * chroma_cue, 0.10, 0.95))
    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "raw_score": round(raw_score, 4),
        "low_freq_energy": round(low_energy, 4),
        "high_freq_energy": round(high_energy, 4),
        "hf_ratio": round(hf_ratio, 4),
        "rg_noise_corr": round(rg_corr, 4),
    }
