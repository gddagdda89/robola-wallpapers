import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from PIL import Image

from check_outputs import validate
from generate import desktop_fade
from layout import ACCENTS, HEIGHT, ICONS, WIDTH, build_tile, distances
from profiles import filename, selected


class WallpaperTests(unittest.TestCase):
    def test_profiles(self):
        presets = list(selected("all"))
        self.assertEqual(len(presets), 8)
        self.assertEqual(len({filename(*item[:3]) for item in presets}), 8)
        self.assertEqual([p[1:3] for p in selected("phone")], [(2632, 5664), (2880, 6400)])
        for _, width, height, *_ in selected("desktop"):
            self.assertGreater(width, 3840)
            self.assertGreater(height, 2160)

    def test_desktop_no_repeated_tile(self):
        for _, width, height, tw, th, *_ in selected("desktop"):
            self.assertGreaterEqual(tw, width)
            self.assertGreaterEqual(th, height)

    def test_desktop_icon_area(self):
        fade = desktop_fade(np.linspace(0, 1, 101))
        np.testing.assert_allclose(fade[:18], .60)
        np.testing.assert_allclose(fade[38:], 1)
        self.assertTrue(np.all(np.diff(fade) >= 0))

    def test_artwork(self):
        for fragment in [*ICONS.values(), *ACCENTS]:
            self.assertIsNotNone(ElementTree.fromstring(f"<svg>{fragment}</svg>"))

    def test_corner_wrap(self):
        points = np.array([[1, 2, 10]])
        candidates = np.array([[WIDTH - 2, HEIGHT - 2]])
        self.assertEqual(distances(points, candidates)[0, 0], 5)

    def test_deterministic_layout(self):
        tile = build_tile()
        self.assertIn("translate(", tile)
        self.assertEqual(tile, build_tile())

    def test_image_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.png"
            image = Image.new("RGB", (8, 8))
            image.save(path)
            with self.assertRaises(ValueError):
                validate(path, 8, 8)
            image.putpixel((0, 0), (255, 255, 255))
            image.save(path)
            validate(path, 8, 8)
            with self.assertRaises(ValueError):
                validate(path, 8, 7)
