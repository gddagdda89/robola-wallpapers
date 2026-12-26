"""Device sizes and tiling presets. Width and height are output pixels."""
# Widen the portrait gradient spots to match landscape lightness without
# lifting the black point or changing the shared palette.
PORTRAIT = [(.04, .19, .84, .38), (1, .54, 1.20, .34), (.06, .84, .80, .33)]
WIDE = [(.18, .25, .44, .58), (.82, .51, .49, .61), (.28, .98, .43, .4)]
PHONE_CONTRAST = .65
PAD_CONTRAST = .92 * .60
PAD_TILE = (5141, 5141)
DESKTOP_TILE = (6240, 3640)
DESKTOP_CONTRAST = .87 * .55

# Each RGB channel has a base, three gradient weights and a line tint.
PALETTES = {
    "Owl": [(12, 0, 46, 1, 25), (26, 63, 11, 39, 32), (66, 42, 65, 42, 36)],
    # Match the Forest sample's 0.803 background gain, leaving line tints intact.
    "Forest": [(8.030, 9.636, 7.227, 2.409, 26),
               (32.923, 46.574, 36.938, 27.302, 38),
               (35.332, 28.908, 35.332, 14.454, 32)],
}

# Device, width, height, tile width, tile height, gradient, contrast
PROFILES = {
    "phone": [
        ("Mate70ProPlus", 2632, 5664, 2632, 5854, PORTRAIT, PHONE_CONTRAST),
        ("Xiaomi14Pro", 2880, 6400, 2880, 6406, PORTRAIT, PHONE_CONTRAST),
    ],
    "pad": [
        ("Pad-4x3", 4096, 3072, *PAD_TILE, WIDE, PAD_CONTRAST),
        ("Pad-3x4", 3072, 4096, *PAD_TILE, PORTRAIT, PAD_CONTRAST),
        ("Pad-16x10", 5120, 3200, *PAD_TILE, WIDE, PAD_CONTRAST),
        ("Pad-10x16", 3200, 5120, *PAD_TILE, PORTRAIT, PAD_CONTRAST),
    ],
    "desktop": [
        ("Desktop-16x9", 6144, 3456, *DESKTOP_TILE, WIDE, DESKTOP_CONTRAST),
        ("MacBookPro15", 5760, 3600, *DESKTOP_TILE, WIDE, DESKTOP_CONTRAST),
    ],
    "legacy": [("Mate70", 2432, 5376, 2432, 5409, PORTRAIT, PHONE_CONTRAST)],
}

def grouped(group):
    groups = ("phone", "pad", "desktop") if group == "all" else (group,)
    for key in groups:
        yield ("phone" if key == "legacy" else key), PROFILES[key]


def selected(group):
    for _, presets in grouped(group):
        yield from presets


def filename(name, width, height, theme="Owl"):
    suffix = "2x" if name in ("Mate70", "MacBookPro15", "Mate70ProPlus", "Xiaomi14Pro") else f"{width}x{height}"
    return f"Robola-{theme}-{name}-{suffix}.png"
