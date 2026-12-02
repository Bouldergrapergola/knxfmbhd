"""Texture painting in UV space: materials, per-chart Panel canvas, weathering.

A Panel is the pixel canvas of exactly one UV chart.  All drawing coordinates
are chart-local metres with the origin at the bottom-left of the chart, so
graphics are drawn exactly once, upright, with a known physical size.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HR = 0.02  # height range in metres represented by height 0..1 (0.5 = neutral)
FONTS = {
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "cond": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "light": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
}
_font_cache = {}


def get_font(kind, px):
    k = (kind, px)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(FONTS[kind], px)
    return _font_cache[k]


class Ink:
    """A paint colour that writes albedo + roughness + metal + height."""
    def __init__(self, a, r=0.5, m=0.0, h=None):
        self.a = None if a is None else tuple(int(x) for x in a)
        self.r = r; self.m = m; self.h = h

    def with_h(self, h):
        return Ink(self.a, self.r, self.m, h)


class Mat:
    def __init__(self, name, a, r=0.5, m=0.0, tex="paint", primer=(98, 54, 42), rustable=True,
                 wear=0.5, rust=0.4, dust=0.5, streak=0.5, grime=0.5, bare_metal=True):
        self.name = name; self.a = a; self.r = r; self.m = m; self.tex = tex
        self.primer = primer; self.rustable = rustable; self.bare_metal = bare_metal
        self.defaults = dict(wear=wear, rust=rust, dust=dust, streak=streak, grime=grime)

    def ink(self, h=0.5):
        return Ink(self.a, self.r, self.m, h)


MATS = {m.name: m for m in [
    Mat("reseda", (82, 97, 78), 0.52),
    Mat("reseda_dark", (62, 76, 64), 0.5),
    Mat("grey_enamel", (112, 118, 118), 0.5),
    Mat("locker_green", (74, 92, 82), 0.5),
    Mat("ivory", (208, 200, 172), 0.45, rustable=False, wear=0.25, rust=0.0),
    Mat("primer_red", (120, 58, 42), 0.85, primer=(96, 44, 32), wear=0.7, rust=0.7),
    Mat("safety_yellow", (214, 170, 34), 0.5, wear=0.4, rust=0.2),
    Mat("bakelite", (26, 24, 23), 0.34, rustable=False, wear=0.15, rust=0.0, dust=0.6),
    Mat("brass", (172, 132, 64), 0.36, 1.0, tex="metal", rustable=False, wear=0.0, rust=0.0, bare_metal=False),
    Mat("copper", (148, 92, 58), 0.4, 1.0, tex="metal", rustable=False, wear=0.0, rust=0.0, bare_metal=False),
    Mat("galv", (148, 154, 156), 0.46, 1.0, tex="galv", rustable=True, wear=0.0, rust=0.25, bare_metal=False),
    Mat("concrete", (118, 116, 110), 0.95, 0.0, tex="concrete", rustable=False, wear=0.0, rust=0.0),
    Mat("black_steel", (44, 46, 46), 0.55, 0.55, tex="cast", wear=0.3, rust=0.3, primer=(70, 52, 44)),
    Mat("cast_iron", (62, 64, 62), 0.7, 0.8, tex="cast", wear=0.0, rust=0.5, bare_metal=False),
    Mat("porcelain", (92, 56, 38), 0.1, 0.0, tex="glaze", rustable=False, wear=0.0, rust=0.0, dust=0.5),
    Mat("rubber", (28, 28, 29), 0.85, 0.0, tex="paint", rustable=False, wear=0.0, rust=0.0),
    Mat("steel_bright", (176, 178, 178), 0.28, 1.0, tex="metal", rustable=True, wear=0.0, rust=0.15, bare_metal=False),
    Mat("zinc", (160, 164, 166), 0.5, 0.9, tex="galv", rustable=True, wear=0.0, rust=0.35, bare_metal=False),
    Mat("lamp_red", (170, 30, 24), 0.15, rustable=False, wear=0.0, rust=0, dust=0.4),
    Mat("lamp_amber", (214, 140, 24), 0.15, rustable=False, wear=0.0, rust=0, dust=0.4),
    Mat("lamp_green", (40, 130, 56), 0.15, rustable=False, wear=0.0, rust=0, dust=0.4),
    Mat("lamp_white", (214, 210, 190), 0.15, rustable=False, wear=0.0, rust=0, dust=0.4),
    Mat("paper", (198, 190, 156), 0.9, rustable=False, wear=0.0, rust=0.0, streak=0.3),
    Mat("vinyl", (30, 34, 32), 0.45, rustable=False, wear=0.1, rust=0.0, dust=0.8),
    Mat("enamel_cream", (214, 206, 180), 0.35, rustable=False, wear=0.3, rust=0.0),
    Mat("silica_orange", (214, 118, 30), 0.25, rustable=False, wear=0.0, rust=0.0, dust=0.3),
]}


def M(name):
    return MATS[name] if isinstance(name, str) else name


# ------------------------------------------------------------------- inks
INK = {
    "white": Ink((226, 222, 206), 0.55),
    "ivory": Ink((208, 200, 172), 0.5),
    "black": Ink((22, 21, 20), 0.5),
    "yellow": Ink((218, 174, 36), 0.5),
    "red": Ink((160, 34, 26), 0.5),
    "orange": Ink((190, 90, 30), 0.5),
    "green": Ink((54, 110, 70), 0.5),
    "darkgreen": Ink((38, 60, 48), 0.55),
    "grey": Ink((120, 124, 124), 0.55),
    "dgrey": Ink((52, 54, 54), 0.6),
    "recess": Ink((14, 14, 14), 0.9, 0.0, 0.18),
    "steel": Ink((150, 152, 152), 0.35, 1.0),
    "brass": Ink((172, 132, 64), 0.38, 1.0),
    "stencil": Ink((220, 216, 200), 0.7, 0.0, 0.52),
}


# ------------------------------------------------------------------- noise
def vnoise(rng, H, W, gh, gw, wrapx=False, wrapy=False):
    gh = max(1, int(gh)); gw = max(1, int(gw))
    g = rng.random((gh + (0 if wrapy else 1), gw + (0 if wrapx else 1)))
    ys = np.linspace(0, gh, H, endpoint=False); xs = np.linspace(0, gw, W, endpoint=False)
    y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
    fy = ys - y0; fx = xs - x0
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    y1 = y0 + 1; x1 = x0 + 1
    if wrapy: y1 %= gh; y0 %= gh
    if wrapx: x1 %= gw; x0 %= gw
    a = g[y0][:, x0]; b = g[y0][:, x1]; c = g[y1][:, x0]; d = g[y1][:, x1]
    fxr = fx[None, :]; fyc = fy[:, None]
    return (a * (1 - fxr) + b * fxr) * (1 - fyc) + (c * (1 - fxr) + d * fxr) * fyc


def fbm(rng, P, cell, octaves=4, pers=0.5, aniso=(1.0, 1.0), wrap=None):
    """Value-noise fractal in [0,1] with cell size in metres (cell[x], cell[y] via aniso)."""
    H, W = P.H, P.W
    wx, wy = (wrap if wrap is not None else P.ch.wrap)
    tot = np.zeros((H, W)); amp = 1.0; s = 0.0
    for o in range(octaves):
        cx = cell * aniso[0] / (2 ** o); cy = cell * aniso[1] / (2 ** o)
        gw = max(1, round(P.w / cx)); gh = max(1, round(P.h / cy))
        if gw > W or gh > H:
            break
        tot += amp * vnoise(rng, H, W, gh, gw, wrapx=wx, wrapy=wy)
        s += amp; amp *= pers
    if s == 0:
        return np.full((H, W), 0.5)
    n = tot / s
    sd = n.std()
    if sd < 1e-6:
        return np.full((H, W), 0.5)
    return np.clip(0.5 + 0.2 * (n - n.mean()) / sd, 0, 1)


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- panel
class Panel:
    def __init__(self, ch, Wp, Hp):
        self.ch = ch; self.w = ch.w; self.h = ch.h; self.W = Wp; self.H = Hp
        self.sx = Wp / ch.w; self.sy = Hp / ch.h
        m = M(ch.mat)
        self.mat = m
        self.im = {
            "a": Image.new("RGB", (Wp, Hp), m.a),
            "r": Image.new("L", (Wp, Hp), int(m.r * 255)),
            "m": Image.new("L", (Wp, Hp), int(m.m * 255)),
            "h": Image.new("L", (Wp, Hp), 128),
        }
        self.dr = {k: ImageDraw.Draw(v) for k, v in self.im.items()}
        self.post = []
        self.attr = None

    # --- coordinate helpers
    def pt(self, x, y):
        return (x * self.sx, self.H - y * self.sy)

    def px(self, m):
        return m * (self.sx + self.sy) / 2

    def _vals(self, ink):
        v = {}
        if ink.a is not None: v["a"] = ink.a
        if ink.r is not None: v["r"] = int(round(ink.r * 255))
        if ink.m is not None: v["m"] = int(round(ink.m * 255))
        if ink.h is not None: v["h"] = int(round(ink.h * 255))
        return v

    def _each(self, ink, fn):
        v = self._vals(ink)
        for k, col in v.items():
            fn(self.dr[k], col)

    # --- shapes
    def fill(self, ink):
        self.rect(0, 0, self.w, self.h, ink)

    def rect(self, x0, y0, x1, y1, ink, r=0.0):
        a = self.pt(x0, y1); b = self.pt(x1, y0)
        if r > 0:
            self._each(ink, lambda d, c: d.rounded_rectangle([a, b], radius=self.px(r), fill=c))
        else:
            self._each(ink, lambda d, c: d.rectangle([a, b], fill=c))

    def frame(self, x0, y0, x1, y1, t, ink):
        self.rect(x0, y0, x1, y0 + t, ink); self.rect(x0, y1 - t, x1, y1, ink)
        self.rect(x0, y0, x0 + t, y1, ink); self.rect(x1 - t, y0, x1, y1, ink)

    def circle(self, cx, cy, r, ink):
        a = self.pt(cx - r, cy + r); b = self.pt(cx + r, cy - r)
        self._each(ink, lambda d, c: d.ellipse([a, b], fill=c))

    def ring(self, cx, cy, r, t, ink):
        a = self.pt(cx - r, cy + r); b = self.pt(cx + r, cy - r)
        w = max(1, int(round(self.px(t))))
        self._each(ink, lambda d, c: d.ellipse([a, b], outline=c, width=w))

    def line(self, pts, t, ink):
        pp = [self.pt(*p) for p in pts]
        w = max(1, int(round(self.px(t))))
        self._each(ink, lambda d, c: d.line(pp, fill=c, width=w, joint="curve"))

    def poly(self, pts, ink):
        pp = [self.pt(*p) for p in pts]
        self._each(ink, lambda d, c: d.polygon(pp, fill=c))

    def arc(self, cx, cy, r, a0, a1, t, ink):
        """Arc in degrees, CCW from +x (maths convention)."""
        a = self.pt(cx - r, cy + r); b = self.pt(cx + r, cy - r)
        w = max(1, int(round(self.px(t))))
        # PIL measures clockwise from +x in image space; flip sign.
        self._each(ink, lambda d, c: d.arc([a, b], -a1, -a0, fill=c, width=w))

    def _comp(self, mask, ox, oy, ink):
        v = self._vals(ink)
        for k, col in v.items():
            self.im[k].paste(col, (int(ox), int(oy)), mask)

    def text(self, s, x, y, h, ink, anchor="mm", rot=0, kind="sans", track=0.0):
        size = max(5, int(round(self.px(h) / 0.73)))
        f = get_font(kind, size)
        pad = 4
        if track:
            widths = [f.getlength(c) + track * size for c in s]
            tw = int(sum(widths)) + 2 * pad; th = int(size * 1.4) + 2 * pad
            mask = Image.new("L", (tw, th), 0); d = ImageDraw.Draw(mask)
            cx = pad
            for c, wv in zip(s, widths):
                d.text((cx, pad), c, font=f, fill=255, anchor="la"); cx += wv
        else:
            tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
            bb = tmp.textbbox((0, 0), s, font=f, anchor="la")
            tw = bb[2] + 2 * pad; th = bb[3] + 2 * pad
            mask = Image.new("L", (tw, th), 0)
            ImageDraw.Draw(mask).text((pad, pad), s, font=f, fill=255, anchor="la")
        bb = mask.getbbox()
        if bb is None:
            return
        mask = mask.crop(bb)
        if rot:
            mask = mask.rotate(rot, expand=True, resample=Image.BICUBIC)
        mw, mh = mask.size
        cx, cy = self.pt(x, y)
        ax = {"l": 0.0, "m": 0.5, "r": 1.0}[anchor[0]]
        ay = {"t": 0.0, "m": 0.5, "b": 1.0}[anchor[1]]
        self._comp(mask, cx - ax * mw, cy - ay * mh, ink)

    def hazard(self, x0, y0, x1, y1, period, yellow=None, black=None, flip=False):
        yellow = yellow or INK["yellow"]; black = black or INK["black"]
        self.rect(x0, y0, x1, y1, yellow)
        w = x1 - x0; h = y1 - y0
        Wp = max(2, int(round(w * self.sx))); Hp = max(2, int(round(h * self.sy)))
        mask = Image.new("L", (Wp, Hp), 0); d = ImageDraw.Draw(mask)
        sx = Wp / w; sy = Hp / h
        x = -h
        while x < w + h:
            pts = [(x, 0), (x + period / 2, 0), (x + period / 2 + h, h), (x + h, h)]
            if flip:
                pts = [(w - px_, py_) for px_, py_ in pts]
            d.polygon([(px_ * sx, Hp - py_ * sy) for px_, py_ in pts], fill=255)
            x += period
        ox, oy = self.pt(x0, y1)
        self._comp(mask, ox, oy, black)

    def warning_triangle(self, cx, cy, size, bolt=True):
        """Yellow warning triangle with black border and lightning bolt."""
        hgt = size * 0.866
        p = [(cx - size / 2, cy - hgt / 3), (cx + size / 2, cy - hgt / 3), (cx, cy + 2 * hgt / 3)]
        self.poly(p, INK["black"])
        k = 0.8
        c = (cx, cy)
        p2 = [(c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k - size * 0.02) for a, b in p]
        self.poly(p2, INK["yellow"])
        s = size
        bolt_pts = [(0.10, 0.30), (-0.13, -0.04), (-0.01, -0.04), (-0.09, -0.30), (0.14, 0.05), (0.02, 0.05)]
        self.poly([(cx + a * s * 0.62, cy + b * s * 0.55 - s * 0.08) for a, b in bolt_pts], INK["black"])

    def rivet(self, x, y, r, base_ink=None):
        self.circle(x, y, r, Ink((0, 0, 0), None, None, 0.62))
        self.circle(x, y, r * 0.55, Ink((150, 150, 150), None, None, 0.68) if base_ink is None else base_ink)

    def screw(self, x, y, r, ink=None, ang=30):
        ink = ink or Ink((70, 72, 72), 0.4, 1.0, 0.6)
        self.circle(x, y, r, ink)
        a = math.radians(ang)
        dx, dy = math.cos(a) * r * 0.8, math.sin(a) * r * 0.8
        self.line([(x - dx, y - dy), (x + dx, y + dy)], r * 0.3, Ink((20, 20, 20), None, None, 0.35))

    def seam(self, x0, y0, x1, y1, w=0.0012):
        """Panel gap line."""
        self.line([(x0, y0), (x1, y1)], w, Ink((18, 18, 18), 0.9, 0.0, 0.15))

    def stencil(self, s, x, y, h, ink=None, **kw):
        self.text(s, x, y, h, ink or INK["stencil"], **kw)

    # --- dial
    def dial(self, lo, hi, major, minor_per, unit, red_from=None, red_to=None, needle=0.5,
             numbers=True, label=None, fmt="{:g}"):
        R = self.w / 2
        cx = cy = R
        self.circle(cx, cy, R, INK["black"])
        self.circle(cx, cy, R * 0.94, Ink((214, 208, 182), 0.5, 0.0, 0.5))
        a0, a1 = 225.0, -45.0
        def ang(f): return math.radians(a0 + (a1 - a0) * f)
        if red_from is not None:
            for k in range(41):
                f0 = red_from + (red_to - red_from) * k / 40
                f1 = red_from + (red_to - red_from) * (k + 1) / 40
                x0_, y0_ = cx + 0.88 * R * math.cos(ang(f0)), cy + 0.88 * R * math.sin(ang(f0))
                x1_, y1_ = cx + 0.88 * R * math.cos(ang(f1)), cy + 0.88 * R * math.sin(ang(f1))
                self.line([(x0_, y0_), (x1_, y1_)], R * 0.07, INK["red"])
        nmaj = int(round((hi - lo) / major))
        for i in range(nmaj + 1):
            f = i / nmaj
            c, s = math.cos(ang(f)), math.sin(ang(f))
            self.line([(cx + 0.74 * R * c, cy + 0.74 * R * s), (cx + 0.92 * R * c, cy + 0.92 * R * s)],
                      R * 0.028, INK["black"])
            if numbers:
                self.text(fmt.format(lo + i * major), cx + 0.58 * R * c, cy + 0.58 * R * s, R * 0.145,
                          INK["black"], kind="cond")
            if i < nmaj:
                for j in range(1, minor_per):
                    f2 = (i + j / minor_per) / nmaj
                    c2, s2 = math.cos(ang(f2)), math.sin(ang(f2))
                    self.line([(cx + 0.83 * R * c2, cy + 0.83 * R * s2), (cx + 0.92 * R * c2, cy + 0.92 * R * s2)],
                              R * 0.014, INK["black"])
        self.text(unit, cx, cy - 0.30 * R, R * 0.17, INK["black"], kind="sans")
        if label:
            self.text(label, cx, cy + 0.2 * R, R * 0.10, INK["black"], kind="cond")
        # pointer
        a = ang(needle)
        tip = (cx + 0.86 * R * math.cos(a), cy + 0.86 * R * math.sin(a))
        tail = (cx - 0.16 * R * math.cos(a), cy - 0.16 * R * math.sin(a))
        nx, ny = -math.sin(a), math.cos(a)
        wd = R * 0.03
        self.poly([(tail[0] + nx * wd, tail[1] + ny * wd), (tip[0], tip[1]), (tail[0] - nx * wd, tail[1] - ny * wd)],
                  Ink((18, 18, 18), 0.4, 0.0, 0.56))
        self.circle(cx, cy, R * 0.07, Ink((26, 26, 26), 0.4, 0.0, 0.6))
        # glass glare + slight dirt, applied in numpy stage
        def glare(Pn, arrs):
            alb, rgh, met, hgt = arrs
            Y, X = np.mgrid[0:Pn.H, 0:Pn.W]
            u = (X + 0.5) / Pn.W; v = 1 - (Y + 0.5) / Pn.H
            band = smooth(1 - np.abs((u - v) * 1.4 - 0.15) , 0.6, 1.0) * (v > 0.45)
            inside = ((u - .5) ** 2 + (v - .5) ** 2) < 0.22 ** 2
            g = band * inside * 0.10
            alb += g[..., None]
            rgh *= (1 - 0.5 * inside)
        self.post.append(glare)

    def scrape(self, u, v, rad, seed=1):
        """Noisy abrasion patch (bare metal core, rust halo) centred at chart-local (u, v) metres."""
        def post(Pn, arrs):
            alb, rgh, met, hgt = arrs
            rng = np.random.default_rng(seed)
            X = ((np.arange(Pn.W) + 0.5) / Pn.sx)[None, :]
            Y = (Pn.h - (np.arange(Pn.H) + 0.5) / Pn.sy)[:, None]
            mask = np.exp(-(((X - u) ** 2 + (Y - v) ** 2) / (rad * rad)))
            n = fbm(rng, Pn, 0.012, 3)
            f = mask * (0.35 + 1.3 * n)
            bare = smooth(f, 0.55, 0.8)
            rust = smooth(f, 0.22, 0.5) * (1 - bare)
            alb[...] = alb * (1 - rust[..., None]) + np.array([0.30, 0.19, 0.12]) * rust[..., None]
            alb[...] = alb * (1 - bare[..., None]) + np.array([0.46, 0.46, 0.44]) * bare[..., None]
            met[...] = np.maximum(met, bare)
            rgh[...] = rgh * (1 - bare) + 0.42 * bare
            hgt[...] = hgt - 0.05 * (bare + rust)
        self.post.append(post)

    # --- finalise to arrays
    def arrays(self):
        a = np.asarray(self.im["a"], np.float32) / 255.0
        r = np.asarray(self.im["r"], np.float32) / 255.0
        m = np.asarray(self.im["m"], np.float32) / 255.0
        h = np.asarray(self.im["h"], np.float32) / 255.0
        return [a.copy(), r.copy(), m.copy(), h.copy()]


# ------------------------------------------------------------------ raster attrs
def raster_attrs(ch, Wp, Hp):
    """Per-texel world height (z) and surface-normal z, by barycentric rasterisation."""
    sx = Wp / ch.w; sy = Hp / ch.h
    wz = np.zeros((Hp, Wp), np.float32); nz = np.zeros((Hp, Wp), np.float32)
    cov = np.zeros((Hp, Wp), bool)
    px = ch.L[:, 0] * sx; py = Hp - ch.L[:, 1] * sy
    zs = ch.V[:, 2]; nzs = ch.N[:, 2]
    for tri in ch.Tr:
        i0, i1, i2 = tri
        xs = px[tri]; ys = py[tri]
        xa, xb = int(max(0, math.floor(xs.min()))), int(min(Wp, math.ceil(xs.max()) + 1))
        ya, yb = int(max(0, math.floor(ys.min()))), int(min(Hp, math.ceil(ys.max()) + 1))
        if xb <= xa or yb <= ya:
            continue
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
        a = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        b = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        c = 1 - a - b
        ins = (a >= -0.02) & (b >= -0.02) & (c >= -0.02)
        zz = a * zs[i0] + b * zs[i1] + c * zs[i2]
        nn = a * nzs[i0] + b * nzs[i1] + c * nzs[i2]
        sub = (slice(ya, yb), slice(xa, xb))
        wz[sub] = np.where(ins, zz, wz[sub]); nz[sub] = np.where(ins, nn, nz[sub])
        cov[sub] |= ins
    if not cov.all():
        if cov.any():
            idx = ndi.distance_transform_edt(~cov, return_distances=False, return_indices=True)
            wz = wz[idx[0], idx[1]]; nz = nz[idx[0], idx[1]]
        else:
            wz[:] = ch.V[:, 2].mean(); nz[:] = ch.N[:, 2].mean()
    return wz, nz


# ------------------------------------------------------------------ weathering
RUST = [np.array(c) / 255.0 for c in ((96, 58, 40), (72, 46, 34), (118, 76, 48))]
DUST = np.array((158, 150, 134)) / 255.0
SILT = np.array((110, 96, 76)) / 255.0


def weather(P, ch, rng, flood_h=None, drawn=None):
    alb, rgh, met, hgt = drawn if drawn is not None else P.arrays()
    for fn in P.post:
        fn(P, (alb, rgh, met, hgt))
    H, W = P.H, P.W
    m = P.mat
    prm = dict(m.defaults); prm.update({k: v for k, v in ch.params.items() if k in m.defaults})
    wz, nz = P.attr
    tiny = H * W < 900
    X = ((np.arange(W) + 0.5) / P.sx)[None, :]
    Y = (P.h - (np.arange(H) + 0.5) / P.sy)[:, None]
    big = 1e3
    ed = np.full((H, W), big)
    disc = ch.params.get("disc")
    if disc:
        cx, cy, Ro, Ri = disc
        d = np.hypot(X - cx, Y - cy)
        ed = np.minimum(Ro - d, np.where(Ri > 1e-5, d - Ri, big))
        ed = np.maximum(ed, 0)
    else:
        e = ch.edges
        if e[0]: ed = np.minimum(ed, X + 0 * Y)
        if e[1]: ed = np.minimum(ed, P.w - X + 0 * Y)
        if e[2]: ed = np.minimum(ed, Y + 0 * X)
        if e[3]: ed = np.minimum(ed, P.h - Y + 0 * X)
    # procedural base texture variation
    n_lo = fbm(rng, P, 0.35, 3); 
    tex = m.tex
    if not tiny:
        if tex == "galv":
            sp = vnoise(rng, H, W, max(1, int(P.h / 0.012)), max(1, int(P.w / 0.012)))
            alb *= (0.9 + 0.2 * sp)[..., None]; rgh += (sp - 0.5) * 0.12
        elif tex == "concrete":
            n1 = fbm(rng, P, 0.08, 5); n2 = fbm(rng, P, 0.015, 3)
            alb *= (0.8 + 0.4 * n1 + 0.12 * (n2 - 0.5))[..., None]
            pits = (fbm(rng, P, 0.012, 2) > 0.74).astype(np.float32)
            alb *= (1 - 0.35 * pits)[..., None]; hgt -= 0.06 * pits; hgt += (n2 - 0.5) * 0.08
        elif tex == "cast":
            n2 = fbm(rng, P, 0.006, 2)
            alb *= (0.85 + 0.3 * n2)[..., None]; hgt += (n2 - 0.5) * 0.08
        elif tex == "metal":
            lines = fbm(rng, P, 0.05, 2, aniso=(6.0, 0.15))
            alb *= (0.9 + 0.2 * lines)[..., None]; rgh += (lines - 0.5) * 0.15
        elif tex == "glaze":
            alb *= (0.85 + 0.3 * n_lo)[..., None]
        else:
            peel = fbm(rng, P, 0.004, 2)
            hgt += (peel - 0.5) * 0.03; rgh += (peel - 0.5) * 0.08
    alb *= (0.92 + 0.16 * n_lo)[..., None]
    # ---- grime
    gr = prm["grime"]
    if not tiny:
        g2 = fbm(rng, P, 0.12, 4)
        alb *= (1 - gr * 0.25 * smooth(g2, 0.35, 0.8))[..., None]
        rgh += gr * 0.12 * (g2 - 0.5)
    # ---- flood silt + tide line
    fh = ch.params.get("flood", flood_h) if "flood" in ch.params else flood_h
    if fh is not None and not tiny:
        jag = fbm(rng, P, 0.15, 3)
        lim = fh * (1 + 0.25 * (jag - 0.5))
        fl = 1 / (1 + np.exp((wz - lim) / 0.012))
        mud = fbm(rng, P, 0.03, 3)
        s = (fl * (0.55 + 0.35 * mud))[..., None]
        alb = alb * (1 - s) + SILT * s * (0.85 + 0.3 * mud[..., None])
        rgh = rgh * (1 - fl * 0.8) + 0.92 * fl * 0.8
        met *= (1 - fl * 0.7)
        band = np.exp(-(((wz - lim) / 0.010) ** 2)) * 0.4
        alb *= (1 - band)[..., None] * 0.8 + 0.2
        hgt += fl * (mud - 0.5) * 0.06
    # ---- vertical rain/water streaks
    vertical_chart = ch.params.get("vertical", None)
    if vertical_chart is None:
        dz = wz[0, :].mean() - wz[-1, :].mean()
        vertical_chart = dz > 0.6 * P.h and abs(nz).mean() < 0.6
    if vertical_chart and prm["streak"] > 0 and not tiny:
        st = fbm(rng, P, 0.05, 3, aniso=(0.45, 7.0))
        st = smooth(st, 0.52, 0.72) * (0.35 + 0.65 * (1 - Y / P.h))
        alb *= (1 - 0.22 * prm["streak"] * st)[..., None]
        rgh = rgh * (1 - 0.35 * prm["streak"] * st)
        # pale mineral trails under seams (lighter small fraction)
        st2 = smooth(fbm(rng, P, 0.03, 2, aniso=(0.15, 9.0)), 0.66, 0.78)
        alb += (0.05 * prm["streak"] * st2)[..., None]
    # ---- paint chips at edges + scratches
    wear = prm["wear"]
    if wear > 0 and not tiny:
        wid = 0.012 * (0.6 + wear)
        nh = fbm(rng, P, 0.012, 4)
        nm = fbm(rng, P, 0.05, 3)
        chip = ((ed < wid * (0.15 + 1.6 * nm)) & (nh > 0.60 - 0.12 * wear)).astype(np.float32)
        chip = ndi.gaussian_filter(chip, 0.7)
        # interior random chip scatter (bumps, impacts)
        scat = (fbm(rng, P, 0.012, 2) > 0.92 + 0.03 * (1 - wear)) & (fbm(rng, P, 0.25, 2) > 0.55)
        chip = np.maximum(chip, ndi.gaussian_filter(scat.astype(np.float32), 0.7) * 0.9)
        prim = np.array(m.primer) / 255.0
        bare = (nh > 0.70) & (chip > 0.2) if m.bare_metal else np.zeros_like(chip, bool)
        bare = ndi.gaussian_filter(bare.astype(np.float32), 0.6) * chip
        c1 = (chip * (1 - bare))[..., None]
        alb = alb * (1 - c1) + prim * c1
        rgh = rgh * (1 - c1[..., 0]) + 0.82 * c1[..., 0]
        met *= (1 - c1[..., 0])
        alb = alb * (1 - bare[..., None]) + np.array((0.52, 0.52, 0.50)) * bare[..., None]
        met = np.maximum(met, bare); rgh = rgh * (1 - bare) + 0.42 * bare
        hgt -= chip * 0.045
        # rust blooming from chips
        if m.rustable:
            halo = ndi.gaussian_filter(chip, 3.0) * fbm(rng, P, 0.02, 3)
            hal = smooth(halo, 0.18, 0.4) * 0.7 * prm["rust"]
            rcol = RUST[0] * 0.7 + RUST[1] * 0.3
            alb = alb * (1 - hal[..., None]) + rcol * hal[..., None]
            rgh = rgh * (1 - hal) + 0.85 * hal; met *= (1 - hal)
        # polished edge highlights
        pol = smooth(0.0025 - ed, 0, 0.0025) if True else 0
        alb += (0.05 * pol)[..., None]
        # scratches
        area = P.w * P.h
        nsc = int(min(260, area * 45 * wear))
        if nsc > 0:
            sm = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sm)
            for _ in range(nsc):
                x0 = rng.random() * W; y0 = rng.random() * H
                L_ = (0.02 + rng.random() * 0.12) * P.sx
                a_ = (rng.choice([0, math.pi / 2]) + (rng.random() - 0.5) * 0.5) if rng.random() < 0.6 else rng.random() * math.pi
                sd.line([(x0, y0), (x0 + L_ * math.cos(a_), y0 + L_ * math.sin(a_))], fill=int(120 + rng.random() * 120), width=1)
            sc = np.asarray(sm, np.float32) / 255.0
            sc = ndi.gaussian_filter(sc, 0.5)
            alb = alb * (1 - 0.45 * sc[..., None]) + np.array((0.55, 0.55, 0.53)) * 0.45 * sc[..., None]
            rgh = rgh * (1 - 0.4 * sc) + 0.4 * 0.4 * sc
    # ---- rust from the ground + seams
    rustk = prm["rust"]
    if m.rustable and rustk > 0 and not tiny:
        nh = fbm(rng, P, 0.03, 4)
        nm = fbm(rng, P, 0.14, 3)
        rise = 0.10 + 0.35 * rustk
        gw_ = np.clip(1 - wz / rise, 0, 1) ** 1.4
        seam = np.exp(-ed / 0.012)
        field = rustk * (1.15 * gw_ + 0.35 * seam * (1 - np.clip(wz / 1.2, 0, 1) * 0.7)) * (0.55 + 0.9 * nm)
        mask = smooth(field + 0.22 * (nh - 0.5), 0.26, 0.48)
        # blend 3 rust tones
        t = fbm(rng, P, 0.05, 3)
        rc = RUST[1][None, None, :] * (1 - t[..., None]) + RUST[2][None, None, :] * t[..., None]
        rc = rc * (0.8 + 0.4 * fbm(rng, P, 0.006, 2)[..., None])
        alb = alb * (1 - mask[..., None]) + rc * mask[..., None]
        rgh = rgh * (1 - mask) + (0.86 + 0.1 * nh) * mask
        met *= (1 - mask)
        hgt += mask * (nh - 0.5) * 0.12 - mask * 0.02
    # ---- dust on up-facing surfaces + settled grit near the floor
    up = np.clip(nz, 0, 1) ** 3
    dk = prm["dust"]
    if dk > 0 and not tiny:
        dn = fbm(rng, P, 0.05, 4)
        amount = np.clip(dk * (0.38 * up + 0.10 * np.clip(1 - wz / 0.4, 0, 1)) * (0.5 + dn), 0, 0.7)
        alb = alb * (1 - amount[..., None]) + DUST * amount[..., None]
        rgh = rgh * (1 - amount) + 0.9 * amount
        met *= (1 - amount * 0.8)
    # ---- bevel & cavity ao
    bw = 0.0035
    t = np.clip(ed / bw, 0, 1)
    hb = -(1 - t) ** 2 * 0.22
    hgt = hgt + hb
    hgt_s = ndi.gaussian_filter(hgt, 0.8)
    cav = ndi.gaussian_filter(hgt, max(2.0, P.px(0.006))) - hgt
    ao = np.clip(1 - cav * 7.0, 0.3, 1.0)
    ao *= 0.78 + 0.22 * smooth(wz, 0.0, 0.18)
    if ch.params.get("ao_edge"):
        ao *= 0.55 + 0.45 * smooth(ed, 0.0, ch.params["ao_edge"])
    if ch.params.get("ao_mult"):
        ao *= ch.params["ao_mult"]
    # ---- normal map
    hm = (hgt_s - 0.5) * HR
    gx = np.gradient(hm, axis=1) * P.sx
    gy = np.gradient(hm, axis=0) * P.sy
    nxv = -gx; nyv = gy
    nl = np.sqrt(nxv ** 2 + nyv ** 2 + 1)
    nrm = np.stack([nxv / nl, nyv / nl, 1 / nl], -1)
    nrm = nrm * 0.5 + 0.5
    alb = np.clip(alb, 0, 1)
    rgh = np.clip(rgh, 0.05, 1)
    met = np.clip(met, 0, 1)
    orm = np.stack([ao, rgh, met], -1)
    return alb, nrm, orm
