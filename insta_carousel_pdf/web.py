"""Local Flask web UI for Insta Carousel PDF Maker."""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_file, url_for

from .collage_builder import build_numbered_collage, build_numbered_collage_pdf
from .downloader import download_post_images
from .utils import InstaCarouselPDFError, extract_shortcode, find_image_files, find_video_files


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_ROOT = PROJECT_ROOT / "outputs"
IMAGE_TYPES = {"post", "carousel"}
MEDIA_TYPES = IMAGE_TYPES | {"reel"}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "local-dev-only"

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/prepare")
    def prepare_media():
        payload = request.get_json(silent=True) or {}
        input_value = str(payload.get("link", "")).strip()
        media_type = str(payload.get("media_type", "carousel")).strip().lower()

        if media_type not in MEDIA_TYPES:
            return jsonify({"error": "Choose Post, Carousel, or Reel."}), 400

        shortcode = ""
        try:
            shortcode = extract_shortcode(input_value)
            media_dir = download_post_images(
                shortcode,
                OUTPUT_ROOT,
                include_videos=media_type == "reel",
            )

            if media_type in IMAGE_TYPES:
                response = _prepare_image_outputs(shortcode, media_dir, media_type)
            else:
                response = _prepare_reel_output(shortcode, media_dir)
        except InstaCarouselPDFError as exc:
            return jsonify({"error": str(exc)}), 400

        return jsonify(response)

    @app.get("/download/<shortcode>/<output_kind>")
    def download_file(shortcode: str, output_kind: str):
        try:
            safe_shortcode = extract_shortcode(shortcode)
        except InstaCarouselPDFError:
            abort(404)

        file_path = _output_path(safe_shortcode, output_kind)
        if file_path is None or not file_path.exists():
            abort(404)

        return send_file(file_path.resolve(), as_attachment=True, download_name=file_path.name)

    @app.get("/preview/<shortcode>/<output_kind>")
    def preview_file(shortcode: str, output_kind: str):
        try:
            safe_shortcode = extract_shortcode(shortcode)
        except InstaCarouselPDFError:
            abort(404)

        file_path = _output_path(safe_shortcode, output_kind)
        if file_path is None or not file_path.exists():
            abort(404)

        return send_file(file_path.resolve(), as_attachment=False)

    return app


app = create_app()


def _output_path(shortcode: str, output_kind: str) -> Path | None:
    output_dir = OUTPUT_ROOT / shortcode
    paths = {
        "carousel_pdf": output_dir / f"{shortcode}_carousel.pdf",
        "collage_image": output_dir / f"{shortcode}_numbered_collage.jpg",
        "collage_pdf": output_dir / f"{shortcode}_numbered_one_page.pdf",
    }
    if output_kind == "reel_video":
        videos = find_video_files(output_dir / "images")
        return videos[0] if videos else None

    return paths.get(output_kind)


def _prepare_image_outputs(shortcode: str, media_dir: Path, media_type: str) -> dict:
    image_files = find_image_files(media_dir)
    if not image_files:
        raise InstaCarouselPDFError(
            "No images were found. This may be a reel/video post, private, deleted, or unavailable."
        )

    output_dir = OUTPUT_ROOT / shortcode
    collage_image = output_dir / f"{shortcode}_numbered_collage.jpg"
    collage_pdf = output_dir / f"{shortcode}_numbered_one_page.pdf"
    temp_collage = output_dir / f"{shortcode}_numbered_one_page_source.jpg"

    build_numbered_collage(image_files, collage_image)
    build_numbered_collage_pdf(image_files, collage_pdf, temp_collage)

    kind_label = "Post" if media_type == "post" else "Carousel"
    return {
        "shortcode": shortcode,
        "media_type": media_type,
        "title": f"{kind_label} preview ready",
        "summary": f"{len(image_files)} image(s) arranged in order with number badges.",
        "preview": {
            "type": "image",
            "url": url_for("preview_file", shortcode=shortcode, output_kind="collage_image"),
        },
        "downloads": [
            {
                "label": "Download single-page PDF",
                "hint": "All images fit on one numbered page",
                "url": url_for("download_file", shortcode=shortcode, output_kind="collage_pdf"),
            },
            {
                "label": "Download image collage",
                "hint": "JPG with image order badges",
                "url": url_for("download_file", shortcode=shortcode, output_kind="collage_image"),
            },
        ],
    }


def _prepare_reel_output(shortcode: str, media_dir: Path) -> dict:
    video_files = find_video_files(media_dir)
    if not video_files:
        raise InstaCarouselPDFError(
            "No video file was found. If this is a photo post or carousel, choose Post or Carousel."
        )

    return {
        "shortcode": shortcode,
        "media_type": "reel",
        "title": "Reel preview ready",
        "summary": "Video downloaded locally as an MP4.",
        "preview": {
            "type": "video",
            "url": url_for("preview_file", shortcode=shortcode, output_kind="reel_video"),
        },
        "downloads": [
            {
                "label": "Download MP4",
                "hint": "Direct video file, no ZIP",
                "url": url_for("download_file", shortcode=shortcode, output_kind="reel_video"),
            },
        ],
    }


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
