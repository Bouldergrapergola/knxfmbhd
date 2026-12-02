"""Voxel world -> quad mesh arrays for Blender preview renders."""
import numpy as np

from .blocks import color_of, shape_of

# face corner offsets in Minecraft (x, y, z); array axes are (x, z, y)
FACES = [
    ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
    ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
    ((0, 0, 1), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]),    # +y (array axis 2)
    ((0, 0, -1), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),   # -y
    ((0, 1, 0), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),    # +z (array axis 1)
    ((0, -1, 0), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]),   # -z
]


def _nb(m, d):
    out = np.zeros_like(m)
    src = [slice(max(k, 0), m.shape[i] + min(k, 0)) for i, k in enumerate(d)]
    dst = [slice(max(-k, 0), m.shape[i] - max(k, 0)) for i, k in enumerate(d)]
    out[tuple(dst)] = m[tuple(src)]
    return out


def _box_faces(a):
    ax, ay, az, bx, by, bz = a
    return [
        [(bx, ay, az), (bx, by, az), (bx, by, bz), (bx, ay, bz)],
        [(ax, ay, az), (ax, ay, bz), (ax, by, bz), (ax, by, az)],
        [(ax, by, az), (ax, by, bz), (bx, by, bz), (bx, by, az)],
        [(ax, ay, az), (bx, ay, az), (bx, ay, bz), (ax, ay, bz)],
        [(ax, ay, bz), (bx, ay, bz), (bx, by, bz), (ax, by, bz)],
        [(ax, ay, az), (ax, by, az), (bx, by, az), (bx, ay, az)],
    ]


def build_mesh(w, box=None, clip_y=None, plants=True):
    x0, y0, z0, x1, y1, z1 = box or (0, w.y0, 0, w.sx - 1, w.y0 + w.sy - 1, w.sz - 1)
    if clip_y is not None:
        y1 = min(y1, clip_y)
    b = w.b[x0:x1 + 1, z0:z1 + 1, y0 - w.y0:y1 - w.y0 + 1]
    kinds = [shape_of(s) for s in w.palette]
    kind = np.array([k[0] for k in kinds])
    lin = (np.array([color_of(s) for s in w.palette], np.float32) / 255.0) ** 2.2
    cube, water = (kind == "cube")[b], (kind == "water")[b]
    out = {g: ([], []) for g in ("opaque", "water", "glass", "emissive")}

    def emit(group, xs, zs, ys, corners, drop=0.0):
        if not len(xs):
            return
        base = np.stack([xs + x0, ys + y0, zs + z0], 1).astype(np.float32)
        v = base[:, None, :] + np.asarray(corners, np.float32)[None, :, :]
        if drop:
            v[:, :, 1] -= drop
        h = ((xs * 73856093) ^ (ys * 19349663) ^ (zs * 83492791)) & 1023
        col = lin[b[xs, zs, ys]] * (0.88 + 0.24 * h[:, None].astype(np.float32) / 1023.0)
        out[group][0].append(v.reshape(-1, 3))
        out[group][1].append(col.astype(np.float32))
    for d, corners in FACES:
        vis = cube & ~_nb(cube, d)
        if d == (0, 0, -1):
            vis[:, :, 0] = False
        emit("opaque", *np.nonzero(vis), corners)
        vis = water & ~_nb(water, d) & ~_nb(cube, d)
        if d == (0, 0, -1):
            vis[:, :, 0] = False
        emit("water", *np.nonzero(vis), corners, drop=0.12 if d == (0, 0, 1) else 0.0)
    other = ~cube & ~water & (b != 0)
    xs, zs, ys = np.nonzero(other)
    ids = b[xs, zs, ys]
    for pid in np.unique(ids):
        k, boxes = kinds[int(pid)]
        if k == "none" or (not plants and boxes and boxes[0][4] == 0.55):
            continue
        sel = ids == pid
        for bx in boxes:
            for corners in _box_faces(bx):
                emit({"boxes": "opaque", "glass": "glass", "emissive": "emissive"}[k], xs[sel], zs[sel], ys[sel], corners)
    res, stats = {}, {}
    for g, (vs, cs) in out.items():
        v = np.concatenate(vs) if vs else np.zeros((0, 3), np.float32)
        res[g + "_v"] = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(np.float32)  # Blender: x, -z, y(up)
        res[g + "_c"] = np.concatenate(cs) if cs else np.zeros((0, 3), np.float32)
        stats[g] = int(len(v) // 4)
    return res, stats
