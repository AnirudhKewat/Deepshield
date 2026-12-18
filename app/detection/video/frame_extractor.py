"""Video frame extraction using OpenCV."""

from pathlib import Path
import cv2


def extract_sampled_frames(
    video_path: Path,
    output_dir: Path,
    prefix: str = "frame",
    max_frames: int = 12,
) -> list[dict]:
    """Sample evenly spaced frames from a video and save them as PNGs."""
    output_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
    if total_frames <= 0:
        cap.release()
        return []

    step = max(1, total_frames // max_frames)
    sampled: list[dict] = []
    idx = 0
    saved = 0

    try:
        while saved < max_frames:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok:
                break
            frame_path = output_dir / f"{prefix}_{saved:03d}.png"
            cv2.imwrite(str(frame_path), frame)
            timestamp_sec = round(idx / fps, 3) if fps > 0 else 0.0
            sampled.append(
                {
                    "frame_index": idx,
                    "timestamp_sec": timestamp_sec,
                    "file_path": str(frame_path),
                    "rgb": cv2.cvtColor(frame, cv2.COLOR_BGR2RGB),
                }
            )
            saved += 1
            idx += step
            if idx >= total_frames:
                break
    finally:
        cap.release()

    return sampled
