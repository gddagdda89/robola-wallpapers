import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from PIL import Image

from check_outputs import read_pixels, validate
from png10 import quantize, write_png
from generate import desktop_fade, line_fade, render_blocks
from layout import ACCENTS, HEIGHT, ICONS, WIDTH, build_tile, distances
from profiles import PALETTES, filename, selected, grouped
from layout import LAYOUTS


class WallpaperTests(unittest.TestCase):
    def test_profiles(self):
        presets = list(selected("all"))
        self.assertEqual(len(presets), 8)
        self.assertEqual(len({filename(*item[:3]) for item in presets}), 8)
        self.assertEqual([p[1:3] for p in selected("phone")], [(2632, 5664), (2880, 6400)])
        for _, width, height, *_ in selected("desktop"):
            self.assertGreater(width, 3840)
            self.assertGreater(height, 2160)

    def test_themes(self):
        self.assertEqual(set(PALETTES), {"Owl", "Forest"})
        paths = {filename(*item[:3], theme) for item in selected("all") for theme in PALETTES}
        self.assertEqual(len(paths), 16)
        mask = np.zeros((96, 54), dtype=np.float32)
        for _, _, _, _, _, spots, contrast in selected("phone"):
            owl = next(render_blocks(mask, spots, contrast, "phone", "Owl"))
            forest = next(render_blocks(mask, spots, contrast, "phone", "Forest"))
            self.assertGreater(owl[..., 2].mean(), owl[..., 1].mean())
            self.assertGreater(forest[..., 1].mean(), forest[..., 2].mean())
            self.assertGreater(forest[..., 2].mean(), forest[..., 0].mean())

    def test_full_canvas_without_stretching(self):
        for group in ("all", "legacy"):
            for device, presets in grouped(group):
                w, h = LAYOUTS[device][0]
                for _, width, height, tw, th, *_ in presets:
                    self.assertGreaterEqual(tw, width)
                    self.assertGreaterEqual(th, height)
                    self.assertAlmostEqual(tw * h / w, th, delta=1)

    def test_background_lightness_across_devices(self):
        for theme in PALETTES:
            with self.subTest(theme=theme):
                self.check_lightness(theme)

    def check_lightness(self, theme):
        # Use a blank mask so differences in doodle density don't bias the result.
        levels = []
        for device, presets in grouped("all"):
            for _, width, height, _, _, spots, contrast in presets:
                shape = (192, 108) if height > width else (108, 192)
                mask = np.zeros(shape, dtype=np.float32)
                rgb = np.concatenate(list(render_blocks(mask, spots, contrast, device, theme))) / 1023
                linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
                y = linear @ [.2126, .7152, .0722]
                lightness = 116 * np.cbrt(y) - 16
                levels.append([lightness.mean(), *np.percentile(lightness, [5, 50, 95])])
        spread = np.ptp(levels, axis=0)
        self.assertLess(spread[0], .5)
        self.assertLess(spread[1:].max(), 1.5 if theme == "Owl" else 3.0)

    def test_phone_status_and_dock(self):
        y = np.linspace(0, 1, 101)[:, None]
        fade = line_fade("phone", np.array([.5]), y)
        np.testing.assert_allclose(fade[[0, 50, 100], 0], [.55, 1, .60])
        self.assertTrue(np.all(np.diff(fade[:51, 0]) >= 0))
        self.assertTrue(np.all(np.diff(fade[50:, 0]) <= 0))

    def test_tablet_rotation(self):
        x = np.linspace(0, 1, 51)[None, :]
        y = np.linspace(0, 1, 31)[:, None]
        fade = line_fade("pad", x, y)
        np.testing.assert_allclose(fade, line_fade("pad", y.T, x.T).T)
        np.testing.assert_allclose(fade[[0, -1]], .75)
        np.testing.assert_allclose(fade[:, [0, -1]], .75)
        self.assertEqual(fade[15, 25], 1)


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
            with self.assertRaises(ValueError):
                validate(path, 8, 8)

    def test_srgb_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "colors.png"
            write_png(path, 8, 8, [np.zeros((8, 8, 3), dtype=np.uint16)])
            with Image.open(path) as image:
                self.assertEqual(image.info.get("srgb"), 0)
                self.assertNotIn("icc_profile", image.info)

    def test_all_ten_bit_levels_survive(self):
        ramp = np.linspace(0, 255, 1024, dtype=np.float32)
        block = quantize(np.repeat(ramp[:, None], 3, axis=1).reshape(32, 32, 3))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ramp.png"
            write_png(path, 32, 32, [block[:7], block[7:]])
            validate(path, 32, 32)
            pixels = read_pixels(path, 32, 32)
            np.testing.assert_array_equal(pixels >> 6, block)
            self.assertEqual(np.unique(pixels).size, 1024)
            with self.assertRaises(ValueError):
                validate(path, 32, 31)
            write_png(path, 32, 32, [np.zeros_like(block)])
            with self.assertRaises(ValueError):
                validate(path, 32, 32)
