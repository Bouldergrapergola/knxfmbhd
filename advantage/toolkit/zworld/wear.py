"""Controlled wear: deliberate, parameterised deterioration applied to boxes.

Each function changes only the blocks it is aimed at, inside a box, with its
own seeded generator, so authored set pieces stay authored.
"""
import numpy as np
from scipy import ndimage as ndi


def _ids(w, names):
    return [w.bid(n) for n in names if not n.startswith("#")]


def flood_silt(w, box, floor_y, rng, deposit=("mud", "packed_mud", "coarse_dirt"), tide_y=None,
               tide_from=("light_gray_concrete", "smooth_stone", "white_terracotta", "bricks", "polished_andesite",
                          "white_concrete", "quartz_bricks", "calcite"),
               tide_to="tuff", corner_bias=1.0, coverage=0.35):
    """Silt left by a flood: deposits on floor cells (more in corners and along walls),
    and a tide-line band on walls at tide_y."""
    x0, z0, x1, z1 = box
    y = floor_y + 1
    air = np.array([[w.b[x, z, y - w.y0] == 0 for z in range(z0, z1 + 1)] for x in range(x0, x1 + 1)])
    floor = np.array([[w.b[x, z, floor_y - w.y0] != 0 for z in range(z0, z1 + 1)] for x in range(x0, x1 + 1)])
    open_ = air & floor
    dist = ndi.distance_transform_edt(open_)
    noise = ndi.gaussian_filter(rng.random(open_.shape), 1.5)
    noise = (noise - noise.min()) / max(1e-6, np.ptp(noise))
    score = noise + corner_bias * np.exp(-(dist - 1) / 1.6)
    thr = np.quantile(score[open_], 1 - coverage) if open_.any() else 1
    n = 0
    dep = _ids(w, deposit)
    for i, j in zip(*np.nonzero(open_ & (score >= thr))):
        # silt is a floor finish: replace the floor block, never fill the walking space
        w.b[x0 + i, z0 + j, floor_y - w.y0] = dep[int(rng.integers(0, len(dep)))]
        n += 1
    t = 0
    if tide_y is not None:
        src = set(_ids(w, tide_from))
        to = w.bid(tide_to)
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                b = w.b[x, z, tide_y - w.y0]
                if b in src and rng.random() < 0.85:
                    # only faces that see the flooded room
                    if any(0 <= x + dx - x0 <= x1 - x0 and 0 <= z + dz - z0 <= z1 - z0 and
                           w.b[x + dx, z + dz, tide_y - w.y0] == 0 for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        w.b[x, z, tide_y - w.y0] = to
                        t += 1
    return {"silt_cells": n, "tide_cells": t}


def streaks(w, box, rng, src=("light_gray_concrete",), dark=("stone", "andesite"), length=(2, 5), density=0.5,
            start_mask=None):
    """Vertical rain/seepage streaks below drip points (window sills, slab edges, roof edges).
    A drip point is an exposed wall block whose block above is air or a slab/pane."""
    x0, y0, z0, x1, y1, z1 = box
    srcs = set(_ids(w, src))
    darks = _ids(w, dark)
    n = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y1, y0, -1):
                b = w.b[x, z, y - w.y0]
                if b not in srcs:
                    continue
                above = w.palette[w.b[x, z, y + 1 - w.y0]]
                drip = above in ("minecraft:air",) or "pane" in above or "slab" in above
                exposed = any(w.b[x + dx, z + dz, y - w.y0] == 0 for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if drip and exposed and rng.random() < density:
                    L = int(rng.integers(length[0], length[1] + 1))
                    for k in range(L):
                        if w.b[x, z, y - k - w.y0] in srcs and rng.random() < 0.9 - 0.12 * k:
                            w.b[x, z, y - k - w.y0] = darks[int(rng.integers(0, len(darks)))]
                            n += 1
    return n


def moss(w, box, rng, faces=("north",), src=("light_gray_concrete", "stone", "cobblestone", "smooth_stone", "andesite",
                                              "stone_bricks", "polished_andesite"),
         to=("mossy_cobblestone", "mossy_stone_bricks"), height=3, density=0.35, carpet_on_ledges=True):
    """Moss on shaded lower wall faces (default north) and moss carpet on damp ledges."""
    x0, y0, z0, x1, y1, z1 = box
    srcs = set(_ids(w, src))
    D = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    tos = _ids(w, to)
    n = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                b = w.b[x, z, y - w.y0]
                if b not in srcs:
                    continue
                for f in faces:
                    dx, dz = D[f]
                    if w.b[x + dx, z + dz, y - w.y0] != 0:
                        continue
                    # height above the ground in front of this face
                    g = y
                    while g > w.y0 and w.b[x + dx, z + dz, g - w.y0] == 0:
                        g -= 1
                    if y - g <= height and rng.random() < density * (1.2 - 0.25 * (y - g)):
                        w.b[x, z, y - w.y0] = tos[int(rng.integers(0, len(tos)))]
                        n += 1
                        break
    if carpet_on_ledges:
        mc = w.bid("moss_carpet")
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(y0, y1):
                    b = w.b[x, z, y - w.y0]
                    if b in srcs and w.b[x, z, y + 1 - w.y0] == 0 and rng.random() < density * 0.12:
                        w.b[x, z, y + 1 - w.y0] = mc
                        n += 1
    return n


def break_glass(w, box, rng, frac=0.2, cracked_frac=0.0):
    """Remove a fraction of panes/glass in a box, clustered (one hit breaks neighbours)."""
    x0, y0, z0, x1, y1, z1 = box
    ids = [i for i, s in enumerate(w.palette) if "glass" in s]
    sub = w.b[x0:x1 + 1, z0:z1 + 1, y0 - w.y0:y1 - w.y0 + 1]
    m = np.isin(sub, ids)
    seeds = m & (rng.random(m.shape) < frac / 3)
    grown = ndi.binary_dilation(seeds, iterations=1) & m & (rng.random(m.shape) < 0.7)
    sub[grown] = 0
    return int(grown.sum())


def cracks(w, cells, rng, src_to=None, frac=0.5):
    """Swap blocks along an authored crack path for their damaged counterparts."""
    src_to = src_to or {"stone_bricks": "cracked_stone_bricks", "light_gray_concrete": "andesite",
                        "smooth_stone": "cobblestone", "polished_andesite": "andesite", "bricks": "granite",
                        "deepslate_tiles": "cracked_deepslate_tiles", "polished_blackstone_bricks": "cracked_polished_blackstone_bricks"}
    n = 0
    for (x, y, z) in cells:
        name = w.get(x, y, z).split(":", 1)[1].split("[")[0]
        if name in src_to and rng.random() < frac:
            w.set(x, y, z, src_to[name])
            n += 1
    return n
