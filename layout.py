"""Pack SVG motifs on a repeating surface without visible seams."""
import json
import random
from pathlib import Path

import numpy as np

ART = json.loads(Path(__file__).with_name("artwork.json").read_text(encoding="utf-8"))
ICONS = ART["icons"]
ACCENTS = ART["accents"]
WIDTH, HEIGHT = 1216, 1792
UPRIGHT = {"owl", "pig", "cat", "bird"}


def copies(x, y, angle, zoom, shape):
    """Repeat only shapes that can touch a tile edge, including corners."""
    margin = 55
    for u in (x - WIDTH, x, x + WIDTH):
        for v in (y - HEIGHT, y, y + HEIGHT):
            if -margin < u < WIDTH + margin and -margin < v < HEIGHT + margin:
                yield (
                    f'<g transform="translate({u} {v}) rotate({angle}) scale({zoom})" '
                    f'stroke-width="{2.65 / zoom ** 0.56}">{shape}</g>'
                )


def distances(points, candidates):
    """Pairwise center distances with wraparound on both axes."""
    delta = abs(candidates[:, None, :] - points[None, :, :2])
    dx, dy = np.minimum(delta, [WIDTH, HEIGHT] - delta).T
    return np.sqrt(dx * dx + dy * dy)


def build_tile():
    # Independent streams keep layout stable when rendering a subset of devices.
    style = random.Random(506)
    rng = np.random.default_rng(887)
    passes = [(True, 320), (False, 940)]
    points = np.empty((sum(count for _, count in passes), 3))
    labels = []
    usage = dict.fromkeys(ICONS, 0)
    fragments = []
    for primary, attempts in passes:
        for zoom in sorted(rng.uniform(0.65, 1.3, attempts), reverse=True):
            radius = 34 * zoom + 10 if primary else 12 * zoom + 6
            candidates = rng.random((12, 2)) * [WIDTH, HEIGHT]
            used = points[:len(labels)]
            separation = distances(used, candidates)
            clearance = (separation - used[:, 2, None]).min(axis=0, initial=np.inf)
            valid = np.flatnonzero(clearance >= radius)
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
            fragments.extend(copies(x, y, angle, zoom, shape))
            points[len(labels)] = [x, y, radius]
            labels.append(label)
    return "".join(fragments)
