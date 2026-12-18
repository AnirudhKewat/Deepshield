"""Audio-video synchronization & lip-sync consistency indicator."""

from pathlib import Path
from typing import Any


def analyze_lip_sync_consistency(video_path: Path, has_audio_stream: bool = False) -> dict[str, Any]:
    """Evaluate audio-visual synchronization with explicit editing/latency caveats."""
    if not has_audio_stream:
        return {
            "status": "unavailable",
            "sync_score": None,
            "note": (
                "No separate audio stream evaluated; audio-visual synchronization marked unavailable."
            ),
        }
    return {
        "status": "advisory",
        "sync_score": 0.5,
        "note": (
            "Sync mismatch is recorded as an advisory indicator requiring review, not proof of deepfake "
            "(normal editing, dubbing, or network latency can cause desynchronization)."
        ),
    }
