from pathlib import Path
from check_outputs import validate

EXPECTED = {'Robola-Owl-MacBookPro15-2x.png': ((5760, 3600), '722e2d58327a908dc0c3ed6459a7da5d27f58fb2ef8c91f7ed3d6f9bb7287748'), 'Robola-Owl-Mate70-2x.png': ((2432, 5376), '5ea21db39093ed243bd933e3263d7aa29998a64a736ccc23e78580c1793bbfbc')}
if __name__ == "__main__":
    for name, (size, expected) in EXPECTED.items():
        if validate(Path("output") / name, *size) != expected:
            raise SystemExit(f"Mismatch: {name}")
        print(f"OK: {name}")
