"""Vegetation species and placement. Shapes are irregular on purpose: lean,
uneven whorls, broken tops, multi-stem clumps, dead wood. Leaves are persistent."""
import numpy as np

SOIL = ("grass_block", "podzol", "coarse_dirt", "moss_block", "dirt", "rooted_dirt", "mud", "packed_mud")


def _leaf(w, x, y, z, st):
    if w.inb(x, y, z) and w.b[x, z, y - w.y0] == 0:
        w.b[x, z, y - w.y0] = w.bid(st)


def _log(w, x, y, z, st):
    if w.inb(x, y, z):
        w.b[x, z, y - w.y0] = w.bid(st)


def spruce(w, x, y, z, rng, h=None, dead_lower=True):
    h = h or int(rng.integers(9, 17))
    lean = rng.normal(0, 0.06, 2)
    leaf, logb = "spruce_leaves[persistent=true]", "spruce_log[axis=y]"
    base_r = max(2, int(h * 0.28))
    for t in range(h):
        cx, cz = int(round(x + lean[0] * t)), int(round(z + lean[1] * t))
        _log(w, cx, y + t, cz, logb)
        frac = t / h
        if frac < 0.25:
            if dead_lower and rng.random() < 0.25:
                d = [(1, 0), (-1, 0), (0, 1), (0, -1)][int(rng.integers(0, 4))]
                _log(w, cx + d[0], y + t, cz + d[1], "spruce_log[axis=%s]" % ("x" if d[0] else "z"))
            continue
        r = base_r * (1 - frac) + 0.6
        if t % 2:
            r *= 0.6       # whorl rhythm
        R = int(np.ceil(r))
        for a in range(-R, R + 1):
            for b in range(-R, R + 1):
                if abs(a) + abs(b) <= r + 0.3 and rng.random() < 0.88:
                    _leaf(w, cx + a, y + t, cz + b, leaf)
    tx, tz = int(round(x + lean[0] * h)), int(round(z + lean[1] * h))
    _leaf(w, tx, y + h, tz, leaf)
    if rng.random() < 0.6:
        _leaf(w, tx, y + h + 1, tz, leaf)


def spruce_snag(w, x, y, z, rng):
    h = int(rng.integers(5, 12))
    for t in range(h):
        _log(w, x, y + t, z, "spruce_log[axis=y]" if t < h - 1 or rng.random() < 0.5 else "stripped_spruce_log[axis=y]")
        if t > 2 and rng.random() < 0.18:
            d = [(1, 0), (-1, 0), (0, 1), (0, -1)][int(rng.integers(0, 4))]
            _log(w, x + d[0], y + t, z + d[1], "spruce_log[axis=%s]" % ("x" if d[0] else "z"))


def birch(w, x, y, z, rng, stems=None):
    stems = stems or (1 if rng.random() < 0.6 else int(rng.integers(2, 4)))
    leaf = "birch_leaves[persistent=true]"
    for s in range(stems):
        ox, oz = (0, 0) if s == 0 else (int(rng.integers(-1, 2)), int(rng.integers(-1, 2)))
        h = int(rng.integers(6, 11))
        lean = rng.normal(0, 0.12, 2) if s else rng.normal(0, 0.05, 2)
        top = None
        for t in range(h):
            cx, cz = int(round(x + ox + lean[0] * t)), int(round(z + oz + lean[1] * t))
            _log(w, cx, y + t, cz, "birch_log[axis=y]")
            top = (cx, y + t, cz)
        cx, cy, cz = top
        ry, rr = int(rng.integers(3, 5)), 1.6 + rng.random() * 1.4
        oxc, ozc = rng.normal(0, 0.7, 2)
        for dy in range(-ry, 2):
            r = rr * (1 - ((dy + ry / 2) / (ry + 1)) ** 2) + 0.5
            R = int(np.ceil(r))
            for a in range(-R, R + 1):
                for b in range(-R, R + 1):
                    if (a - oxc) ** 2 + (b - ozc) ** 2 <= r * r and rng.random() < 0.82:
                        _leaf(w, cx + a, cy + dy, cz + b, leaf)


def alder(w, x, y, z, rng):
    """Riparian broadleaf (oak wood/leaves as stand-in): low multi-stem, wide rounded crown."""
    leaf = "oak_leaves[persistent=true]"
    stems = int(rng.integers(2, 4))
    tops = []
    for s in range(stems):
        ang = rng.random() * 6.28
        h = int(rng.integers(4, 8))
        cx, cz = x, z
        for t in range(h):
            cx = int(round(x + np.cos(ang) * t * 0.35))
            cz = int(round(z + np.sin(ang) * t * 0.35))
            _log(w, cx, y + t, cz, "oak_log[axis=y]")
        tops.append((cx, y + h - 1, cz))
    for (cx, cy, cz) in tops:
        r = 2.2 + rng.random() * 1.2
        for dy in range(-2, 3):
            rr = r * (1 - abs(dy) / 3.2)
            R = int(np.ceil(rr))
            for a in range(-R, R + 1):
                for b in range(-R, R + 1):
                    if a * a + b * b <= rr * rr and rng.random() < 0.85:
                        _leaf(w, cx + a, cy + dy, cz + b, leaf)


def shrub(w, x, y, z, rng, kinds=("azalea_leaves[persistent=true]", "oak_leaves[persistent=true]",
                                  "flowering_azalea_leaves[persistent=true]")):
    k = kinds[int(rng.integers(0, len(kinds)))]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if rng.random() < (0.9 if a == 0 and b == 0 else 0.45):
                _leaf(w, x + a, y, z + b, k)
                if a == 0 and b == 0 and rng.random() < 0.6:
                    _leaf(w, x, y + 1, z, k)


def fallen_log(w, x, y, z, rng, kind="spruce"):
    ax = "x" if rng.random() < 0.5 else "z"
    L = int(rng.integers(4, 8))
    for i in range(L):
        cx, cz = (x + i, z) if ax == "x" else (x, z + i)
        if w.inb(cx, y, cz) and w.b[cx, cz, y - w.y0] == 0 and w.b[cx, cz, y - 1 - w.y0] != 0:
            _log(w, cx, y, cz, f"{kind}_log[axis={ax}]")
            if rng.random() < 0.4 and w.b[cx, cz, y + 1 - w.y0] == 0:
                w.set(cx, y + 1, cz, "moss_carpet")


GROUND = {
    "meadow": [("short_grass", .55), ("fern", .15), ("tall_grass", .12), ("large_fern", .05), ("sweet_berry_bush[age=1]", .03),
               ("azalea", .02), ("dandelion", .02), ("moss_carpet", .06)],
    "forest": [("fern", .35), ("short_grass", .25), ("moss_carpet", .2), ("large_fern", .1), ("sweet_berry_bush[age=2]", .05),
               ("brown_mushroom", .05)],
    "waste": [("short_grass", .45), ("dead_bush", .2), ("fern", .1), ("moss_carpet", .1), ("tall_grass", .15)],
    "riparian": [("tall_grass", .3), ("short_grass", .3), ("large_fern", .15), ("fern", .15), ("moss_carpet", .1)],
}


def ground_cover(w, cells, rng, mix):
    """cells: iterable of (x, y_air, z). Two-high plants are placed only where both cells are free."""
    names, probs = zip(*GROUND[mix])
    probs = np.array(probs) / sum(probs)
    n = 0
    for (x, y, z) in cells:
        k = names[int(rng.choice(len(names), p=probs))]
        if k in ("tall_grass", "large_fern"):
            if w.b[x, z, y + 1 - w.y0] == 0:
                w.set(x, y, z, f"{k}[half=lower]")
                w.set(x, y + 1, z, f"{k}[half=upper]")
                n += 1
            continue
        w.set(x, y, z, k)
        n += 1
    return n
