"""Pack SVG motifs on a repeating surface without visible seams."""
import json
import random
from pathlib import Path

import numpy as np

ART = json.loads(Path(__file__).with_name("artwork.json").read_text(encoding="utf-8"))
ICONS = ART["icons"]
ACCENTS = ART["accents"]
WIDTH, HEIGHT = 1216, 1792
# Canvas size, density relative to the first version, placement budgets.
LAYOUTS = {
    "phone": ((1106, 2460), .85, (410, 1200)),
    "pad": ((2220, 2220), .80, (700, 2060)),
    "desktop": ((2400, 1400), .75, (450, 1320)),
}
UPRIGHT = {"owl", "pig", "cat", "bird"}


def copies(x, y, angle, zoom, shape, size):
    """Repeat only shapes that can touch a tile edge, including corners."""
    width, height = size
    margin = 55
    for u in (x - width, x, x + width):
        for v in (y - height, y, y + height):
            if -margin < u < width + margin and -margin < v < height + margin:
                yield (
                    f'<g transform="translate({u} {v}) rotate({angle}) scale({zoom})" '
                    f'stroke-width="{2.65 / zoom ** 0.56}">{shape}</g>'
                )


def distances(points, candidates, size=(WIDTH, HEIGHT)):
    """Pairwise center distances with wraparound on both axes."""
    delta = abs(candidates[:, None, :] - points[None, :, :2])
    dx, dy = np.minimum(delta, size - delta).T
    return np.sqrt(dx * dx + dy * dy)


def build_tile(device="phone"):
    size, density, budgets = LAYOUTS[device]
    # Compensate for the 10% larger artwork when setting the exclusion radius.
    spacing = 1 / (1.10 * np.sqrt(density))
    # Independent streams keep layout stable when rendering a subset of devices.
    style = random.Random(506)
    rng = np.random.default_rng(887)
    passes = [(True, budgets[0]), (False, budgets[1])]
    points = np.empty((sum(count for _, count in passes), 3))
    labels = []
    usage = dict.fromkeys(ICONS, 0)
    fragments = []
    for primary, attempts in passes:
        for zoom in sorted(rng.uniform(0.65, 1.3, attempts), reverse=True):
            radius = 34 * zoom + 10 if primary else 12 * zoom + 6
            candidates = rng.random((12, 2)) * size
            used = points[:len(labels)]
            separation = distances(used, candidates, size)
            clearance = (separation - used[:, 2, None]).min(axis=0, initial=np.inf)
            valid = np.flatnonzero(clearance >= radius * spacing)
            if not len(valid):
                continue
            index = valid[0]
            x, y = candidates[index]
            if primary:
                nearby = {labels[i] for i in np.flatnonzero(separation[:, index] < 290)}
                label = min(ICONS, key=lambda key: usage[key] + 100 * (key in nearby) + style.random() * 2)
                usage[label] += 1
                shape = ICONS[label]
                angle = (style.choice([-1, 1]) * style.uniform(46, 75)
                         if style.random() < 0.17 else style.uniform(-45, 45))
                if label in UPRIGHT:
                    angle *= 0.55
            else:
                label = None
                shape = ACCENTS[-style.randint(1, len(ACCENTS))]
                angle = style.uniform(-55, 55)
            fragments.extend(copies(x, y, angle, zoom, shape, size))
            points[len(labels)] = [x, y, radius * spacing]
            labels.append(label)
    return "".join(fragments)
