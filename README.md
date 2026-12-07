# Image Captioner

> Project #45 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A command-line tool that describes an image without any model download. It
reads the pixels with Pillow and reports size, orientation, average brightness
and the dominant colors. When `OPENAI_API_KEY` is set, `--vision` sends the
image to an OpenAI-compatible vision endpoint for a richer caption.

## Offline caption

The offline mode is deterministic and needs no network:

- Dimensions and aspect ratio
- Orientation: landscape, portrait or square
- Average brightness (0-255) and a label from dark to very bright
- Up to five dominant colors with hex codes and share of pixels

Example:

```text
A 1200x800 landscape image, medium brightness (average 118/255), dominated by #3b6ea5 and #d9c27a.
```

## Use it

```bash
python -m pip install -r requirements.txt
python image_captioner.py photo.jpg
python image_captioner.py photo.jpg --json
python image_captioner.py photo.jpg --colors 3
python image_captioner.py photo.jpg --vision
```

| Flag | Meaning |
|------|---------|
| `image` | Path to a PNG, JPEG, WebP, GIF or BMP file |
| `--json` | Print the analysis as JSON |
| `--colors N` | Number of dominant colors (default 4) |
| `--vision` | Use the vision API when a key is configured |
| `--model` | Override the vision model |

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `OPENAI_API_KEY` | unset | Enables `--vision` |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Compatible endpoint |
| `OPENAI_MODEL` | `gpt-4o-mini` | Vision-capable model |

Without a key, `--vision` prints the offline caption and notes that the API was
skipped. The command never fails because of a missing key.

## Test

```bash
python -m unittest -v
```

Tests generate images in memory with Pillow, so no fixture files or network are
needed.

## Layout

| File | Purpose |
|------|---------|
| `image_captioner.py` | Analysis, caption, CLI, optional vision call |
| `test_image_captioner.py` | Tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Install

```bash
pip install manzi-image-captioner
image-captioner --help
```

Prebuilt wheels and sdists are attached to every GitHub Release. `publish.yml` ships the package to PyPI via Trusted Publishing (no API token).
