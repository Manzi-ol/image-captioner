import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from image_captioner import (
    analyze_image,
    brightness_label,
    dominant_colors,
    main,
    offline_caption,
    orientation,
)


def make_image(color, size=(120, 60)):
    return Image.new("RGB", size, color)


class OrientationTests(unittest.TestCase):
    def test_orientation(self):
        self.assertEqual(orientation(1200, 800), "landscape")
        self.assertEqual(orientation(800, 1200), "portrait")
        self.assertEqual(orientation(500, 500), "square")

    def test_brightness_labels(self):
        self.assertEqual(brightness_label(10), "dark")
        self.assertEqual(brightness_label(100), "medium")
        self.assertEqual(brightness_label(180), "bright")
        self.assertEqual(brightness_label(250), "very bright")


class AnalysisTests(unittest.TestCase):
    def test_landscape_red_image(self):
        report = analyze_image(make_image((255, 0, 0)))
        self.assertEqual(report["width"], 120)
        self.assertEqual(report["height"], 60)
        self.assertEqual(report["orientation"], "landscape")
        self.assertEqual(report["colors"][0]["hex"], "#ff0000")

    def test_brightness_extremes(self):
        white = analyze_image(make_image((255, 255, 255)))
        black = analyze_image(make_image((0, 0, 0)))
        self.assertGreater(white["brightness"], 240)
        self.assertEqual(white["brightness_label"], "very bright")
        self.assertLess(black["brightness"], 10)
        self.assertEqual(black["brightness_label"], "dark")

    def test_color_count(self):
        report = analyze_image(make_image((0, 0, 255)), color_count=2)
        self.assertLessEqual(len(report["colors"]), 2)
        self.assertEqual(report["colors"][0]["hex"], "#0000ff")

    def test_caption_mentions_size_and_orientation(self):
        report = analyze_image(make_image((0, 128, 0), size=(200, 100)))
        caption = offline_caption(report)
        self.assertIn("200x100", caption)
        self.assertIn("landscape", caption)
        self.assertIn("#008000", caption)


class CliTests(unittest.TestCase):
    def test_cli_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.png"
            make_image((10, 20, 30)).save(path)
            import contextlib
            import io

            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = main([str(path), "--json"])
            self.assertEqual(code, 0)
            data = json.loads(buffer.getvalue())
            self.assertEqual(data["width"], 120)
            self.assertEqual(data["source"], "offline")

    def test_missing_file(self):
        self.assertEqual(main(["definitely-not-here.png"]), 2)


if __name__ == "__main__":
    unittest.main()