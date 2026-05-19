"""Build PDFs from local image files."""

from __future__ import annotations

import tempfile
from pathlib import Path

import img2pdf
from PIL import Image, UnidentifiedImageError

from .utils import IMAGE_EXTENSIONS, InstaCarouselPDFError, ensure_directory


def build_pdf_from_images(image_files: list[Path], output_pdf: Path) -> Path:
    """Convert images into a one-image-per-page PDF."""
    if not image_files:
        raise InstaCarouselPDFError(
            "No images found. This post may be video-only, private, deleted, or unavailable."
        )

    ensure_directory(output_pdf.parent)

    try:
        with tempfile.TemporaryDirectory(prefix="insta-carousel-pdf-") as temp_dir:
            pdf_ready_images = [
                _prepare_image_for_pdf(image_file, Path(temp_dir), index)
                for index, image_file in enumerate(image_files, start=1)
            ]

            with output_pdf.open("wb") as pdf_file:
                pdf_file.write(img2pdf.convert([str(path) for path in pdf_ready_images]))
    except InstaCarouselPDFError:
        raise
    except OSError as exc:
        raise InstaCarouselPDFError(f"Could not write PDF file: {output_pdf}") from exc
    except Exception as exc:
        raise InstaCarouselPDFError("PDF conversion failed. Please check the image files.") from exc

    return output_pdf


def _prepare_image_for_pdf(image_file: Path, temp_dir: Path, index: int) -> Path:
    """Return an image path that img2pdf can safely consume."""
    suffix = image_file.suffix.lower()
    if suffix not in IMAGE_EXTENSIONS:
        raise InstaCarouselPDFError(f"Unsupported image format: {image_file.name}")

    if suffix in {".jpg", ".jpeg", ".png"}:
        return image_file

    try:
        with Image.open(image_file) as image:
            rgb_image = image.convert("RGB")
            converted_path = temp_dir / f"{index:04d}.jpg"
            rgb_image.save(converted_path, "JPEG", quality=95)
            return converted_path
    except (OSError, UnidentifiedImageError) as exc:
        raise InstaCarouselPDFError(f"Could not read image file: {image_file}") from exc
