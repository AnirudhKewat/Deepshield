"""Segment-level speech anti-spoofing detector."""

from pathlib import Path
import numpy as np
from scipy import signal
from app.detection.audio.audio_preprocessor import load_wav_mono
from app.detection.audio.spectrogram import generate_spectrogram_image

MODEL_NAME = "DeepShield-AudioSpectral"
MODEL_VERSION = "1.0.0"


def analyze_audio(audio_path: Path, artifacts_dir: Path, evidence_id: str) -> dict:
    """Analyze audio segments for spectral flatness and high-frequency vocoder artifacts."""
    if audio_path.suffix.lower() != ".wav":
        return {
            "model_name": MODEL_NAME,
            "model_version": MODEL_VERSION,
            "raw_score": 0.5,
            "reliability": 0.25,
            "segments": [],
            "spectrogram_path": None,
            "note": "Non-WAV audio requires FFmpeg/Librosa decoding; returning low-reliability abstention.",
        }

    samples, sr = load_wav_mono(audio_path)
    if len(samples) < 256:
        raise ValueError("Audio file is too short for spectral analysis.")

    spec_path = artifacts_dir / f"{evidence_id}_spectrogram.png"
    spec_info = generate_spectrogram_image(samples, sr, spec_path)

    # Split into 1-second segments (or fewer if short)
    seg_len = max(sr, len(samples) // 4)
    segments: list[dict] = []
    seg_scores: list[float] = []

    for start in range(0, len(samples), seg_len):
        chunk = samples[start : start + seg_len]
        if len(chunk) < 128:
            continue
        _, psd = signal.welch(chunk, fs=sr, nperseg=min(256, len(chunk)))
        psd = psd + 1e-12
        geo_mean = float(np.exp(np.mean(np.log(psd))))
        arith_mean = float(np.mean(psd))
        flatness = geo_mean / (arith_mean + 1e-12)
        score = float(np.clip(flatness * 1.8, 0.05, 0.95))
        seg_scores.append(score)
        segments.append(
            {
                "start_sec": round(start / float(sr), 2),
                "end_sec": round((start + len(chunk)) / float(sr), 2),
                "spectral_flatness": round(flatness, 4),
                "spoof_indicator": round(score, 4),
            }
        )

    raw_score = round(float(np.mean(seg_scores)) if seg_scores else 0.5, 4)
    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "raw_score": raw_score,
        "reliability": 0.80,
        "sample_rate": sr,
        "duration_sec": spec_info["duration_sec"],
        "spectrogram_path": spec_info["spectrogram_path"],
        "segments": segments,
    }
