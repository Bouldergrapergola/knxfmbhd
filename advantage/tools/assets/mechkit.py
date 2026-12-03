"""mechkit - helpers for the mechanical / electrical prop batch (SPILLWAY, Varda HPP).

Wraps propkit.Kit without modifying it:
  * MKit(zoff=...)   weathering is height dependent (rust rises from the floor, silt tide line); wall / ceiling /
                     linear props are built at their real mounting height so they do not get floor wear.
  * extra materials  (registered into proppaint.MATS)
  * profile_sweep    arbitrary 2D profile swept along a polyline (rails, ducts, bends)
  * annulus          flat square frame with a circular opening (fan housings)
  * small hardware   glands, bolt circles, hinges, label plates
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *            # noqa: F401,F403
from propkit import Kit, Chart, ear_clip, recalc_normals, T, Rx, Ry, Rz, mul, norm, Ink, INK, Mat
import proppaint
import propgeo

ROOT_DEFAULT = "/tmp/hoplite/workspace/advantage/assets/props"

# ------------------------------------------------------------------ materials
for _m in (
    Mat("switchgear_grey", (136, 144, 136), 0.5, wear=0.5, rust=0.35, primer=(104, 60, 46)),
    Mat("blue_enamel", (58, 84, 106), 0.45, wear=0.55, rust=0.4, primer=(112, 58, 44)),
    Mat("sage_light", (150, 160, 140), 0.5, wear=0.45, rust=0.3, primer=(104, 62, 48)),
    Mat("pipe_grey", (148, 154, 150), 0.5, wear=0.5, rust=0.45, primer=(98, 54, 42)),
    Mat("ext_red", (160, 32, 26), 0.32, wear=0.45, rust=0.35, primer=(120, 74, 60)),
    Mat("cable_black", (24, 24, 25), 0.55, rustable=False, wear=0.0, rust=0.0, dust=0.9, grime=0.6),
    Mat("cable_grey", (92, 94, 92), 0.55, rustable=False, wear=0.0, rust=0.0, dust=0.9, grime=0.6),
    Mat("cable_brown", (84, 58, 40), 0.55, rustable=False, wear=0.0, rust=0.0, dust=0.9, grime=0.6),
    Mat("glass", (122, 138, 134), 0.12, rustable=False, wear=0.0, rust=0.0, dust=0.9, grime=0.8, streak=0.8),
    Mat("lead", (96, 100, 104), 0.62, 0.45, tex="cast", rustable=False, wear=0.0, rust=0.0, dust=0.6),
    Mat("pp_case", (128, 134, 112), 0.35, rustable=False, wear=0.0, rust=0.0, dust=0.8, grime=0.7),
    Mat("hardwood", (96, 64, 40), 0.75, rustable=False, wear=0.0, rust=0.0, dust=0.7, grime=0.8),
    Mat("insulation", (92, 90, 84), 0.9, rustable=False, wear=0.0, rust=0.0, dust=0.8, grime=0.8),
):
    proppaint.MATS[_m.name] = _m

H_INK = lambda h: Ink(None, None, None, h)
WHITE, BLACK, YEL, RED = INK["white"], INK["black"], INK["yellow"], INK["red"]
IVORY_INK = Ink((196, 188, 160), 0.5, 0.0, 0.56)
DARK_INK = Ink((24, 22, 20), 0.5, 0.0, 0.42)
BRASS_INK = Ink((172, 132, 64), 0.4, 1.0, 0.56)

# axis frames ---------------------------------------------------------------
# profile (a, b) -> world (y, z), extrusion axis local +Z -> world +X
CYC = np.eye(4)
CYC[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)


def along_x(x=0.0, y=0.0, z=0.0):
    return mul(T(x, y, z), CYC)


def front(x, z, y, rot=0.0):
    """Frame on a -Y facing surface at plane y: local +Z points out (-Y), +X right, +Y up."""
    return mul(T(x, y, z), Rx(90), Rz(rot))


def out_x(x, y, z, sign=1.0):
    """Frame whose local +Z points along +X (sign=+1) or -X (sign=-1)."""
    return mul(T(x, y, z), Ry(90 * sign))


def side_r(x, y, z, rot=0.0):
    """Frame on a +X facing surface: local +Z -> +X, local +X -> +Y?  (y toward the back)."""
    return mul(T(x, y, z), Ry(90), Rz(rot))


class MKit(Kit):
    def __init__(self, pid, seed=1, flood_h=None, zoff=0.0):
        super().__init__(pid, seed=seed, flood_h=flood_h)
        self.zoff = zoff

    def _shift(self, dz):
        if dz:
            for ch in self.charts:
                ch.V = ch.V + np.array([0.0, 0.0, dz])

    def bake(self, outdir, verbose=True):
        self._shift(self.zoff)
        try:
            Kit.bake(self, outdir, verbose)
        finally:
            self._shift(-self.zoff)

    def _write_mesh(self, outdir):
        self._shift(-self.zoff)
        try:
            Kit._write_mesh(self, outdir)
        finally:
            self._shift(self.zoff)
        bad = []
        for ch in self.charts:
            a, b, c = (ch.V[ch.Tr[:, i]] for i in range(3))
            d = np.einsum("ij,ij->i", np.cross(b - a, c - a), ch.N[ch.Tr[:, 0]] + ch.N[ch.Tr[:, 1]] + ch.N[ch.Tr[:, 2]])
            if (d < 0).any():
                bad.append((ch.name, int((d < 0).sum()), len(d)))
        if bad:
            print("   winding disagrees with normals:", bad)

    # ---------------------------------------------------------------- generic
    def profile_sweep(self, part, name, path, prof, mat, up=(0, 0, 1), mult=1.0, caps=True, **params):
        return self._add(profile_sweep_charts(part, name, path, prof, mat, up=up, mult=mult, caps=caps, params=params))

    def annulus(self, part, name, hx, hy, r_in, mat, xf=None, n=48, down=False, mult=1.0, **params):
        return self._add([annulus_chart(part, name, hx, hy, r_in, mat, xf, n, down, mult, params)])

    def tube(self, part, name, pts, r, mat, segs=10, fillet=0.0, mult=0.6, caps=True, **kw):
        """Sweep a round tube along pts (optionally filleted)."""
        p = fillet_path(pts, fillet, 6) if fillet > 0 else np.asarray(pts, float)
        return self.sweep(part, name, p, r, segs, mat, mult=mult, caps=caps, **kw)

    def plate(self, part, name, cx, cz, w, h, y, lines, mat="ivory", ink=None, xf=None, thick=0.003, screws=True,
              border=True, mult=3.0, wear=0.0, rust=0.0, dust=0.4):
        """Label plate on a -Y facing surface at plane y.  lines = [(text, y_frac, h_frac, kind)]."""
        ink = ink or DARK_INK
        base = {"ivory": Ink((196, 188, 160), 0.45, 0.0, 0.56), "brass": BRASS_INK,
                "black": Ink((26, 24, 23), 0.35, 0.0, 0.56), "white": Ink((214, 210, 192), 0.45, 0.0, 0.56),
                "yellow": Ink((212, 168, 34), 0.5, 0.0, 0.56), "red": Ink((160, 34, 26), 0.5, 0.0, 0.56),
                "green": Ink((44, 98, 64), 0.5, 0.0, 0.56)}[mat if isinstance(mat, str) else "ivory"]

        def art(P):
            P.rect(0, 0, P.w, P.h, base, r=0.002)
            if border:
                P.frame(0.0025, 0.0025, P.w - 0.0025, P.h - 0.0025, 0.0010, ink)
            for t, yf, hf, kind in lines:
                P.text(t, P.w / 2, P.h * yf, P.h * hf, ink, kind=kind)
            if screws and w > 0.05:
                for x in (0.007, P.w - 0.007):
                    P.screw(x, P.h / 2, 0.0026)
        faces = {"front": {"paint": [art], "mult": mult}}
        for f in ("back", "left", "right", "top", "bottom"):
            faces[f] = {"mult": 0.1}
        m = {"ivory": "ivory", "brass": "brass", "black": "bakelite"}.get(mat, "ivory")
        base_xf = T(cx, 0, cz) if xf is None else mul(xf, T(cx, 0, cz))
        return self.box(part, (-w / 2, y - thick, -h / 2), (w / 2, y, h / 2), m, xf=base_xf, name=name,
                        faces=faces, wear=wear, rust=rust, dust=dust)

    def gland(self, part, name, xf, r=0.012, mat="brass"):
        """Cable gland, axis +Z local from z=0: hex nut + dome cap + thread."""
        out = self.hexbolt(part, name + ".nut", xf, r * 3.1, r * 0.9, mat, mult=0.5)
        out += self.lathe(part, name + ".dome", [(r * 1.25, r * 0.9), (r * 1.2, r * 1.9), (r * 0.85, r * 2.6), (r * 0.5, r * 2.9)],
                          10, mat, xf=xf, mult=0.5, crease=60)
        return out

    def bolt_circle(self, part, name, xf, rc, n, af, h, mat="zinc", a0=0.0, mult=0.3, **params):
        out = []
        for k in range(n):
            a = math.radians(a0 + 360.0 * k / n)
            out += self.hexbolt(part, f"{name}{k}", mul(xf, T(rc * math.cos(a), rc * math.sin(a), 0)), af, h, mat,
                                mult=mult, **params)
        return out

    def barrel_hinge(self, part, name, x, y, z0, z1, r=0.008, mat="galv"):
        return self.cyl(part, name, r, z0, z1, 10, mat, xf=T(x, y, 0), mult=0.4)


# ------------------------------------------------------------------ profile sweep
def profile_sweep_charts(part, name, path, prof, mat, up=(0, 0, 1), mult=1.0, caps=True, params=None):
    """Sweep a closed 2D profile [(a, b), ...] along a 3D polyline.  a = lateral (left of travel), b = up.
    One chart per profile edge (u = path length, v = edge length) so wear follows every fold."""
    P = np.asarray(path, float)
    prof = np.asarray(prof, float)
    K = len(P); n = len(prof)
    up = norm(up)
    tan = np.gradient(P, axis=0) if K > 2 else np.tile(P[1] - P[0], (K, 1))
    tan = tan / np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
    lat = np.array([norm(np.cross(up, t)) for t in tan])
    upv = np.array([norm(np.cross(t, l)) for t, l in zip(tan, lat)])
    area = 0.5 * np.sum(prof[:, 0] * np.roll(prof[:, 1], -1) - np.roll(prof[:, 0], -1) * prof[:, 1])
    sgn = 1.0 if area > 0 else -1.0            # CCW in (a,b): outward = right perpendicular
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    elen = np.linalg.norm(np.roll(prof, -1, 0) - prof, axis=1)
    ecum = np.concatenate([[0], np.cumsum(elen)])
    charts = []
    for i in range(n):
        p0, p1 = prof[i], prof[(i + 1) % n]
        e = p1 - p0
        ln = np.linalg.norm(e)
        if ln < 1e-7:
            continue
        n2 = sgn * np.array([e[1], -e[0]]) / ln
        V = []; Nn = []; L = []
        for k in range(K):
            for j, pp in enumerate((p0, p1)):
                V.append(P[k] + pp[0] * lat[k] + pp[1] * upv[k])
                Nn.append(n2[0] * lat[k] + n2[1] * upv[k])
                L.append((cum[k], ecum[i + j] - ecum[i]))
        Tr = []
        for k in range(K - 1):
            a = 2 * k; b = 2 * k + 1; c = 2 * (k + 1) + 1; d = 2 * (k + 1)
            Tr += [(a, b, c), (a, c, d)]
        V = np.array(V); Nn = np.array(Nn)
        # winding must agree with the outward normal
        t0 = Tr[0]
        gn = np.cross(V[t0[1]] - V[t0[0]], V[t0[2]] - V[t0[0]])
        if np.dot(gn, Nn[t0[0]]) < 0:
            Tr = [(a, c, b) for a, b, c in Tr]
        charts.append(Chart(part, V, Nn, L, Tr, mat, mult=mult, name=f"{name}.e{i}", **(params or {})))
    if caps:
        poly = prof if area > 0 else prof[::-1]
        tris = ear_clip([tuple(p) for p in poly])
        mn = poly.min(0)
        for which in (0, 1):
            k = 0 if which == 0 else K - 1
            Vc = np.array([P[k] + p[0] * lat[k] + p[1] * upv[k] for p in poly])
            nrm = -tan[k] if which == 0 else tan[k]
            Lc = np.array([(p[0] - mn[0], p[1] - mn[1]) for p in poly])
            tr = [tuple(t) for t in tris]
            gn = np.cross(Vc[tr[0][1]] - Vc[tr[0][0]], Vc[tr[0][2]] - Vc[tr[0][0]])
            if np.dot(gn, nrm) < 0:
                tr = [(a, c, b) for a, b, c in tr]
            charts.append(Chart(part, Vc, np.tile(nrm, (len(Vc), 1)), Lc, tr, mat, mult=mult * 0.4,
                                name=f"{name}.cap{which}", **(params or {})))
    return charts


def annulus_chart(part, name, hx, hy, r_in, mat, xf=None, n=48, down=False, mult=1.0, params=None):
    """Flat frame: rectangle +-hx, +-hy in the XY plane (z=0) with a circular opening of radius r_in."""
    V = []; L = []
    for i in range(n):
        th = 2 * math.pi * i / n
        c, s = math.cos(th), math.sin(th)
        V.append((r_in * c, r_in * s, 0.0))
    for i in range(n):
        th = 2 * math.pi * i / n
        c, s = math.cos(th), math.sin(th)
        k = min(hx / max(abs(c), 1e-9), hy / max(abs(s), 1e-9))
        V.append((k * c, k * s, 0.0))
    V = np.array(V)
    Tr = []
    for i in range(n):
        j = (i + 1) % n
        Tr += [(i, n + i, n + j), (i, n + j, j)]
    N = np.tile((0, 0, -1.0 if down else 1.0), (2 * n, 1))
    if down:
        Tr = [(a, c, b) for a, b, c in Tr]
    L = np.stack([V[:, 0] + hx, V[:, 1] + hy], 1)
    if down:
        L[:, 0] = 2 * hx - L[:, 0]
    ch = Chart(part, V, N, L, Tr, mat, mult=mult, name=name, **(params or {}))
    if xf is not None:
        ch.apply(xf)
    return ch


# ------------------------------------------------------------------ common profiles
def c_channel(h, flange, t, w_back=None):
    """Closed C (open to +a) thin-wall channel profile in (a, b): web at a=0, height h centred on b=0."""
    hh = h / 2
    return [(0, -hh), (flange, -hh), (flange, -hh + t), (t, -hh + t), (t, hh - t), (flange, hh - t), (flange, hh),
            (0, hh)]


def circle_path(cx, cy, cz, r, n=32, plane="xy"):
    return propgeo.arc_path((cx, cy, cz), r, 0, 360, n, plane=plane)[:-1]


# ------------------------------------------------------------------ painting helpers
def crack(P, x, y, R, seed=3, n=7, ink=None, tint=None):
    """Star crack in glass: radial lines + a couple of chords; drawn bright with a dark engraved edge."""
    rng = np.random.default_rng(seed)
    ink = ink or Ink((214, 222, 220), 0.1, 0.0, 0.30)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.random() * 0.5
        L = R * (0.5 + 0.5 * rng.random())
        pts = [(x, y)]
        for s in range(1, 5):
            aa = a + (rng.random() - 0.5) * 0.25
            pts.append((pts[-1][0] + L / 4 * math.cos(aa), pts[-1][1] + L / 4 * math.sin(aa)))
        P.line(pts, 0.0012, ink)
        if k % 2 == 0 and len(pts) > 3:
            b = a + 0.9
            P.line([pts[2], (pts[2][0] + R * 0.25 * math.cos(b), pts[2][1] + R * 0.25 * math.sin(b))], 0.0009, ink)
    for rr in (R * 0.18, R * 0.38):
        P.arc(x, y, rr, math.degrees(a) - 100, math.degrees(a) + 60, 0.0008, ink)


def hang_tag(kit, part, name, anchor, lines, w=0.07, h=0.11, tilt=-8, red_head=None, ink=None, rot=0.0):
    """Paper tag on a string.  anchor = (x, y, z) of the string tie; tag hangs below it facing -Y."""
    ink = ink or Ink((30, 30, 60), 0.7, 0.0, 0.46)

    def art(P):
        P.rect(0, 0, P.w, P.h, Ink((196, 188, 160), 0.85, 0.0, 0.52))
        top = P.h
        if red_head:
            P.rect(0, P.h * 0.72, P.w, P.h, Ink((168, 36, 28), 0.7, 0.0, 0.52))
            P.text(red_head, P.w / 2, P.h * 0.86, P.h * 0.13, Ink((236, 232, 220), 0.7, 0.0, 0.56), kind="sans")
            top = P.h * 0.72
        n = len(lines)
        for i, t in enumerate(lines):
            yy = top - (i + 1) * (top / (n + 1))
            P.text(t, P.w / 2, yy, top / (n + 1) * 0.62, ink, kind="cond")
        P.circle(P.w / 2, P.h * 0.05, 0.0035, Ink((20, 20, 20), 0.7, 0.0, 0.3))
    ax, ay, az = anchor
    fc = {"front": {"paint": [art], "mult": 3.6}, "back": {"mult": 0.4}}
    for f in ("left", "right", "top", "bottom"):
        fc[f] = {"mult": 0.1}
    kit.box(part, (-w / 2, -0.0012, -h), (w / 2, 0.0012, 0.0), "paper", xf=mul(T(ax, ay - 0.004, az - 0.012), Rz(rot), Ry(tilt)),
            name=name, faces=fc, wear=0.0, rust=0.0, dust=0.3, flood=None)
    kit.sweep(part, name + ".string", [(ax, ay, az), (ax, ay - 0.003, az - 0.008), (ax, ay - 0.004, az - 0.014)], 0.0012, 5,
              "paper", mult=0.2)
