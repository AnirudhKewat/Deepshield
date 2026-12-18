"""Tests for magic-byte file validation."""

from app.core.file_validator import validate_uploaded_file


def test_valid_png_signature():
    png_header = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    res = validate_uploaded_file("test.png", png_header, 1024)
    assert res.is_valid is True
    assert res.media_type == "image"
    assert res.detected_format == "png"


def test_reject_mismatched_extension():
    png_header = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    res = validate_uploaded_file("fake.mp4", png_header, 1024)
    assert res.is_valid is False


def test_reject_empty_file():
    res = validate_uploaded_file("empty.png", b"", 0)
    assert res.is_valid is False
