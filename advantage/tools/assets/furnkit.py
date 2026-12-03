"""furnkit: shared helpers for the furniture / workshop prop batch, layered on propkit.

Nothing here modifies propkit/propgeo/proppaint.  It adds
  * wood, paper, vinyl and enamel materials (wood grain is painted by a post hook that runs before the
    standard weathering, so chips/edge wear/flood line still apply on top of it),
  * fbox/rbox/tube/pillow/chunk geometry helpers with automatic per-face texel budgets,
  * painting hooks: grain, stain, rub, label placement across several charts.
"""
import os
import sys
import math
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *            # noqa: F401,F403
from propkit import Kit, Chart, FACES, ear_clip, recalc_normals   # noqa
from proppaint import fbm, vnoise, smooth                         # noqa

ROOT_DEFAULT = "/tmp/hoplite/workspace/advantage/assets/props"
ID4 = np.eye(4)


def root_arg():
    return sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT


# ------------------------------------------------------------------ materials
def _wood(name, a, primer, r=0.55, **kw):
    kw.setdefault("wear", 0.5); kw.setdefault("dust", 0.5); kw.setdefault("grime", 0.5)
    m = Mat(name, a, r, 0.0, tex="paint", primer=primer, rustable=False, rust=0.0, bare_metal=False, **kw)
    MATS[name] = m
    return m


_wood("oak_varnish", (122, 82, 48), (150, 108, 68), 0.38, wear=0.4)
_wood("walnut_veneer", (96, 60, 38), (134, 94, 60), 0.34, wear=0.4)
_wood("pine_raw", (176, 138, 90), (200, 168, 120), 0.7, streak=0.7)
_wood("pine_grey", (146, 130, 106), (172, 150, 118), 0.8, streak=0.8, grime=0.7)
_wood("plywood", (170, 132, 86), (196, 160, 112), 0.62)
_wood("ash_bench", (160, 120, 76), (176, 138, 92), 0.5, wear=0.4)
# painted wood / steel with their own chip underlayers (variety in what shows through)
MATS["paint_green_wood"] = Mat("paint_green_wood", (86, 108, 88), 0.5, rustable=False, rust=0.0, bare_metal=False,
                               primer=(150, 120, 84), wear=0.9)
MATS["steel_cream"] = Mat("steel_cream", (196, 190, 160), 0.42, primer=(112, 60, 44), wear=0.6, rust=0.5)
MATS["steel_grey"] = Mat("steel_grey", (122, 128, 124), 0.5, primer=(104, 106, 100), wear=0.55, rust=0.45)
MATS["steel_olive"] = Mat("steel_olive", (88, 96, 66), 0.52, primer=(110, 54, 40), wear=0.6, rust=0.5)
MATS["steel_blue_grey"] = Mat("steel_blue_grey", (88, 104, 112), 0.5, primer=(96, 52, 40), wear=0.55, rust=0.5)
MATS["card"] = Mat("card", (150, 120, 82), 0.92, rustable=False, rust=0.0, bare_metal=False, primer=(182, 156, 118),
                   wear=0.5, dust=0.7, grime=0.6, streak=0.4)
MATS["sack"] = Mat("sack", (170, 158, 126), 0.95, rustable=False, rust=0.0, bare_metal=False, primer=(190, 180, 150),
                   wear=0.0, dust=0.9, grime=0.8, streak=0.6)
MATS["laminate"] = Mat("laminate", (150, 150, 138), 0.38, rustable=False, rust=0.0, bare_metal=False,
                       primer=(206, 196, 160), wear=0.7, dust=0.5)
MATS["rust_steel"] = Mat("rust_steel", (104, 64, 44), 0.88, 0.2, tex="cast", rustable=False, rust=0.0, wear=0.0,
                         bare_metal=False, dust=0.5)
MATS["vinyl_brown"] = Mat("vinyl_brown", (70, 40, 30), 0.4, rustable=False, rust=0.0, wear=0.0, dust=0.8, grime=0.8,
                          bare_metal=False)
MATS["vinyl_green"] = Mat("vinyl_green", (52, 72, 58), 0.42, rustable=False, rust=0.0, wear=0.0, dust=0.8, grime=0.8,
                          bare_metal=False)
MATS["foam"] = Mat("foam", (150, 124, 70), 0.95, rustable=False, rust=0.0, wear=0.0, dust=0.9, grime=0.9,
                   bare_metal=False)
MATS["straw"] = Mat("straw", (186, 156, 84), 0.9, rustable=False, rust=0.0, wear=0.0, dust=0.8, grime=0.6,
                    bare_metal=False)
MATS["cable_black"] = Mat("cable_black", (24, 24, 25), 0.55, rustable=False, rust=0.0, wear=0.0, dust=0.8, grime=0.6,
                          bare_metal=False)
MATS["enamel_white"] = Mat("enamel_white", (212, 210, 198), 0.22, rustable=False, rust=0.0, wear=0.5, dust=0.5,
                           primer=(150, 150, 144), bare_metal=False)


def grime_mat(name, base, **kw):
    """Quick painted-steel variant."""
    kw.setdefault("primer", (104, 56, 42))
    kw.setdefault("rust", 0.4)
    m = Mat(name, base, kw.pop("r", 0.5), kw.pop("m", 0.0), **kw)
    MATS[name] = m
    return m


# ------------------------------------------------------------------ paint hooks
def _XY(Pn):
    X = ((np.arange(Pn.W) + 0.5) / Pn.sx)[None, :] + np.zeros((Pn.H, 1))
    Y = (Pn.h - (np.arange(Pn.H) + 0.5) / Pn.sy)[:, None] + np.zeros((1, Pn.W))
    return X, Y


def _rng(Pn, salt):
    return np.random.default_rng((zlib.crc32(Pn.ch.name.encode()) * 31 + int(salt) * 7919) & 0xFFFFFFFF)


def grain(axis="u", light=(150, 104, 60), dark=(92, 58, 32), ring=0.011, salt=0, contrast=1.0, fibre=1.0,
          rough=None, tint=1.0, knots=0, plank=None):
    """Wood grain painted into albedo/roughness/height (runs before weathering).
    axis: 'u' grain runs along chart x, 'v' along chart y.  plank=(count): draw dark seams between that many
    equal planks across the perpendicular axis."""
    L = np.array(light, float) / 255.0; D = np.array(dark, float) / 255.0

    def paint(P):
        def post(Pn, arrs):
            alb, rgh, met, hgt = arrs
            rng = _rng(Pn, salt)
            X, Y = _XY(Pn)
            along, perp = (X, Y) if axis == "u" else (Y, X)
            an = (6.0, 1.0) if axis == "u" else (1.0, 6.0)
            warp = fbm(rng, Pn, 0.06, 3, aniso=an)
            coord = perp / ring + (warp - 0.5) * 7.0 * contrast
            pat = 0.5 + 0.5 * np.sin(2 * np.pi * coord)
            pat = pat ** 1.4
            fa = (8.0, 0.35) if axis == "u" else (0.35, 8.0)
            fib = fbm(rng, Pn, 0.006, 2, aniso=fa)
            pores = (fbm(rng, Pn, 0.004, 2, aniso=fa) > 0.66).astype(np.float32)
            t = np.clip(0.18 + 0.55 * pat * contrast + 0.35 * (fib - 0.5) * fibre + 0.25 * (warp - 0.5), 0, 1)
            col = D[None, None, :] * (1 - t[..., None]) + L[None, None, :] * t[..., None]
            for _ in range(int(knots)):
                kx = rng.random() * Pn.w; ky = rng.random() * Pn.h
                kr = 0.012 + rng.random() * 0.014
                d2 = ((X - kx) / (kr * (3.0 if axis == "u" else 1.0))) ** 2 + ((Y - ky) / (kr * (1.0 if axis == "u" else 3.0))) ** 2
                kn = np.exp(-d2)
                rg = 0.5 + 0.5 * np.sin(np.sqrt(d2) * 14.0)
                col = col * (1 - 0.7 * kn[..., None]) + D[None, None, :] * 0.7 * (0.6 + 0.4 * rg)[..., None] * kn[..., None]
            if plank:
                pw = (Pn.h if axis == "u" else Pn.w) / plank
                idx = np.floor(perp / pw)
                for k in range(int(plank)):
                    sel = (idx == k)
                    off = (np.random.default_rng(salt * 13 + k + 5).random() - 0.5) * 0.28
                    col = np.where(sel[..., None], col * (1.0 + off), col)
                seam = np.abs(((perp / pw) % 1.0) - 0.0)
                seam = np.minimum(seam, 1 - seam) * pw
                sm = np.exp(-(seam / 0.0016) ** 2) * (perp > 0.0005)
                col = col * (1 - 0.8 * sm[..., None])
                hgt -= sm * 0.25
            base = np.array(Pn.mat.a, float) / 255.0
            ratio = col / base[None, None, :]
            alb *= (1 - tint) + tint * ratio
            alb *= (1 - 0.35 * pores)[..., None]
            rgh += ((rough - Pn.mat.r) if rough is not None else 0.0) + (fib - 0.5) * 0.15 + 0.1 * pores
            hgt += (fib - 0.5) * 0.07 + pat * 0.015 - pores * 0.07
        P.post.append(post)
    return paint


def stain(u, v, rx, ry=None, color=(40, 30, 22), strength=0.7, salt=1, rough=None, height=-0.04, sharp=0.5):
    """Irregular stain blotch (oil, tea, water) centred at chart-local (u, v) metres."""
    ry = ry or rx

    def paint(P):
        def post(Pn, arrs):
            alb, rgh, met, hgt = arrs
            rng = _rng(Pn, salt)
            X, Y = _XY(Pn)
            n = fbm(rng, Pn, max(rx, ry) * 0.5, 3)
            d = np.sqrt(((X - u) / rx) ** 2 + ((Y - v) / ry) ** 2)
            f = np.clip(1.15 - d + (n - 0.5) * 1.2, 0, 1)
            m = smooth(f, 0.0, 0.25 + sharp * 0.3) * strength
            alb[...] = alb * (1 - m[..., None]) + (np.array(color) / 255.0)[None, None, :] * m[..., None]
            if rough is not None:
                rgh[...] = rgh * (1 - m) + rough * m
            hgt += m * height
        P.post.append(post)
    return paint


def rub(x0, y0, x1, y1, amount=0.5, salt=3, light=(190, 160, 120), soft=0.03):
    """Handling wear: soft-edged lighter patch (varnish rubbed off / paint polished) on a rectangle."""
    def paint(P):
        def post(Pn, arrs):
            alb, rgh, met, hgt = arrs
            rng = _rng(Pn, salt)
            X, Y = _XY(Pn)
            dx = np.maximum(np.maximum(x0 - X, X - x1), 0); dy = np.maximum(np.maximum(y0 - Y, Y - y1), 0)
            d = np.hypot(dx, dy)
            n = fbm(rng, Pn, 0.02, 3)
            m = np.clip(1 - d / soft, 0, 1) * (0.5 + n) * amount
            m = np.clip(m, 0, 0.9)
            alb[...] = alb * (1 - m[..., None]) + (np.array(light) / 255.0)[None, None, :] * m[..., None]
            rgh[...] = rgh * (1 - m * 0.6) + 0.5 * m * 0.6
        P.post.append(post)
    return paint


def dirt_floor(amount=0.5, height=0.12, color=(60, 52, 42), salt=9):
    """Darkening towards the floor contact line (uses world z of each texel)."""
    def paint(P):
        def post(Pn, arrs):
            alb, rgh, met, hgt = arrs
            rng = _rng(Pn, salt)
            wz, nz = Pn.attr
            n = fbm(rng, Pn, 0.03, 3)
            m = np.clip(1 - wz / (height * (0.6 + n)), 0, 1) * amount
            alb[...] = alb * (1 - m[..., None]) + (np.array(color) / 255.0)[None, None, :] * m[..., None]
        P.post.append(post)
    return paint


def speckle(color=(60, 60, 58), density=0.002, rmin=0.0008, rmax=0.002, salt=4, mask_h=None):
    def paint(P):
        def post(Pn, arrs):
            alb, rgh, met, hgt = arrs
            rng = np.random.default_rng(_rng(Pn, salt).integers(1 << 30))
            n = int(density * Pn.w * Pn.h * 1e6 / 100)
            im = Image.new("L", (Pn.W, Pn.H), 0); dr = ImageDraw.Draw(im)
            for _ in range(min(n, 4000)):
                x = rng.random() * Pn.W; y = rng.random() * Pn.H
                r = (rmin + rng.random() * (rmax - rmin)) * Pn.sx
                dr.ellipse([x - r, y - r, x + r, y + r], fill=int(120 + 135 * rng.random()))
            m = np.asarray(im, np.float32) / 255.0
            alb[...] = alb * (1 - 0.6 * m[..., None]) + (np.array(color) / 255.0)[None, None, :] * 0.6 * m[..., None]
            hgt -= m * 0.05
        P.post.append(post)
    return paint


def chain(*fns):
    def paint(P):
        for f in fns:
            f(P)
    return paint


# ------------------------------------------------------------------ geometry
def rot_to(d):
    d = norm(d)
    z = np.array([0, 0, 1.0])
    v = np.cross(z, d); c = float(np.dot(z, d))
    M = np.eye(4)
    if np.linalg.norm(v) < 1e-9:
        M[:3, :3] = np.eye(3) if c > 0 else np.diag([1, -1, -1.0])
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        M[:3, :3] = np.eye(3) + vx + vx @ vx * (1 / (1 + c))
    return M


def fbox(kit, part, lo, hi, mat, name=None, xf=None, base=1.0, paint=None, fm=None, skip=(), **params):
    """kit.box with automatic per-face texel multipliers (small faces get small charts)."""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    d = hi - lo
    faces = {}
    for f, (n, u, v) in FACES.items():
        if f in skip:
            continue
        w = float(np.dot(d, np.abs(u))); h = float(np.dot(d, np.abs(v)))
        m = base * float(np.clip(math.sqrt(max(w * h, 1e-9)) * 3.0, 0.10, 1.0))
        fd = {"mult": m}
        if paint and f in paint:
            fd["paint"] = paint[f]
        if fm and f in fm:
            fd.update(fm[f])
        faces[f] = fd
    return kit.box(part, tuple(lo), tuple(hi), mat, xf=xf, faces=faces, skip=skip, name=name or part, **params)


def rbox(kit, part, name, cx, cy, z0, w, d, h, r, mat, xf=None, mult=0.5, paint=None, n=3, **params):
    """Box with rounded vertical edges (prism of a rounded rectangle)."""
    return kit.prism(part, name, rrect_poly(w, d, r, n, 0, 0), h, mat, xf=mul(xf if xf is not None else ID4, T(cx, cy, z0)),
                     mult=mult, paint=paint, smooth=True, crease=50, **params)


def tube(kit, part, name, p0, p1, r, mat, segs=8, caps=(True, True), mult=0.4, **kw):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    return kit.cyl(part, name, r, 0.0, L, segs, mat, xf=mul(T(*p0), rot_to(p1 - p0)), mult=mult, caps=caps, **kw)


def bar(kit, part, name, p0, p1, w, h, mat, up=(0, 0, 1), mult=0.5, **kw):
    """Rectangular bar between p0 and p1 (cross-section w x h; h along `up`)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    x = norm(d)
    z = np.asarray(up, float); z = z - np.dot(z, x) * x; z = norm(z)
    y = np.cross(z, x)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = p0
    return fbox(kit, part, (0, -w / 2, -h / 2), (L, w / 2, h / 2), mat, name=name, xf=M, base=mult * 2, **kw)


def pillow_chart(part, name, w, d, h, mat, xf=None, nx=12, ny=8, p=2.6, q=0.55, mult=1.0, seed=1, lump=0.012,
                 paint=None, base_z=0.0, params=None):
    """Soft pillow (sack / cushion): top heightfield + flat base.  UV = top-down planar, upright when seen from above
    with -Y at the bottom.  Returns [top_chart, base_chart]."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(-w / 2, w / 2, nx + 1); ys = np.linspace(-d / 2, d / 2, ny + 1)
    g = vnoise(rng, ny + 1, nx + 1, 3, 4) - 0.5
    V = []; L = []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            fx = 1 - abs(x / (w / 2)) ** p; fy = 1 - abs(y / (d / 2)) ** p
            z = h * max(fx, 0) ** q * max(fy, 0) ** q + g[j, i] * lump * min(fx * fy * 4, 1)
            V.append((x, y, base_z + max(z, 0)))
            L.append((x - xs[0], y - ys[0]))
    Tr = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; b = a + 1; c = a + nx + 2; e = a + nx + 1
            Tr += [(a, b, c), (a, c, e)]
    top = Chart(part, V, np.zeros((len(V), 3)), L, Tr, mat, mult=mult, paint=paint, name=name + ".top",
                **(params or {}))
    recalc_normals(top)
    # rim vertices need outward-leaning normals so the sides read as rounded
    # (heightfield z -> 0 at the rim keeps the silhouette closed)
    out = [top]
    if xf is not None:
        for c in out:
            c.apply(xf)
    return out


def chunk_charts(part, name, pts, mat, xf=None, mult=1.0, paint=None, params=None, planar_n=True):
    """Convex chunk from a point cloud: faceted hull, charts split by dominant axis + sign (no UV overlap)."""
    from scipy.spatial import ConvexHull
    pts = np.asarray(pts, float)
    hull = ConvexHull(pts)
    c0 = pts.mean(0)
    groups = {}
    for s in hull.simplices:
        a, b, c = pts[s]
        n = np.cross(b - a, c - a)
        if np.dot(n, (a + b + c) / 3 - c0) < 0:
            s = s[[0, 2, 1]]; a, b, c = pts[s]; n = -n
        nn = norm(n)
        ax = int(np.argmax(np.abs(nn)))
        key = (ax, 1 if nn[ax] > 0 else -1)
        groups.setdefault(key, []).append((s, nn))
    charts = []
    for (ax, sg), items in sorted(groups.items()):
        V = []; N = []; L = []; Tr = []
        u_ax, v_ax = [(1, 2), (0, 2), (0, 1)][ax]
        for s, nn in items:
            b = len(V)
            for k in s:
                V.append(tuple(pts[k])); N.append(tuple(nn))
                uu = pts[k][u_ax] * (1 if sg > 0 else -1) * (1 if ax != 1 else -1)
                L.append((uu, pts[k][v_ax]))
            Tr.append((b, b + 1, b + 2))
        prm = dict(params or {}); prm.setdefault("edges", (False, False, False, False))
        ch = Chart(part, V, N, L, Tr, mat, mult=mult, paint=paint, name=f"{name}.{ax}{'p' if sg > 0 else 'n'}", **prm)
        charts.append(ch)
    if xf is not None:
        for c in charts:
            c.apply(xf)
    return charts


def add(kit, charts):
    return kit._add(charts)


# ------------------------------------------------------------------ misc paint helpers
def paper_art(lines=8, margin=0.012, salt=1, title=None, ink=(40, 44, 80), grid=False):
    """Greeked document: ruled lines, scribble, optional title (readable big text only)."""
    def art(P):
        rng = np.random.default_rng(salt * 977 + 13)
        w, h = P.w, P.h
        P.rect(0, 0, w, h, Ink((204, 198, 172), 0.9, 0.0, 0.5))
        y = h - margin * 1.6
        if title:
            P.text(title, w / 2, y, min(0.012, h * 0.06), Ink((50, 50, 52), 0.8, 0.0, 0.52), kind="cond")
            y -= margin * 1.5
        step = (y - margin) / max(lines, 1)
        for k in range(lines):
            yy = y - k * step
            x1 = w - margin - rng.random() * w * 0.35
            if grid:
                P.line([(margin, yy), (w - margin, yy)], 0.0006, Ink((150, 160, 170), 0.9, 0.0, 0.5))
            xs = np.arange(margin, x1, 0.006)
            pts = [(x, yy + (rng.random() - 0.5) * 0.002) for x in xs]
            if len(pts) > 2:
                P.line(pts, 0.0007, Ink(ink, 0.8, 0.0, 0.5))
    return art


def tide_note(P):
    pass
