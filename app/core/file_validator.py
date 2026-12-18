"""Magic-byte file type validation for uploaded digital evidence."""

from dataclasses import dataclass
from pathlib import Path

SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
SUPPORTED_AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}


@dataclass(frozen=True)
class FileValidationResult:
    is_valid: bool
    media_type: str  # "image", "video", "audio", or "unknown"
    detected_format: str
    reason: str = ""


def detect_magic_format(header: bytes) -> tuple[str, str]:
    """Identify actual media type and format from file magic bytes."""
    if header.startswith(b"\xff\xd8\xff"):
        return "image", "jpeg"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image", "png"
    if header.startswith(b"BM"):
        return "image", "bmp"
    if header.startswith(b"RIFF") and len(header) >= 12:
        fourcc = header[8:12]
        if fourcc == b"WEBP":
            return "image", "webp"
        if fourcc == b"AVI ":
            return "video", "avi"
        if fourcc == b"WAVE":
            return "audio", "wav"
    if header.startswith(b"ID3") or header[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "audio", "mp3"
    if header.startswith(b"fLaC"):
        return "audio", "flac"
    if header.startswith(b"OggS"):
        return "audio", "ogg"
    if len(header) >= 12 and header[4:8] == b"ftyp":
        brand = header[8:12]
        if brand in (b"M4A ", b"mp42", b"isom", b"iso2", b"avc1", b"qt  "):
            if brand == b"M4A ":
                return "audio", "m4a"
            return "video", "mp4"
        return "video", "mp4"
    if header.startswith(b"\x1a\x45\xdf\xa3"):
        return "video", "mkv_webm"
    return "unknown", "unknown"


def validate_uploaded_file(
    filename: str,
    header: bytes,
    size_bytes: int,
    max_size_mb: int = 200,
) -> FileValidationResult:
    """Validate file size, magic signature, and extension consistency."""
    if size_bytes <= 0:
        return FileValidationResult(False, "unknown", "unknown", "Empty file is not allowed.")

    if size_bytes > max_size_mb * 1024 * 1024:
        return FileValidationResult(
            False, "unknown", "unknown", f"File exceeds maximum allowed size of {max_size_mb} MB."
        )

    ext = Path(filename).suffix.lower()
    media_type, detected_format = detect_magic_format(header)

    if media_type == "unknown":
        return FileValidationResult(
            False,
            "unknown",
            "unknown",
            f"Unsupported or unrecognized file signature for '{filename}'.",
        )

    allowed_exts = {
        "image": SUPPORTED_IMAGE_EXTENSIONS,
        "video": SUPPORTED_VIDEO_EXTENSIONS,
        "audio": SUPPORTED_AUDIO_EXTENSIONS,
    }[media_type]

    if ext and ext not in allowed_exts:
        return FileValidationResult(
            False,
            media_type,
            detected_format,
            f"Extension '{ext}' does not match detected {media_type} format ({detected_format}).",
        )

    return FileValidationResult(True, media_type, detected_format, "Valid media file.")
