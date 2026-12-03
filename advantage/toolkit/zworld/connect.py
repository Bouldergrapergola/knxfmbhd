"""Recompute connection properties of panes, bars, walls and fences the way the
game would on a block update. Writers place these blocks without neighbours
known; nothing updates them after loading, so wrong connections would persist."""
import numpy as np

from .world import split_state
from .blocks import shape_of


def _cls(name):
    n = name.split(":", 1)[1]
    if n.endswith("glass_pane") or n == "iron_bars":
        return "pane"
    if n.endswith("_wall") and "sign" not in n and "banner" not in n and "torch" not in n and "fan" not in n:
        return "wall"
    if n.endswith("_fence") and "gate" not in n:
        return "fence_nether" if "nether" in n else "fence"
    return None


def fix_connections(w, box=None):
    x0, y0, z0, x1, y1, z1 = box or (0, w.y0, 0, w.sx - 1, w.y0 + w.sy - 1, w.sz - 1)
    sub = w.b[x0:x1 + 1, z0:z1 + 1, y0 - w.y0:y1 - w.y0 + 1]
    pal = w.palette
    cls = np.array([_cls(split_state(s)[0]) or "" for s in pal])
    full = np.array([shape_of(s)[0] == "cube" and "leaves" not in s for s in pal])
    is_glass = np.array(["glass" in s and "pane" not in s for s in pal])
    gate = np.array(["fence_gate" in s for s in pal])
    C = cls[sub]
    F = full[sub] | is_glass[sub]
    targets = np.nonzero(C != "")
    if not len(targets[0]):
        return 0

    def nb(arr, dx, dz, fill):
        out = np.full(arr.shape, fill, arr.dtype)
        sx = slice(max(dx, 0), arr.shape[0] + min(dx, 0))
        dx_ = slice(max(-dx, 0), arr.shape[0] - max(dx, 0))
        sz = slice(max(dz, 0), arr.shape[1] + min(dz, 0))
        dz_ = slice(max(-dz, 0), arr.shape[1] - max(dz, 0))
        out[dx_, dz_, :] = arr[sx, sz, :]
        return out
    dirs = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    G = gate[sub]
    conn = {}
    for d, (dx, dz) in dirs.items():
        nC, nF, nG = nb(C, dx, dz, ""), nb(F, dx, dz, False), nb(G, dx, dz, False)
        pane_c = (nC == "pane") | (nC == "wall") | nF
        wall_c = (nC == "wall") | (nC == "pane") | (nC == "fence") | nF | nG
        fence_c = (nC == "fence") | nF | nG
        conn[d] = np.where(C == "pane", pane_c, np.where(C == "wall", wall_c, np.where(C == "fence", fence_c, (nC == "fence_nether") | nF)))
    above = np.zeros_like(C)
    above[:, :, :-1] = C[:, :, 1:]
    aboveF = np.zeros(F.shape, bool)
    aboveF[:, :, :-1] = F[:, :, 1:]
    cache, changed = {}, 0
    for i, j, k in zip(*targets):
        old = pal[sub[i, j, k]]
        name, props = split_state(old)
        c = C[i, j, k]
        e, wv, n, s = (bool(conn[d][i, j, k]) for d in ("east", "west", "north", "south"))
        if c == "wall":
            side = "tall" if (aboveF[i, j, k] or above[i, j, k] == "wall") else "low"
            straight = (e and wv and not n and not s) or (n and s and not e and not wv)
            up = (not straight) or above[i, j, k] == "wall"
            new = dict(props, east=side if e else "none", west=side if wv else "none",
                       north=side if n else "none", south=side if s else "none", up=str(up).lower())
        else:
            new = dict(props, east=str(e).lower(), west=str(wv).lower(), north=str(n).lower(), south=str(s).lower())
        key = (name, tuple(sorted(new.items())))
        st = cache.get(key)
        if st is None:
            st = cache[key] = w.bid(name + "[" + ",".join(f"{a}={b}" for a, b in sorted(new.items())) + "]")
        if st != sub[i, j, k]:
            sub[i, j, k] = st
            changed += 1
    return changed
