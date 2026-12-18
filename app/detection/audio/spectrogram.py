"""Spectrogram generation and saving for audio forensic review."""

from pathlib import Path
import numpy as np
from scipy import signal
import cv2


def generate_spectrogram_image(
    samples: np.ndarray,
    sample_rate: int,
    output_path: Path,
) -> dict:
    """Compute STFT log-spectrogram and save a colorized PNG visualization."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    nperseg = min(512, max(64, len(samples) // 8))
    freqs, times, sxx = signal.spectrogram(samples, fs=sample_rate, nperseg=nperseg)
    log_spec = np.log1p(sxx)

    norm = log_spec - log_spec.min()
    if norm.max() > 0:
        norm = norm / norm.max()
    img_u8 = (np.flipud(norm) * 255).astype(np.uint8)
    colored = cv2.applyColorMap(img_u8, cv2.COLORMAP_INFERNO)
    resized = cv2.resize(colored, (800, 320), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(output_path), resized)

    return {
        "spectrogram_path": str(output_path),
        "freq_bins": int(len(freqs)),
        "time_bins": int(len(times)),
        "duration_sec": round(len(samples) / float(sample_rate), 3) if sample_rate > 0 else 0.0,
    }
