#!/usr/bin/env python3
"""Describe an image offline with Pillow, optionally with a vision API.

Project #45 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageStat


def orientation(width: int, height: int) -> str:
    if width > height * 1.1:
        return "landscape"
    if height > width * 1.1:
        return "portrait"
    return "square"


def brightness_label(value: float) -> str:
    if value < 64:
        return "dark"
    if value < 140:
        return "medium"
    if value < 215:
        return "bright"
    return "very bright"


def dominant_colors(image: Image.Image, count: int = 4) -> list[dict]:
    """Return the most common colors as hex values and pixel shares."""
    rgb = image.convert("RGB")
    rgb.thumbnail((96, 96))
    quantized = rgb.quantize(colors=max(1, count))
    palette = quantized.getpalette() or []
    entries = quantized.getcolors() or []
    total = sum(size for size, _ in entries) or 1
    entries = sorted(entries, key=lambda item: (-item[0], item[1]))
    colors = []
    for size, index in entries:
        red, green, blue = palette[index * 3:index * 3 + 3]
        colors.append({
            "hex": f"#{red:02x}{green:02x}{blue:02x}",
            "share": round(size / total, 2),
        })
    return colors


def analyze_image(image: Image.Image, color_count: int = 4) -> dict:
    width, height = image.size
    brightness = ImageStat.Stat(image.convert("L")).mean[0]
    colors = dominant_colors(image, color_count)
    return {
        "width": width,
        "height": height,
        "orientation": orientation(width, height),
        "brightness": round(brightness, 1),
        "brightness_label": brightness_label(brightness),
        "colors": colors,
        "format": image.format or "unknown",
    }


def offline_caption(report: dict) -> str:
    colors = [color["hex"] for color in report["colors"][:2]]
    color_text = " and ".join(colors) if colors else "unknown colors"
    return (
        f"A {report['width']}x{report['height']} {report['orientation']} image, "
        f"{report['brightness_label']} brightness "
        f"(average {report['brightness']:.0f}/255), dominated by {color_text}."
    )


def vision_caption(path: Path, report: dict, model: str) -> str | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    suffix = path.suffix.lower().lstrip(".") or "png"
    if suffix == "jpg":
        suffix = "jpeg"
    payload = {
        "model": model,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": "Describe this image in one or two factual sentences."},
                {"type": "image_url", "image_url": {"url": f"data:image/{suffix};base64,{encoded}"}},
            ],
        }],
        "max_tokens": 120,
    }
    request = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.load(response)
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Caption an image offline.")
    parser.add_argument("image", help="Path to an image file")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    parser.add_argument("--colors", type=int, default=4, help="Number of dominant colors")
    parser.add_argument("--vision", action="store_true", help="Use the vision API if a key is set")
    parser.add_argument("--model", default=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = Path(args.image)
    if not path.exists():
        print(f"Image not found: {path}", file=sys.stderr)
        return 2
    if args.colors < 1:
        print("--colors must be at least 1", file=sys.stderr)
        return 2
    try:
        with Image.open(path) as image:
            image.load()
            report = analyze_image(image, args.colors)
    except Exception as exc:
        print(f"Could not read image: {exc}", file=sys.stderr)
        return 2

    caption = offline_caption(report)
    source = "offline"
    if args.vision:
        api_caption = vision_caption(path, report, args.model)
        if api_caption:
            caption = api_caption
            source = "vision"
        else:
            source = "offline (vision unavailable)"

    if args.json:
        report["caption"] = caption
        report["source"] = source
        print(json.dumps(report, indent=2))
    else:
        print(caption)
        if args.vision and source.startswith("offline"):
            print("Vision API skipped: no OPENAI_API_KEY or request failed.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())