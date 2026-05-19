"""Instagram downloading boundary powered by Instaloader."""

from __future__ import annotations

from getpass import getpass
from pathlib import Path

import instaloader
from instaloader import (
    BadCredentialsException,
    ConnectionException,
    InstaloaderException,
    LoginRequiredException,
    Post,
    PrivateProfileNotFollowedException,
    QueryReturnedBadRequestException,
    QueryReturnedNotFoundException,
    TooManyRequestsException,
)

from .utils import InstaCarouselPDFError, ensure_directory


def download_post_images(
    shortcode: str,
    output_dir: Path,
    username: str | None = None,
    password: str | None = None,
    include_videos: bool = False,
) -> Path:
    """Download media for a single Instagram post and return the media folder."""
    image_dir = output_dir / shortcode / "images"
    ensure_directory(image_dir)

    loader = instaloader.Instaloader(
        dirname_pattern=str(image_dir),
        download_comments=False,
        download_geotags=False,
        download_pictures=True,
        download_video_thumbnails=False,
        download_videos=include_videos,
        save_metadata=False,
        compress_json=False,
        quiet=True,
    )

    if username:
        _login(loader, username, password=password)

    try:
        post = Post.from_shortcode(loader.context, shortcode)
        loader.download_post(post, target="")
    except QueryReturnedNotFoundException as exc:
        raise InstaCarouselPDFError("Post not found. Please check the URL or shortcode.") from exc
    except (LoginRequiredException, PrivateProfileNotFollowedException) as exc:
        raise InstaCarouselPDFError(
            "This post is private or requires login access. Try --login if you have permission."
        ) from exc
    except TooManyRequestsException as exc:
        raise InstaCarouselPDFError(
            "Instagram temporarily rate-limited this request. Please wait and try again later."
        ) from exc
    except (ConnectionException, QueryReturnedBadRequestException) as exc:
        raise InstaCarouselPDFError(
            "Network or Instagram access error. Please check your connection and try again."
        ) from exc
    except InstaloaderException as exc:
        raise InstaCarouselPDFError(f"Instagram download failed: {exc}") from exc

    return image_dir


def _login(
    loader: instaloader.Instaloader,
    username: str,
    password: str | None = None,
) -> None:
    if password is None:
        password = getpass(f"Instagram password for {username}: ")

    try:
        loader.login(username, password)
    except BadCredentialsException as exc:
        raise InstaCarouselPDFError("Login failed. Please check your username and password.") from exc
    except TwoFactorAuthRequiredExceptionCompat as exc:
        raise InstaCarouselPDFError(
            "Two-factor authentication is required. This simple CLI does not handle 2FA yet."
        ) from exc
    except InstaloaderException as exc:
        raise InstaCarouselPDFError(f"Login failed: {exc}") from exc


try:
    from instaloader import TwoFactorAuthRequiredException as TwoFactorAuthRequiredExceptionCompat
except ImportError:  # pragma: no cover - older Instaloader compatibility
    TwoFactorAuthRequiredExceptionCompat = InstaloaderException
