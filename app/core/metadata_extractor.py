"""Metadata extraction for image, video, and audio evidence."""

from pathlib import Path
from typing import Any
from PIL import Image, ExifTags
import cv2
import wave


def extract_image_metadata(file_path: Path) -> dict[str, Any]:
    """Extract resolution, format, mode, and EXIF tags from an image."""
    meta: dict[str, Any] = {"media_type": "image", "exif": {}, "warnings": []}
    try:
        with Image.open(file_path) as img:
            meta["width"] = img.width
            meta["height"] = img.height
            meta["format"] = img.format
            meta["mode"] = img.mode
            raw_exif = img.getexif()
            if raw_exif:
                for tag_id, value in raw_exif.items():
                    tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                    meta["exif"][tag_name] = str(value)
                software = meta["exif"].get("Software", "")
                if any(
                    editor in software.lower()
                    for editor in ("photoshop", "gimp", "lightroom", "canva", "stable diffusion", "midjourney")
                ):
                    meta["warnings"].append(f"Editing or generation software tag detected: {software}")
            else:
                meta["warnings"].append("No EXIF metadata present (common in social media re-uploads or synthetic images).")
    except Exception as exc:
        meta["warnings"].append(f"Metadata extraction error: {exc}")
    return meta


def extract_video_metadata(file_path: Path) -> dict[str, Any]:
    """Extract resolution, FPS, frame count, and duration from a video."""
    meta: dict[str, Any] = {"media_type": "video", "warnings": []}
    cap = cv2.VideoCapture(str(file_path))
    try:
        if not cap.isOpened():
            meta["warnings"].append("Unable to open video stream for metadata extraction.")
            return meta
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC) or 0)
        fourcc = "".join(chr((fourcc_int >> (8 * i)) & 0xFF) for i in range(4)).strip()
        duration = round(frame_count / fps, 3) if fps > 0 else 0.0
        meta.update(
            {
                "width": width,
                "height": height,
                "fps": round(fps, 3),
                "frame_count": frame_count,
                "duration_seconds": duration,
                "codec": fourcc or "unknown",
            }
        )
    finally:
        cap.release()
    return meta


def extract_audio_metadata(file_path: Path) -> dict[str, Any]:
    """Extract sample rate, channels, and duration from WAV or fallback audio."""
    meta: dict[str, Any] = {"media_type": "audio", "warnings": []}
    if file_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(file_path), "rb") as wf:
                channels = wf.getnchannels()
                sample_rate = wf.getframerate()
                frames = wf.getnframes()
                duration = round(frames / float(sample_rate), 3) if sample_rate > 0 else 0.0
                meta.update(
                    {
                        "channels": channels,
                        "sample_rate": sample_rate,
                        "frames": frames,
                        "duration_seconds": duration,
                        "sample_width_bytes": wf.getsampwidth(),
                    }
                )
        except Exception as exc:
            meta["warnings"].append(f"WAV metadata extraction error: {exc}")
    else:
        meta["warnings"].append("Extended container metadata requires FFprobe/mutagen; basic file stats recorded.")
    return meta


def extract_metadata(file_path: Path, media_type: str) -> dict[str, Any]:
    """Dispatch metadata extraction by media type."""
    if media_type == "image":
        return extract_image_metadata(file_path)
    if media_type == "video":
        return extract_video_metadata(file_path)
    if media_type == "audio":
        return extract_audio_metadata(file_path)
    return {"media_type": media_type, "warnings": ["Unsupported media type for metadata extraction."]}
