from pathlib import Path
from check_outputs import validate

EXPECTED = {'Robola-Owl-MacBookPro15-2x.png': ((5760, 3600), '2628e800790cafef3b8e032bfe360519f9cf9c010e73cef4e98e6bb5eea636b5'), 'Robola-Owl-Mate70-2x.png': ((2432, 5376), 'dc5eef5aad527febabd26c41dc99bd65f7a0e6189d9bc78e2f0246078c68b486')}
if __name__ == "__main__":
    for name, (size, expected) in EXPECTED.items():
        if validate(Path("output") / name, *size) != expected:
            raise SystemExit(f"Mismatch: {name}")
        print(f"OK: {name}")
