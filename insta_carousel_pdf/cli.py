"""Command line interface for Insta Carousel PDF Maker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .utils import InstaCarouselPDFError, extract_shortcode


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.keep_images and args.delete_images_after_pdf:
        print("Error: Use either --keep-images or --delete-images-after-pdf, not both.", file=sys.stderr)
        return 2

    try:
        shortcode = extract_shortcode(args.input)
        output_root = Path(args.output).expanduser()
        post_output_dir = output_root / shortcode
        pdf_path = post_output_dir / f"{shortcode}_carousel.pdf"

        try:
            from .core import create_carousel_pdf
        except ModuleNotFoundError as exc:
            missing_package = exc.name or "a required package"
            raise InstaCarouselPDFError(
                f"Missing dependency '{missing_package}'. Run: pip install -r requirements.txt"
            ) from exc

        print(f"Shortcode: {shortcode}")
        print("Downloading images...")
        print("Building PDF...")
        create_carousel_pdf(
            args.input,
            output_root,
            username=args.login,
            delete_images_after_pdf=args.delete_images_after_pdf,
        )

        print(f"Success: PDF created at {pdf_path}")
        return 0
    except KeyboardInterrupt:
        print("\nError: Cancelled by user.", file=sys.stderr)
        return 130
    except InstaCarouselPDFError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m insta_carousel_pdf.cli",
        description="Download images from one Instagram carousel post and turn them into a PDF.",
    )
    parser.add_argument("input", help="Instagram post URL, reel URL, or shortcode.")
    parser.add_argument(
        "--output",
        default="outputs",
        help="Folder where downloads and PDFs are saved. Default: outputs",
    )
    parser.add_argument(
        "--login",
        metavar="USERNAME",
        help="Optional Instagram username. You will be prompted securely for the password.",
    )
    parser.add_argument(
        "--keep-images",
        action="store_true",
        help="Keep downloaded images after creating the PDF. This is the default behavior.",
    )
    parser.add_argument(
        "--delete-images-after-pdf",
        action="store_true",
        help="Delete the downloaded images folder after the PDF is created.",
    )
    return parser


if __name__ == "__main__":
    raise SystemExit(main())
