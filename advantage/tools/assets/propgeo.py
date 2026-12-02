"""Pure-python/numpy mesh primitives that emit UV *charts*.

Every primitive returns Chart objects: a chart is one planar-ish UV island with
local metric coordinates (metres, y up), so the atlas packer can give it a
rectangle with a deliberate texel density and the painter can draw into it with
real-world units.  Coordinates: metres, Blender Z up, front of prop = -Y.
"""
import math
import numpy as np

EPS = 1e-9


# ----------------------------------------------------------------- transforms
def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def Rx(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])


def Ry(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])


def Rz(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def mul(*ms):
    out = np.eye(4)
    for m in ms:
        out = out @ m
    return out


def about(M, pivot):
    """Apply rotation matrix M about a pivot point."""
    return mul(T(*pivot), M, T(*(-np.asarray(pivot, float))))


def xf_pts(M, P):
    P = np.asarray(P, float)
    return P @ M[:3, :3].T + M[:3, 3]


def xf_dirs(M, N):
    N = np.asarray(N, float)
    inv_t = np.linalg.inv(M[:3, :3]).T
    out = N @ inv_t.T
    l = np.linalg.norm(out, axis=1, keepdims=True)
    return out / np.maximum(l, EPS)


def norm(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), EPS)


# ---------------------------------------------------------------------- chart
class Chart:
    def __init__(self, part, V, N, L, Tr, mat, mult=1.0, paint=None, name="",
                 edges=(True, True, True, True), wrap=(False, False), **params):
        self.part = part
        self.name = name
        self.V = np.asarray(V, float)
        self.N = np.asarray(N, float)
        L = np.asarray(L, float).copy()
        L -= L.min(axis=0)
        self.L = L
        self.Tr = np.asarray(Tr, np.int64).reshape(-1, 3)
        self.mat = mat
        self.mult = mult
        self.paint = list(paint) if paint else []
        self.edges = edges
        self.wrap = wrap
        self.params = params
        self.w = max(float(L[:, 0].max()), 1e-4)
        self.h = max(float(L[:, 1].max()), 1e-4)
        self.rect = None
        self.uv = None

    def apply(self, M):
        self.V = xf_pts(M, self.V)
        self.N = xf_dirs(M, self.N)
        return self

    def drop_degenerate(self):
        a, b, c = (self.V[self.Tr[:, i]] for i in range(3))
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        self.Tr = self.Tr[area > 1e-10]


def recalc_normals(ch):
    """Area-weighted vertex normals, welded by position inside the chart."""
    V, Tr = ch.V, ch.Tr
    a, b, c = (V[Tr[:, i]] for i in range(3))
    fn = np.cross(b - a, c - a)
    key = {}
    ids = np.zeros(len(V), np.int64)
    for i, p in enumerate(np.round(V, 5)):
        ids[i] = key.setdefault(tuple(p), len(key))
    acc = np.zeros((len(key), 3))
    for k in range(3):
        np.add.at(acc, ids[Tr[:, k]], fn)
    acc = acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), EPS)
    ch.N = acc[ids]


# ------------------------------------------------------------------ triangulate
def ear_clip(poly):
    """Triangulate a simple CCW polygon (Nx2). Returns index triples."""
    n = len(poly)
    idx = list(range(n))
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside(p, a, b, c):
        return cross(a, b, p) >= -1e-12 and cross(b, c, p) >= -1e-12 and cross(c, a, p) >= -1e-12

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        ear = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            ear = True
            break
        if not ear:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


# ------------------------------------------------------------------- box faces
FACES = {
    #        normal        u axis        v axis
    "front": ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    "back": ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    "left": ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
    "right": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "top": ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
    "bottom": ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
}


def box_face_chart(part, name, lo, hi, face, mat, mult, paint, params, xf):
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n, u, v = (np.array(a, float) for a in FACES[face])
    # origin corner: the corner where u and v are both at their minimum
    org = np.where(u + v + 0 > 0, lo, hi) if False else None
    corner = np.zeros(3)
    for ax in range(3):
        if abs(u[ax]) > 0:
            corner[ax] = lo[ax] if u[ax] > 0 else hi[ax]
        elif abs(v[ax]) > 0:
            corner[ax] = lo[ax] if v[ax] > 0 else hi[ax]
        else:
            corner[ax] = hi[ax] if n[ax] > 0 else lo[ax]
    w = float(np.dot(hi - lo, np.abs(u)))
    h = float(np.dot(hi - lo, np.abs(v)))
    V = np.array([corner, corner + u * w, corner + u * w + v * h, corner + v * h])
    N = np.tile(n, (4, 1))
    L = np.array([[0, 0], [w, 0], [w, h], [0, h]])
    ch = Chart(part, V, N, L, [(0, 1, 2), (0, 2, 3)], mat, mult=mult, paint=paint,
               name=f"{name}.{face}", **params)
    if xf is not None:
        ch.apply(xf)
    return ch


# ------------------------------------------------------------------------ lathe
def lathe_charts(part, name, profile, segs, mat, mult=1.0, xf=None, subdiv=None,
                 facet=False, crease=35.0, paint=None, phase=0.0, params=None,
                 seg_params=None, seg_mult=None, deform=None, deform_n=False):
    """Revolve profile [(r,z),...] (bottom->top, outside on the right) about Z."""
    prof = np.asarray(profile, float)
    ns = len(prof) - 1
    subdiv = subdiv or [1] * ns
    paint = paint or {}
    seg_params = seg_params or {}
    seg_mult = seg_mult or {}
    n2 = []
    for i in range(ns):
        dr, dz = prof[i + 1] - prof[i]
        l = math.hypot(dr, dz)
        n2.append(np.array([dz / l, -dr / l]) if l > EPS else np.array([1.0, 0.0]))
    cr = math.cos(math.radians(crease))

    def vn(i, end):  # normal at profile segment i, end 0=start 1=end (smoothed vs neighbour)
        me = n2[i]
        j = i - 1 if end == 0 else i + 1
        if 0 <= j < ns and np.dot(me, n2[j]) > cr:
            m = me + n2[j]
            return m / np.linalg.norm(m)
        return me

    charts = []
    th = phase + np.arange(segs + 1) * 2 * math.pi / segs
    for i in range(ns):
        r0, z0 = prof[i]; r1, z1 = prof[i + 1]
        if abs(r0) < EPS and abs(r1) < EPS:
            continue
        sd = subdiv[i]
        t = np.linspace(0, 1, sd + 1)
        rr = r0 + (r1 - r0) * t
        zz = z0 + (z1 - z0) * t
        nrm2 = np.array([(1 - a) * vn(i, 0) + a * vn(i, 1) for a in t])
        nrm2 /= np.maximum(np.linalg.norm(nrm2, axis=1, keepdims=True), EPS)
        seglen = math.hypot(r1 - r0, z1 - z0)
        horizontal = abs(z1 - z0) < 1e-9
        ravg = max((r0 + r1) / 2, 1e-4)
        rmax = max(r0, r1)
        if facet:
            cols = segs
        else:
            cols = segs + 1
        V = []; Nn = []; L = []
        if facet:
            chord = 2 * ravg * math.sin(math.pi / segs)
            for c in range(segs):
                for a in range(2):
                    ang = th[c + a]
                    for k in range(sd + 1):
                        V.append((rr[k] * math.cos(ang), rr[k] * math.sin(ang), zz[k]))
                        am = (th[c] + th[c + 1]) / 2
                        Nn.append((nrm2[k][0] * math.cos(am), nrm2[k][0] * math.sin(am), nrm2[k][1]))
                        if horizontal:
                            L.append((rr[k] * math.cos(ang) + rmax, rr[k] * math.sin(ang) + rmax))
                        else:
                            L.append((c * chord + a * chord, seglen * t[k]))
            rows = sd + 1
            Tr = []
            for c in range(segs):
                b0 = c * 2 * rows
                for k in range(sd):
                    a_, b_ = b0 + k, b0 + rows + k
                    Tr += [(a_, b_, b_ + 1), (a_, b_ + 1, a_ + 1)]
        else:
            for c in range(cols):
                for k in range(sd + 1):
                    V.append((rr[k] * math.cos(th[c]), rr[k] * math.sin(th[c]), zz[k]))
                    Nn.append((nrm2[k][0] * math.cos(th[c]), nrm2[k][0] * math.sin(th[c]), nrm2[k][1]))
                    if horizontal:
                        L.append((rr[k] * math.cos(th[c]) + rmax, rr[k] * math.sin(th[c]) + rmax))
                    else:
                        L.append(((th[c] - th[0]) * ravg, seglen * t[k]))
            rows = sd + 1
            Tr = []
            for c in range(segs):
                for k in range(sd):
                    a_ = c * rows + k; b_ = (c + 1) * rows + k
                    Tr += [(a_, b_, b_ + 1), (a_, b_ + 1, a_ + 1)]
        V = np.array(V); Nn = np.array(Nn); L = np.array(L)
        if horizontal and z1 < z0 - 1e-12:
            pass
        if horizontal and nrm2[0][1] < 0:  # downward facing cap: mirror u so graphics read from outside
            L[:, 0] = 2 * rmax - L[:, 0]
        prm = dict(params or {})
        prm.update(seg_params.get(i, {}))
        if horizontal:
            prm["disc"] = (rmax, rmax, rmax, min(r0, r1))
        edges = (True, True, True, True) if horizontal else (False, False, True, True)
        ch = Chart(part, V, Nn, L, Tr, mat, mult=seg_mult.get(i, mult),
                   paint=paint.get(i, []), name=f"{name}.s{i}", edges=edges,
                   wrap=(not horizontal and not facet, False), **prm)
        ch.drop_degenerate()
        if deform is not None:
            V2 = deform(ch.V, ch.N, i)
            if np.abs(V2 - ch.V).max() > 1e-7:
                ch.V = V2
                recalc_normals(ch)
        if xf is not None:
            ch.apply(xf)
        charts.append(ch)
    return charts


# ------------------------------------------------------------------------ sweep
def sweep_charts(part, name, path, radius, segs, mat, mult=1.0, xf=None, closed=False,
                 caps=True, paint=None, params=None, n0=None):
    P = np.asarray(path, float)
    K = len(P)
    rad = np.full(K, radius, float) if np.isscalar(radius) else np.asarray(radius, float)
    if closed:
        tan = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        tan = np.gradient(P, axis=0)
    tan = tan / np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), EPS)
    if n0 is None:
        a = np.eye(3)[np.argmin(np.abs(tan[0]))]
        n0 = a - np.dot(a, tan[0]) * tan[0]
    N0 = norm(n0)
    Ns = [N0]
    for k in range(1, K):
        n = Ns[-1] - np.dot(Ns[-1], tan[k]) * tan[k]
        Ns.append(norm(n))
    Ns = np.array(Ns)
    Bs = np.cross(tan, Ns)
    rows = K + 1 if closed else K
    idx = list(range(K)) + ([0] if closed else [])
    seglen = np.linalg.norm(np.diff(P, axis=0), axis=1)
    if closed:
        seglen = np.append(seglen, np.linalg.norm(P[0] - P[-1]))
    cum = np.concatenate([[0], np.cumsum(seglen)])[:rows]
    phis = np.arange(segs + 1) * 2 * math.pi / segs
    V = []; Nn = []; L = []
    rm = float(np.mean(rad))
    for ri, k in enumerate(idx):
        for j, ph in enumerate(phis):
            d = math.cos(ph) * Ns[k] + math.sin(ph) * Bs[k]
            V.append(P[k] + rad[k] * d); Nn.append(d)
            L.append((ph * rm, cum[ri]))
    Tr = []
    for ri in range(rows - 1):
        for j in range(segs):
            a = ri * (segs + 1) + j; b = a + 1; c = b + (segs + 1); d = a + (segs + 1)
            Tr += [(a, b, c), (a, c, d)]
    prm = dict(params or {})
    out = [Chart(part, V, Nn, L, Tr, mat, mult=mult, paint=(paint or {}).get("body", []),
                 name=f"{name}.body", edges=(False, False, True, True),
                 wrap=(True, closed), **prm)]
    if caps and not closed:
        for which in (0, 1):
            k = 0 if which == 0 else K - 1
            ring = [P[k] + rad[k] * (math.cos(ph) * Ns[k] + math.sin(ph) * Bs[k]) for ph in phis[:-1]]
            Vc = np.array([P[k]] + ring)
            nrm = -tan[k] if which == 0 else tan[k]
            Nc = np.tile(nrm, (len(Vc), 1))
            sg_ = -1.0 if which == 0 else 1.0
            Lc = np.array([(rad[k], rad[k])] + [(rad[k] + sg_ * rad[k] * math.cos(ph), rad[k] + rad[k] * math.sin(ph))
                                                 for ph in phis[:-1]])
            tr = []
            for j in range(segs):
                a, b = 1 + j, 1 + (j + 1) % segs
                tr.append((0, a, b) if which == 1 else (0, b, a))
            c = Chart(part, Vc, Nc, Lc, tr, mat, mult=mult * 0.5, name=f"{name}.cap{which}",
                      disc=(rad[k], rad[k], rad[k], 0.0), **prm)
            out.append(c)
    if xf is not None:
        for c in out:
            c.apply(xf)
    return out


# ------------------------------------------------------------------------ prism
def prism_charts(part, name, poly, depth, mat, mult=1.0, xf=None, smooth=False,
                 crease=35.0, paint=None, params=None, caps=(True, True)):
    """Extrude CCW polygon (Nx2, XY plane) from z=0 to z=depth."""
    poly = np.asarray(poly, float)
    n = len(poly)
    e = np.roll(poly, -1, 0) - poly
    el = np.linalg.norm(e, axis=1)
    en = np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(el[:, None], EPS)
    cr = math.cos(math.radians(crease))
    # per-edge start/end normals
    ns = en.copy(); ne = en.copy()
    if smooth:
        for i in range(n):
            prev = en[i - 1]
            if np.dot(prev, en[i]) > cr:
                m = norm(prev + en[i]); ns[i] = m; ne[i - 1] = m
    cum = np.concatenate([[0], np.cumsum(el)])
    V = []; Nn = []; L = []; Tr = []
    for i in range(n):
        p0, p1 = poly[i], poly[(i + 1) % n]
        b = len(V)
        V += [(p0[0], p0[1], 0), (p1[0], p1[1], 0), (p1[0], p1[1], depth), (p0[0], p0[1], depth)]
        Nn += [(*ns[i], 0), (*ne[i], 0), (*ne[i], 0), (*ns[i], 0)]
        L += [(cum[i], 0), (cum[i + 1], 0), (cum[i + 1], depth), (cum[i], depth)]
        Tr += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    prm = dict(params or {})
    out = [Chart(part, V, Nn, L, Tr, mat, mult=mult, paint=(paint or {}).get("side", []), name=f"{name}.side", **prm)]
    tris = ear_clip(poly)
    mn = poly.min(0); mx = poly.max(0)
    if caps[0]:
        Vt = [(p[0], p[1], depth) for p in poly]
        Lt = [(p[0] - mn[0], p[1] - mn[1]) for p in poly]
        out.append(Chart(part, Vt, [(0, 0, 1)] * n, Lt, tris, mat, mult=mult,
                         paint=(paint or {}).get("top", []), name=f"{name}.top", **prm))
    if caps[1]:
        Vb = [(p[0], p[1], 0) for p in poly]
        Lb = [(mx[0] - p[0], p[1] - mn[1]) for p in poly]
        out.append(Chart(part, Vb, [(0, 0, -1)] * n, Lb, [(a, c, b) for a, b, c in tris], mat,
                         mult=mult * 0.5, paint=(paint or {}).get("bottom", []),
                         name=f"{name}.bottom", **prm))
    if xf is not None:
        for c in out:
            c.apply(xf)
    return out


# ----------------------------------------------------------------- 2D helpers
def rrect_poly(w, h, r, n=5, cx=0.0, cy=0.0):
    r = min(r, w / 2, h / 2)
    pts = []
    for (ox, oy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                         (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)))
    return np.array(pts)


def circle_poly(r, n=24, cx=0.0, cy=0.0, a0=0.0):
    return np.array([(cx + r * math.cos(a0 + 2 * math.pi * i / n),
                      cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)])


def fillet_path(pts, r, n=6):
    pts = [np.asarray(p, float) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        d0 = norm(p1 - p0); d2 = norm(p2 - p1)
        ang = math.acos(max(-1, min(1, float(np.dot(d0, d2)))))
        t = min(r * math.tan(ang / 2), np.linalg.norm(p1 - p0) * 0.49, np.linalg.norm(p2 - p1) * 0.49)
        e = p1 - d0 * t; x = p1 + d2 * t
        for k in range(n + 1):
            s = k / n
            out.append((1 - s) ** 2 * e + 2 * s * (1 - s) * p1 + s ** 2 * x)
    out.append(pts[-1])
    return np.array(out)


def arc_path(center, radius, a0, a1, n, plane="xy"):
    c = np.asarray(center, float)
    pts = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        ca, sa = radius * math.cos(a), radius * math.sin(a)
        if plane == "xy":
            pts.append(c + (ca, sa, 0))
        elif plane == "xz":
            pts.append(c + (ca, 0, sa))
        else:
            pts.append(c + (0, ca, sa))
    return np.array(pts)
