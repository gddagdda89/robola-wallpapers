"""Render deterministic wallpapers from vector doodles and device profiles."""
import argparse
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, PngImagePlugin
from scipy.ndimage import gaussian_filter

from layout import DESKTOP_SIZE, HEIGHT, ICONS, WIDTH, build_tile
from profiles import PROFILES, filename, selected

# Each channel has a base, three gradient weights and a line tint.
PALETTE = [(12, 1, 35, 1, 25), (24, 49, 11, 32, 32), (52, 34, 49, 34, 36)]
DETAILS = ["owl", "cat", "whale", "pig", "bird", "tent", "party", "gear"]


def rasterize(path: Path, width: int, height: int, body: str, pixels: int) -> Path:
    document = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
        '<g stroke="white" stroke-width="2.65" stroke-linecap="round" '
        f'stroke-linejoin="round" fill="none">{body}</g></svg>'
    )
    path.write_text(document, encoding="utf-8")
    png = path.with_suffix(".png")
    subprocess.run(["inkscape", path, "-w", str(pixels), "-o", png], check=True)
    return png


def detail_sheet(output: Path):
    body = "".join(
        f'<g transform="translate({40 + i % 4 * 80} {40 + i // 4 * 80})">{ICONS[key]}</g>'
        for i, key in enumerate(DETAILS)
    )
    with Image.open(rasterize(output / "closeup.svg", 320, 160, body, 1120)) as detail:
        background = Image.new("RGB", detail.size, "#203459")
        background.paste(detail, mask=detail.getchannel("A"))
        background.save(output / "Robola-Owl-Details.png")


def desktop_fade(x):
    """Keep filenames clear on the left, then ease into normal line contrast."""
    t = np.clip((x - 0.17) / 0.21, 0, 1)
    return 0.60 + 0.40 * t * t * (3 - 2 * t)


def render(output, source, name, width, height, tile_width, tile_height, spots, contrast, *, desktop=False):
    alpha = source.resize((tile_width, tile_height), Image.Resampling.LANCZOS)
    tile = np.asarray(alpha, dtype=np.float32) / 255
    columns = np.arange(width)[None, :] % tile_width
    x = np.arange(width, dtype=np.float32)[None, :] / width
    if desktop:
        contrast = contrast * desktop_fade(x)
    rng = np.random.default_rng(77)
    image = Image.new("RGB", (width, height))
    # Keep memory usage bounded. Block height also affects the dither pattern.
    for start in range(0, height, 256):
        stop = min(start + 256, height)
        y = np.arange(start, stop, dtype=np.float32)[:, None] / height
        mask = tile[np.arange(start, stop)[:, None] % tile_height, columns]
        a, b, c = [
            np.exp(-((x - u) / rx) ** 2 - ((y - v) / ry) ** 2)
            for u, v, rx, ry in spots
        ]
        noise = rng.standard_normal(mask.shape, dtype=np.float32)
        noise = 0.8 * (noise - 0.44 * gaussian_filter(noise, 1))
        ink = mask * contrast * (0.87 + 0.12 * a + 0.1 * b + 0.12 * c)
        channels = [
            base + left * a + mid * b + right * c + line * ink + noise
            for base, left, mid, right, line in PALETTE
        ]
        rgb = np.clip(np.rint(np.stack(channels, axis=2)), 0, 255).astype(np.uint8)
        image.paste(Image.fromarray(rgb), (0, start))
    meta = PngImagePlugin.PngInfo()
    meta.add(b"sRGB", bytes([0]))
    image.save(output / filename(name, width, height), pnginfo=meta, compress_level=3)
    image.thumbnail((768, 670), Image.Resampling.LANCZOS)
    image.save(output / f"owlproof{name}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=["all", *PROFILES], default="all")
    args = parser.parse_args()
    if not shutil.which("inkscape"):
        parser.error("Install Inkscape and add its executable to PATH.")
    output = Path("output").resolve()
    output.mkdir(exist_ok=True)
    detail_sheet(output)
    masks = {}
    for preset in selected(args.group):
        desktop = preset in PROFILES["desktop"]
        if desktop not in masks:
            width, height = DESKTOP_SIZE if desktop else (WIDTH, HEIGHT)
            path = output / ("desktop.svg" if desktop else "plumtile.svg")
            tile = rasterize(path, width, height, build_tile(desktop=desktop), width * 4)
            with Image.open(tile) as image:
                masks[desktop] = image.getchannel("A")
        print("Rendering", preset[:3], flush=True)
        render(output, masks[desktop], *preset, desktop=desktop)


if __name__ == "__main__":
    main()
