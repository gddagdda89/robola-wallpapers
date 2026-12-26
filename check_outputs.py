"""Validate the requested PNGs before publishing artifacts."""
import argparse
from pathlib import Path
from PIL import Image
from profiles import PROFILES, selected, filename



def validate(path: Path, w: int, h: int):
    with Image.open(path) as im:
        if im.format != 'PNG' or im.mode != 'RGB' or im.size != (w, h):
            raise ValueError(f'Invalid image: {path}')
        im.verify()
    with Image.open(path) as im:
        if any(high - low < 10 for low, high in im.getextrema()):
            raise ValueError(f'Insufficient contrast: {path}')


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('group', choices=['all', *PROFILES], default='all', nargs='?')
    args = parser.parse_args()
    for name, w, h, *_ in selected(args.group):
        path = Path('output') / filename(name, w, h)
        validate(path, w, h)
        print(f"OK {path.name} {w}x{h}")
