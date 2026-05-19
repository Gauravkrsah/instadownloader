"""Create numbered image collages from carousel slides."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from .pdf_builder import build_pdf_from_images
from .utils import InstaCarouselPDFError, ensure_directory


def build_numbered_collage(
    image_files: list[Path],
    output_image: Path,
    tile_size: int = 900,
) -> Path:
    """Create one numbered collage image from carousel images."""
    if not image_files:
        raise InstaCarouselPDFError("No images found for the collage.")

    ensure_directory(output_image.parent)

    columns = max(1, math.ceil(math.sqrt(len(image_files))))
    rows = math.ceil(len(image_files) / columns)
    gap = 34
    padding = 48
    label_size = max(58, tile_size // 9)
    width = columns * tile_size + (columns - 1) * gap + padding * 2
    height = rows * tile_size + (rows - 1) * gap + padding * 2

    canvas = Image.new("RGB", (width, height), "#fffaf0")
    draw = ImageDraw.Draw(canvas)
    font = _load_font(label_size)

    for index, image_file in enumerate(image_files, start=1):
        row = (index - 1) // columns
        column = (index - 1) % columns
        x = padding + column * (tile_size + gap)
        y = padding + row * (tile_size + gap)

        try:
            with Image.open(image_file) as image:
                slide = image.convert("RGB")
                slide.thumbnail((tile_size, tile_size), _resampling_filter())
        except (OSError, UnidentifiedImageError) as exc:
            raise InstaCarouselPDFError(f"Could not read image file: {image_file}") from exc

        tile = Image.new("RGB", (tile_size, tile_size), "#f3eadb")
        tile_x = (tile_size - slide.width) // 2
        tile_y = (tile_size - slide.height) // 2
        tile.paste(slide, (tile_x, tile_y))
        canvas.paste(tile, (x, y))

        _draw_number_badge(draw, str(index), x + 24, y + 24, label_size, font)

    try:
        canvas.save(output_image, "JPEG", quality=94, optimize=True)
    except OSError as exc:
        raise InstaCarouselPDFError(f"Could not write collage image: {output_image}") from exc

    return output_image


def build_numbered_collage_pdf(image_files: list[Path], output_pdf: Path, temp_image: Path) -> Path:
    """Create a one-page PDF from a numbered collage image."""
    collage_image = build_numbered_collage(image_files, temp_image)
    try:
        return build_pdf_from_images([collage_image], output_pdf)
    finally:
        if temp_image != output_pdf:
            temp_image.unlink(missing_ok=True)


def _draw_number_badge(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    size: int,
    font: ImageFont.ImageFont,
) -> None:
    draw.ellipse((x, y, x + size, y + size), fill="#e8582a", outline="#fffaf0", width=5)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    draw.text(
        (x + (size - text_width) / 2, y + (size - text_height) / 2 - size * 0.04),
        text,
        fill="#ffffff",
        font=font,
    )


def _load_font(size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default()


def _resampling_filter() -> int:
    try:
        return Image.Resampling.LANCZOS
    except AttributeError:  # pragma: no cover - Pillow < 9 compatibility
        return Image.LANCZOS
