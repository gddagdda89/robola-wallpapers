from pathlib import Path
import hashlib
from PIL import Image

EXPECTED = {'Robola-Owl-MacBookPro15-2x.png': ((5760, 3600), '9d80c8eeca965d62306feb8bdd9cea52fc7b73bfbe01aebf1febb463c9661c81'), 'Robola-Owl-Mate70-2x.png': ((2432, 5376), '27efe7a4756c77ebec74f84f5a585d66743b7cbd257e5eb20e3908f0b7232927')}
if __name__ == "__main__":
    for name, (size, expected) in EXPECTED.items():
        with Image.open(Path("output") / name) as image:
            digest = hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()
            if image.size != size or digest != expected:
                raise SystemExit(f"Mismatch: {name}")
            print(f"OK: {name}")
