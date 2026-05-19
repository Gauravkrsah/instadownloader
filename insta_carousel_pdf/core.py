"""Shared application workflow for CLI and web UI."""

from __future__ import annotations

import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path

from .collage_builder import build_numbered_collage, build_numbered_collage_pdf
from .downloader import download_post_images
from .pdf_builder import build_pdf_from_images
from .utils import InstaCarouselPDFError, extract_shortcode, find_image_files, find_video_files


@dataclass(frozen=True)
class CarouselOutputs:
    shortcode: str
    pdf_path: Path | None = None
    collage_image_path: Path | None = None
    collage_pdf_path: Path | None = None
    videos_zip_path: Path | None = None
    image_count: int = 0
    video_count: int = 0


def create_carousel_pdf(
    input_value: str,
    output_root: Path,
    username: str | None = None,
    password: str | None = None,
    delete_images_after_pdf: bool = False,
) -> Path:
    """Download one Instagram post's images and build a PDF."""
    result = create_carousel_outputs(
        input_value,
        output_root,
        username=username,
        password=password,
        delete_images_after_pdf=delete_images_after_pdf,
        create_multipage_pdf=True,
    )
    if result.pdf_path is None:
        raise InstaCarouselPDFError("PDF creation was not selected.")

    return result.pdf_path


def create_carousel_outputs(
    input_value: str,
    output_root: Path,
    username: str | None = None,
    password: str | None = None,
    delete_images_after_pdf: bool = False,
    create_multipage_pdf: bool = True,
    create_collage_image: bool = False,
    create_collage_pdf: bool = False,
    include_videos: bool = False,
) -> CarouselOutputs:
    """Download one Instagram post and build the selected output files."""
    if not any((create_multipage_pdf, create_collage_image, create_collage_pdf, include_videos)):
        raise InstaCarouselPDFError("Choose at least one output option.")

    shortcode = extract_shortcode(input_value)
    post_output_dir = output_root / shortcode
    pdf_path = post_output_dir / f"{shortcode}_carousel.pdf"
    collage_image_path = post_output_dir / f"{shortcode}_numbered_collage.jpg"
    collage_pdf_path = post_output_dir / f"{shortcode}_numbered_one_page.pdf"
    videos_zip_path = post_output_dir / f"{shortcode}_videos.zip"

    image_dir = download_post_images(
        shortcode,
        output_root,
        username=username,
        password=password,
        include_videos=include_videos,
    )
    image_files = find_image_files(image_dir)
    video_files = find_video_files(image_dir)

    needs_images = create_multipage_pdf or create_collage_image or create_collage_pdf
    if needs_images and not image_files:
        raise InstaCarouselPDFError(
            "No images were found in this post. It may be video-only, private, or unavailable."
        )

    created_pdf_path = None
    created_collage_image_path = None
    created_collage_pdf_path = None
    created_videos_zip_path = None

    if create_multipage_pdf:
        created_pdf_path = build_pdf_from_images(image_files, pdf_path)

    if create_collage_image:
        created_collage_image_path = build_numbered_collage(image_files, collage_image_path)

    if create_collage_pdf:
        temp_collage = post_output_dir / f"{shortcode}_numbered_one_page_source.jpg"
        created_collage_pdf_path = build_numbered_collage_pdf(
            image_files,
            collage_pdf_path,
            temp_collage,
        )

    if include_videos:
        if not video_files:
            if not image_files or not any(
                (created_pdf_path, created_collage_image_path, created_collage_pdf_path)
            ):
                raise InstaCarouselPDFError(
                    "No video files were found. If this is an image post, choose a PDF or collage output."
                )
        else:
            created_videos_zip_path = _zip_video_files(video_files, videos_zip_path)

    if not any(
        (
            created_pdf_path,
            created_collage_image_path,
            created_collage_pdf_path,
            created_videos_zip_path,
        )
    ):
        raise InstaCarouselPDFError("No output files were created. Choose at least one valid output.")

    if delete_images_after_pdf:
        shutil.rmtree(image_dir, ignore_errors=True)

    return CarouselOutputs(
        shortcode=shortcode,
        pdf_path=created_pdf_path,
        collage_image_path=created_collage_image_path,
        collage_pdf_path=created_collage_pdf_path,
        videos_zip_path=created_videos_zip_path,
        image_count=len(image_files),
        video_count=len(video_files),
    )


def _zip_video_files(video_files: list[Path], output_zip: Path) -> Path:
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for index, video_file in enumerate(video_files, start=1):
                archive.write(video_file, arcname=f"{index:02d}_{video_file.name}")
    except OSError as exc:
        raise InstaCarouselPDFError(f"Could not create video ZIP: {output_zip}") from exc

    return output_zip
