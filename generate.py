"""Render deterministic wallpapers from vector doodles and device profiles."""
import argparse
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from scipy.ndimage import gaussian_filter

from layout import ICONS, LAYOUTS, build_tile
from png10 import quantize, write_png
from profiles import PROFILES, filename, grouped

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


def smoothstep(value, low, high):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def line_fade(device, x, y):
    """Modulate only the doodles, never the background or dithering."""
    if device == "phone":
        status = .55 + .45 * smoothstep(y, .035, .14)
        dock = 1 - .40 * smoothstep(y, .79, .92)
        return status * dock
    if device == "pad":
        # Gentle symmetric falloff that stays smooth at the corners.
        horizontal = smoothstep(np.minimum(x, 1 - x), 0, .14)
        vertical = smoothstep(np.minimum(y, 1 - y), 0, .14)
        return .75 + .25 * horizontal * vertical
    if device == "desktop":
        return desktop_fade(x)
    raise ValueError(f"Unknown device: {device}")


def render(output, source, name, width, height, tile_width, tile_height, spots, contrast, *, device):
    alpha = source.resize((tile_width, tile_height), Image.Resampling.LANCZOS)
    tile = np.asarray(alpha, dtype=np.float32) / 255
    if tile_width < width or tile_height < height:
        raise ValueError(f"Canvas too small for {name}")
    left = 0 if device == "desktop" else (tile_width - width) // 2
    top = 0 if device == "desktop" else (tile_height - height) // 2
    tile = tile[top:top + height, left:left + width]
    path = output / filename(name, width, height)
    write_png(path, width, height, render_blocks(tile, spots, contrast, device))
    # Pillow decodes RGB16 to RGB8. Only use it for the small preview.
    with Image.open(path) as image:
        image.thumbnail((768, 670), Image.Resampling.LANCZOS)
        image.save(output / f"owlproof{name}.png")


# Linear sRGB -> XYZ D65 -> linear Display P3. Both use the sRGB transfer curve.
SRGB_TO_P3 = np.array([
    [.82246197, .17753803, 0],
    [.03319420, .96680580, 0],
    [.01708263, .07239744, .91051993],
], dtype=np.float32)


def to_display_p3(rgb):
    """Preserve the palette's appearance before dithering and quantization."""
    encoded = np.clip(rgb / 255, 0, 1)
    linear = np.where(encoded <= .04045, encoded / 12.92,
                      ((encoded + .055) / 1.055) ** 2.4)
    p3 = linear @ SRGB_TO_P3.T
    return 255 * np.where(p3 <= .0031308, 12.92 * p3,
                          1.055 * p3 ** (1 / 2.4) - .055)


def render_blocks(tile, spots, contrast, device):
    height, width = tile.shape
    x = np.arange(width, dtype=np.float32)[None, :] / width
    rng = np.random.default_rng(77)
    # Keep memory usage bounded. Block height also affects the dither pattern.
    for start in range(0, height, 256):
        stop = min(start + 256, height)
        y = np.arange(start, stop, dtype=np.float32)[:, None] / height
        mask = tile[start:stop]
        a, b, c = [
            np.exp(-((x - u) / rx) ** 2 - ((y - v) / ry) ** 2)
            for u, v, rx, ry in spots
        ]
        noise = rng.standard_normal(mask.shape, dtype=np.float32)
        noise = (0.8 * 255 / 1023) * (noise - 0.44 * gaussian_filter(noise, 1))
        ink = mask * (contrast * line_fade(device, x, y)) * (0.87 + 0.12 * a + 0.1 * b + 0.12 * c)
        channels = [
            base + left * a + mid * b + right * c + line * ink
            for base, left, mid, right, line in PALETTE
        ]
        rgb = to_display_p3(np.stack(channels, axis=2))
        yield quantize(rgb + noise[:, :, None])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=["all", *PROFILES], default="all")
    args = parser.parse_args()
    if not shutil.which("inkscape"):
        parser.error("Install Inkscape and add its executable to PATH.")
    output = Path("output").resolve()
    output.mkdir(exist_ok=True)
    detail_sheet(output)
    for device, presets in grouped(args.group):
        width, height = LAYOUTS[device][0]
        tile = rasterize(output / f"{device}.svg", width, height, build_tile(device), width * 4)
        with Image.open(tile) as image:
            alpha = image.getchannel("A")
        for preset in presets:
            print("Rendering", preset[:3], flush=True)
            render(output, alpha, *preset, device=device)
        alpha.close()


if __name__ == "__main__":
    main()
