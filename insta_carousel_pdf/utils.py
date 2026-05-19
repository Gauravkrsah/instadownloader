"""Small filesystem and input helpers for the CLI."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".webm"}
SHORTCODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{5,}$")


class InstaCarouselPDFError(Exception):
    """Base exception for user-facing application errors."""


def extract_shortcode(input_value: str) -> str:
    """Extract and validate an Instagram shortcode from a URL or raw value."""
    value = input_value.strip()
    if not value:
        raise InstaCarouselPDFError("Missing Instagram URL or shortcode.")

    if "://" not in value and "/" not in value:
        shortcode = value
    else:
        parsed = urlparse(value if "://" in value else f"https://{value}")
        path_parts = [part for part in parsed.path.split("/") if part]

        shortcode = ""
        for marker in ("p", "reel", "tv"):
            if marker in path_parts:
                marker_index = path_parts.index(marker)
                if marker_index + 1 < len(path_parts):
                    shortcode = path_parts[marker_index + 1]
                    break

        if not shortcode and len(path_parts) == 1:
            shortcode = path_parts[0]

    shortcode = shortcode.strip()
    if not SHORTCODE_PATTERN.fullmatch(shortcode):
        raise InstaCarouselPDFError(
            "Invalid Instagram URL or shortcode. Expected a post URL like "
            "https://www.instagram.com/p/Cxyz123ABC/ or a shortcode."
        )

    return shortcode


def ensure_directory(path: Path) -> None:
    """Create a directory and raise a friendly error if it cannot be created."""
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise InstaCarouselPDFError(f"Could not create output folder: {path}") from exc


def find_image_files(folder: Path) -> list[Path]:
    """Find supported image files below a folder."""
    if not folder.exists():
        return []

    return sort_image_files(
        [
            path
            for path in folder.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        ]
    )


def find_video_files(folder: Path) -> list[Path]:
    """Find supported video files below a folder."""
    if not folder.exists():
        return []

    return sorted(
        [
            path
            for path in folder.rglob("*")
            if path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS
        ],
        key=lambda path: path.name.lower(),
    )


def sort_image_files(image_files: list[Path]) -> list[Path]:
    """Sort files in a stable way that follows Instaloader's timestamped names."""
    return sorted(image_files, key=lambda path: path.name.lower())
