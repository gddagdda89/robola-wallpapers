"""Device sizes and tiling presets. Width and height are output pixels."""
PHONE = [(0.04, .19, .8, .24), (1, .54, .88, .31), (.06, .84, .85, .21)]
WIDE = [(.18, .25, .44, .58), (.82, .51, .49, .61), (.28, .98, .43, .4)]
DESKTOP_TILE = (6240, 3640)
DESKTOP_CONTRAST = .87 * .55

# Device, width, height, tile width, tile height, gradient, contrast
PROFILES = {
    "phone": [
        ("Mate70ProPlus", 2632, 5664, 2632, 3879, PHONE, 1),
        ("Xiaomi14Pro", 2880, 6400, 2880, 4244, PHONE, 1),
    ],
    "pad": [
        ("Pad-4x3", 4096, 3072, 2560, 3773, WIDE, .92),
        ("Pad-3x4", 3072, 4096, 2560, 3773, PHONE, .92),
        ("Pad-16x10", 5120, 3200, 2560, 3773, WIDE, .92),
        ("Pad-10x16", 3200, 5120, 2560, 3773, PHONE, .92),
    ],
    "desktop": [
        ("Desktop-16x9", 6144, 3456, *DESKTOP_TILE, WIDE, DESKTOP_CONTRAST),
        ("MacBookPro15", 5760, 3600, *DESKTOP_TILE, WIDE, DESKTOP_CONTRAST),
    ],
    "legacy": [("Mate70", 2432, 5376, 2432, 3584, PHONE, 1)],
}

def selected(group):
    groups = ("phone", "pad", "desktop") if group == "all" else (group,)
    for key in groups:
        yield from PROFILES[key]

def filename(name, width, height):
    suffix = "2x" if name in ("Mate70", "MacBookPro15", "Mate70ProPlus", "Xiaomi14Pro") else f"{width}x{height}"
    return f"Robola-Owl-{name}-{suffix}.png"
