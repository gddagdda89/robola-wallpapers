"""Encode 10 significant bits per RGB channel in a standard 16-bit PNG."""
import struct
import zlib
from pathlib import Path

import numpy as np

DISPLAY_P3 = Path(__file__).with_name("DisplayP3.icc").read_bytes()
SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIGNIFICANT_BITS = bytes([10, 10, 10])
# Scale to the full PNG range, preserving the source code in the top ten bits.
LEVELS = ((np.arange(1024, dtype=np.uint32) * 65535 + 511) // 1023).astype(">u2")


def quantize(rgb):
    """Convert floating point palette values (0..255) directly to 10-bit codes."""
    return np.clip(np.rint(rgb * (1023 / 255)), 0, 1023).astype(np.uint16)


def write_png(path, width, height, blocks):
    """Stream unfiltered rows so the full-resolution RGB image needn't fit in RAM."""
    with path.open("wb") as stream:
        def chunk(kind, data):
            stream.write(struct.pack(">I", len(data)))
            stream.write(kind)
            stream.write(data)
            stream.write(struct.pack(">I", zlib.crc32(data, zlib.crc32(kind))))

        stream.write(SIGNATURE)
        chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 16, 2, 0, 0, 0))
        chunk(b"sBIT", SIGNIFICANT_BITS)
        chunk(b"iCCP", b"Display P3\x00\x00" + zlib.compress(DISPLAY_P3))
        compressor = zlib.compressobj(3)
        count = 0
        for block in blocks:
            if block.shape[1:] != (width, 3):
                raise ValueError("Unexpected RGB block shape")
            rows = np.zeros((len(block), 1 + width * 6), dtype=np.uint8)
            rows[:, 1:] = LEVELS[block].view(np.uint8).reshape(len(block), -1)
            data = compressor.compress(rows)
            if data:
                chunk(b"IDAT", data)
            count += len(block)
        if count != height:
            raise ValueError("Unexpected image height")
        chunk(b"IDAT", compressor.flush())
        chunk(b"IEND", b"")
