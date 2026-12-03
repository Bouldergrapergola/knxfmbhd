"""Recompute connection properties of panes, bars, walls and fences the way the
game would on a block update. Writers place these blocks without neighbours
known; nothing updates them after loading, so wrong connections would persist.
Works on the coordinates of connectable cells only (fast for whole maps)."""
import numpy as np

from .world import split_state
from .blocks import shape_of


def _cls(name):
    n = name.split(":", 1)[1]
    if n.endswith("glass_pane") or n == "iron_bars":
        return 1   # pane
    if n.endswith("_wall") and not any(k in n for k in ("sign", "banner", "torch", "fan", "head", "skull")):
        return 2   # wall
    if n.endswith("_fence") and "gate" not in n:
        return 4 if "nether" in n else 3
    return 0


def fix_connections(w, box=None):
    x0, y0, z0, x1, y1, z1 = box or (0, w.y0, 0, w.sx - 1, w.y0 + w.sy - 1, w.sz - 1)
    sub = w.b[x0:x1 + 1, z0:z1 + 1, y0 - w.y0:y1 - w.y0 + 1]
    pal = w.palette
    cls_l = np.array([_cls(split_state(s)[0]) for s in pal], np.int8)
    full_l = np.array([(shape_of(s)[0] == "cube" and "leaves" not in s) or ("glass" in s and "pane" not in s)
                       for s in pal])
    gate_l = np.array(["fence_gate" in s for s in pal])
    ids = np.nonzero(cls_l)[0]
    if not len(ids):
        return 0
    I, J, K = np.nonzero(np.isin(sub, ids))
    if not len(I):
        return 0
    shp = sub.shape

    def look(di, dj, dk):
        ii, jj, kk = I + di, J + dj, K + dk
        ok = (ii >= 0) & (ii < shp[0]) & (jj >= 0) & (jj < shp[1]) & (kk >= 0) & (kk < shp[2])
        v = np.zeros(len(I), np.int64)
        v[ok] = sub[ii[ok], jj[ok], kk[ok]]
        return v
    me = sub[I, J, K].astype(np.int64)
    C = cls_l[me]
    bits = np.zeros(len(I), np.int64)
    for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, -1), (0, 1))):      # east, west, north, south
        nb = look(dx, dz, 0)
        nC, nF, nG = cls_l[nb], full_l[nb], gate_l[nb]
        c = np.where(C == 1, (nC == 1) | (nC == 2) | nF,
            np.where(C == 2, (nC == 1) | (nC == 2) | (nC == 3) | nF | nG,
            np.where(C == 3, (nC == 3) | nF | nG, (nC == 4) | nF)))
        bits |= c.astype(np.int64) << k
    ab = look(0, 0, 1)
    bits |= (full_l[ab] | (cls_l[ab] == 2)).astype(np.int64) << 4
    bits |= (cls_l[ab] == 2).astype(np.int64) << 5
    key = me * 64 + bits
    uk, inv = np.unique(key, return_inverse=True)
    new_ids = np.empty(len(uk), np.uint16)
    for i, k in enumerate(uk):
        pid, b = int(k) // 64, int(k) % 64
        name, props = split_state(pal[pid])
        e, wv, n, s = (bool(b >> j & 1) for j in range(4))
        if cls_l[pid] == 2:
            side = "tall" if b >> 4 & 1 else "low"
            straight = (e and wv and not n and not s) or (n and s and not e and not wv)
            up = (not straight) or bool(b >> 5 & 1)
            new = dict(props, east=side if e else "none", west=side if wv else "none",
                       north=side if n else "none", south=side if s else "none", up=str(up).lower())
        else:
            new = dict(props, east=str(e).lower(), west=str(wv).lower(), north=str(n).lower(), south=str(s).lower())
        new_ids[i] = w.bid(name + "[" + ",".join(f"{a}={v}" for a, v in sorted(new.items())) + "]")
    newv = new_ids[inv]
    changed = int((me != newv).sum())
    sub[I, J, K] = newv
    return changed
