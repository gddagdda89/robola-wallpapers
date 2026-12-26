from pathlib import Path
import hashlib
from PIL import Image

EXPECTED = {'Robola-Owl-MacBookPro15-2x.png': ((5760, 3600), '1c792a44c4d659058a49b97b125c3e4579991b72a922a3ca660c6ec74b90fbf1'), 'Robola-Owl-Mate70-2x.png': ((2432, 5376), '516f2c109a5c4bb76a88cede77296a3333255a1ef1997bf1c7f21e76316064ba')}
if __name__ == "__main__":
    for name, (size, expected) in EXPECTED.items():
        with Image.open(Path("output") / name) as image:
            digest = hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()
            if image.size != size or digest != expected:
                raise SystemExit(f"Mismatch: {name}")
            print(f"OK: {name}")
