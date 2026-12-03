"""Walkability / reachability on the voxel grid (approximate player movement).

A cell (x, y, z) is standable when the body cells y and y+1 are passable and the
block below supports a player, or the cell holds a ladder or water. Moves: to a
horizontal neighbour with dy in [-3, +1] (step/jump up 1, safe drop up to 3),
and vertically along ladders and through water. Doors (any kind) count as
passable: locks are gameplay logic. Fences, walls, panes and bars block.
Approximation notes: slabs/stairs are treated as full supports and full
obstacles (players can in fact step 0.5 up), so results are conservative.
"""
import numpy as np

PASS_SUFFIX = ("_carpet", "_pressure_plate", "_button", "_sign", "_wall_sign", "_banner", "_door", "rail",
               "_sapling", "torch", "_rail")
PASS_NAMES = {"air", "cave_air", "light", "short_grass", "tall_grass", "fern", "large_fern", "dead_bush", "vine",
              "glow_lichen", "moss_carpet", "lever", "ladder", "water", "snow", "cobweb", "sweet_berry_bush", "azalea",
              "flowering_azalea", "dandelion", "poppy", "brown_mushroom", "red_mushroom", "hanging_roots", "chain",
              "tripwire_hook", "structure_void", "redstone_wire"}
BLOCKING_SUFFIX = ("_fence", "_wall", "_pane", "iron_bars", "_fence_gate")


def _name(s):
    return s.split("[")[0].split(":", 1)[1]


def passable_ids(w):
    out = []
    for i, s in enumerate(w.palette):
        n = _name(s)
        if n in PASS_NAMES or n.endswith(PASS_SUFFIX):
            out.append(i)
        elif n.endswith("_trapdoor") and "open=true" in s:
            out.append(i)
        elif n.endswith("_trapdoor") and "half=top" in s:
            pass
    return np.array(out, np.int64)


def classify(w, sub):
    pal = w.palette
    names = [_name(s) for s in pal]
    passable = np.zeros(len(pal), bool)
    passable[passable_ids(w)] = True
    ladder = np.array([n in ("ladder", "vine") for n in names])
    water = np.array([n == "water" or "waterlogged=true" in s for n, s in zip(names, pal)])
    blocking_nosupport = np.array([n.endswith(BLOCKING_SUFFIX) or n == "iron_bars" for n in names])
    support = ~passable & ~blocking_nosupport
    return passable[sub], support[sub], ladder[sub], water[sub]


def reach(w, box, seeds, max_iter=4000):
    """box=(x0,y0,z0,x1,y1,z1). seeds: list of (x,y,z) standing cells. Returns reached mask and helpers."""
    x0, y0, z0, x1, y1, z1 = box
    sub = w.b[x0:x1 + 1, z0:z1 + 1, y0 - w.y0:y1 - w.y0 + 1]
    Pz, S, L, Wt = classify(w, sub)
    head = np.zeros_like(Pz)
    head[:, :, :-1] = Pz[:, :, 1:]
    below_sup = np.zeros_like(S)
    below_sup[:, :, 1:] = S[:, :, :-1]
    stand = Pz & head & (below_sup | L | Wt)
    climb = L | Wt
    R = np.zeros_like(stand)
    for (x, y, z) in seeds:
        i, j, k = x - x0, z - z0, y - y0
        if 0 <= i < R.shape[0] and 0 <= j < R.shape[1] and 0 <= k < R.shape[2]:
            R[i, j, k] = stand[i, j, k]

    def shift(a, dx, dz, dy):
        out = np.zeros_like(a)
        sx = slice(max(-dx, 0), a.shape[0] - max(dx, 0))
        tx = slice(max(dx, 0), a.shape[0] - max(-dx, 0))
        sz = slice(max(-dz, 0), a.shape[1] - max(dz, 0))
        tz = slice(max(dz, 0), a.shape[1] - max(-dz, 0))
        sy = slice(max(-dy, 0), a.shape[2] - max(dy, 0))
        ty = slice(max(dy, 0), a.shape[2] - max(-dy, 0))
        out[tx, tz, ty] = a[sx, sz, sy]
        return out
    it = 0
    while it < max_iter:
        it += 1
        N = R.copy()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (-3, -2, -1, 0, 1):
                N |= shift(R, dx, dz, dy) & stand
        N |= shift(R & climb, 0, 0, 1) & (stand | climb & Pz)
        N |= shift(R, 0, 0, -1) & (stand | climb & Pz)
        if (N == R).all():
            break
        R = N
    return dict(reached=R, stand=stand, iterations=it, box=box)


def report(res, targets, rooms):
    x0, y0, z0, x1, y1, z1 = res["box"]
    R, St = res["reached"], res["stand"]

    def ok(p, rad=1):
        x, y, z = p
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                for dy in (0, 1, -1):
                    i, j, k = x + dx - x0, z + dz - z0, y + dy - y0
                    if 0 <= i < R.shape[0] and 0 <= j < R.shape[1] and 0 <= k < R.shape[2] and R[i, j, k]:
                        return True
        return False
    t = {k: ok(v) for k, v in targets.items()}
    rr = {}
    for r in rooms:
        rx0, rz0, rx1, rz1 = r["rect"]
        k = r["floor_y"] + 1 - y0
        if not (0 <= k < R.shape[2]):
            continue
        st = St[rx0 - x0:rx1 - x0 + 1, rz0 - z0:rz1 - z0 + 1, k]
        rc = R[rx0 - x0:rx1 - x0 + 1, rz0 - z0:rz1 - z0 + 1, k]
        rr[r["id"]] = dict(standable=int(st.sum()), reached=int(rc.sum()),
                           fraction=round(float(rc.sum()) / max(1, int(st.sum())), 3))
    return dict(iterations=res["iterations"], targets=t, targets_unreached=[k for k, v in t.items() if not v],
                rooms=rr, rooms_unreached=[k for k, v in rr.items() if v["reached"] == 0],
                standable_cells=int(St.sum()), reached_cells=int(R.sum()))
