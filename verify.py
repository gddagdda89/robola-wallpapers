from pathlib import Path
from check_outputs import validate

EXPECTED = {'Robola-Owl-MacBookPro15-2x.png': ((5760, 3600), '208f7e6cc30ad927b4f021ec23855f1b8e3a4c713b96c23df12a6dd22975831f'), 'Robola-Owl-Mate70-2x.png': ((2432, 5376), '47dd09b21eb85e036b50ab171fbd7cf5ee4bf2753c5460e93e5cc0677b818894')}
if __name__ == "__main__":
    for name, (size, expected) in EXPECTED.items():
        if validate(Path("output") / name, *size) != expected:
            raise SystemExit(f"Mismatch: {name}")
        print(f"OK: {name}")
