# Insta Carousel PDF Maker

A small local Python tool that downloads image slides from one Instagram post and turns them into a single PDF.

This is intended for personal, permitted use only. Use it only for posts you own, have permission to download, or are legally allowed to save. It does not bypass private accounts, paywalls, login requirements, or Instagram access controls.

## What It Does

- Accepts an Instagram post URL, reel URL, or shortcode.
- Downloads image files from that single post with Instaloader.
- Skips videos and non-image metadata files.
- Builds one PDF with one image per page.
- Saves the result in `outputs/<shortcode>/<shortcode>_carousel.pdf`.

## Install

Use Python 3.10 or newer.

On Ubuntu/Debian systems with an "externally managed environment" message, use a virtual environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Or run the included helper:

```bash
./run_web.sh
```

If `python3 -m venv .venv` says `ensurepip` is missing, install the venv package first:

```bash
sudo apt install python3-venv
```

On systems where normal pip installs are allowed:

```bash
pip install -r requirements.txt
```

## Usage

### Command Line

Run with a full Instagram post URL:

```bash
python -m insta_carousel_pdf.cli "https://www.instagram.com/p/Cxyz123ABC/"
```

If your system uses `python3` instead of `python`, run:

```bash
python3 -m insta_carousel_pdf.cli "https://www.instagram.com/p/Cxyz123ABC/"
```

Run with a shortcode:

```bash
python -m insta_carousel_pdf.cli Cxyz123ABC
```

Choose a different output folder:

```bash
python -m insta_carousel_pdf.cli Cxyz123ABC --output outputs
```

Delete downloaded images after the PDF is built:

```bash
python -m insta_carousel_pdf.cli Cxyz123ABC --delete-images-after-pdf
```

### Web Version

Start the local web app:

```bash
./run_web.sh
```

Then open:

```text
http://127.0.0.1:5000
```

If port `5000` is already busy, start it on another port:

```bash
PORT=5055 ./run_web.sh
```

Paste an Instagram carousel link or shortcode into the input area and click **Create PDF**. When it succeeds, the page shows a **Download PDF** button.

The web version is a two-step flow:

1. Choose `Post`, `Carousel`, or `Reel`, paste a link, and click **Next**.
2. Review the preview, then download the prepared file.

Download behavior:

- `Post` and `Carousel`: download a numbered single-page PDF or a numbered JPG collage.
- `Reel`: download the video directly as MP4.

The web version does not show login fields. It only downloads public or otherwise directly accessible posts.

## Login

Some posts may require login. If you have permission to access the post, pass your Instagram username:

```bash
python -m insta_carousel_pdf.cli "https://www.instagram.com/p/Cxyz123ABC/" --login myusername
```

The tool will securely prompt for your password using `getpass`. It does not hardcode, print, or save your password.

## Output Folder

For shortcode `Cxyz123ABC`, the default output looks like this:

```text
outputs/
  Cxyz123ABC/
    images/
    Cxyz123ABC_carousel.pdf
```

If you run the same command again, the tool reuses the folder and overwrites the PDF safely.

## Troubleshooting

`Error: Invalid Instagram URL or shortcode.`

Check that the input looks like `https://www.instagram.com/p/Cxyz123ABC/` or `Cxyz123ABC`.

`Error: No images were found in this post.`

The post may be video-only, private, deleted, unavailable, or blocked by Instagram restrictions.

`Error: This post is private or requires login access.`

Try `--login` only if you have permission to view the post.

`Error: Instagram temporarily rate-limited this request.`

Wait before trying again. Avoid repeated automated requests.

`Error: PDF conversion failed.`

Check that the downloaded files are valid images.

## Responsible Use

This tool is deliberately scoped to one post at a time. It does not include profile scraping, bulk downloading, private-content bypassing, or password storage. Instagram behavior can change due to its own rules, login requirements, rate limits, or site updates.
