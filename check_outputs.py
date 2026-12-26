"""Validate the requested PNGs before publishing artifacts."""
import argparse
import hashlib
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

from profiles import PROFILES, RGB8_DEVICES, selected, filename


def read_pixels(path, w, h):
    """Read the renderer's unfiltered rows without Pillow's RGB8 conversion."""
    decoder = zlib.decompressobj()
    data = bytearray()
    bits = None
    with path.open("rb") as stream:
        stream.seek(8)  # Pillow verifies signature and chunk checksums first.
        while True:
            length, kind = struct.unpack(">I4s", stream.read(8))
            payload = stream.read(length)
            stream.read(4)
            if kind == b"IHDR" and payload[8:] != bytes([16, 2, 0, 0, 0]):
                raise ValueError(f"Expected non-interlaced RGB16: {path}")
            if kind == b"sBIT":
                bits = payload
            if kind == b"IDAT":
                data.extend(decoder.decompress(payload))
            if kind == b"IEND":
                break
    if bits != bytes([10, 10, 10]) or not decoder.eof:
        raise ValueError(f"Missing 10-bit metadata or incomplete stream: {path}")
    rows = np.frombuffer(data, dtype=np.uint8).reshape(h, 1 + 6 * w)
    if rows[:, 0].any():
        raise ValueError(f"Unexpected PNG row filter: {path}")
    return rows[:, 1:].view(">u2").reshape(h, w, 3)


def validate(path: Path, w: int, h: int, *, rgb8=False):
    with Image.open(path) as im:
        if im.format != "PNG" or im.mode != "RGB" or im.size != (w, h):
            raise ValueError(f"Invalid image: {path}")
        if im.info.get("srgb") != 0 or "icc_profile" in im.info:
            raise ValueError(f"Expected standard sRGB without ICC: {path}")
        im.verify()
    if rgb8:
        with path.open("rb") as stream:
            stream.seek(24)
            if stream.read(5) != bytes([8, 2, 0, 0, 0]):
                raise ValueError(f"Expected non-interlaced RGB8: {path}")
        with Image.open(path) as im:
            if any(high - low < 10 for low, high in im.getextrema()):
                raise ValueError(f"Insufficient contrast: {path}")
            return hashlib.sha256(im.tobytes()).hexdigest()
    pixels = read_pixels(path, w, h)
    digest = hashlib.sha256()
    used = np.zeros(65536, dtype=bool)
    for start in range(0, h, 256):
        block = pixels[start:start + 256]
        used[block] = True
        digest.update(block.tobytes())
    values = np.flatnonzero(used)
    if not np.array_equal(values, np.rint((values >> 6) * (65535 / 1023))):
        raise ValueError(f"Invalid 10-bit scaling: {path}")
    if np.all(values % 257 == 0):
        raise ValueError(f"Only expanded 8-bit values: {path}")
    if any(np.ptp(pixels[:, :, i]) < 10 * 257 for i in range(3)):
        raise ValueError(f"Insufficient contrast: {path}")
    return digest.hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('group', choices=['all', *PROFILES], default='all', nargs='?')
    args = parser.parse_args()
    for name, w, h, *_ in selected(args.group):
        path = Path('output') / filename(name, w, h)
        validate(path, w, h, rgb8=name in RGB8_DEVICES)
        print(f"OK {path.name} {w}x{h}")
