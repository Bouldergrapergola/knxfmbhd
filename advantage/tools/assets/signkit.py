"""Signage kit: fictional enamel / painted-steel plates painted into one 2048x2048 atlas, plus the plate
meshes (thin bevelled plate + screw heads) that reference their own atlas cell.

1 px of the atlas = 1 mm of plate.  Cell layout (see CELLS): plate region, an 8 px gutter ring that the
plate side walls map to, and a strip below the plate with four 24x24 px screw-head swatches.

Everything here is original: DejaVu fonts shipped with the OS are used for lettering only; pictograms are
drawn from primitives.  No real brands, logos or institutions.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ATLAS_DIR = os.path.join(ROOT, "assets", "materials", "signage_atlas")
PROPS = os.path.join(ROOT, "assets", "props")
AT = 2048
GUT = 8            # gutter ring around the plate region
STRIP = 36         # strip under the plate holding the 4 screw swatches
BEV = 3            # bevel width in mm (= outer 3 px of the plate region)
FONTS = {
    "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "cond": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "light": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
}

# id -> plate size in mm (W,H), thickness mm, cell origin (x,y) of the *cell* (gutter included)
SIGNS = {
    "sign_unit_g1": dict(W=600, H=400, T=4, pos=(0, 0)),
    "sign_unit_g2": dict(W=600, H=400, T=4, pos=(616, 0)),
    "sign_unit_g3": dict(W=600, H=400, T=4, pos=(1232, 0)),
    "sign_unit_g4": dict(W=600, H=400, T=4, pos=(0, 452)),
    "sign_hv_danger": dict(W=300, H=400, T=4, pos=(616, 452)),
    "sign_no_entry_authorised": dict(W=300, H=400, T=4, pos=(932, 452)),
    "sign_fire_assembly": dict(W=400, H=400, T=5, pos=(1248, 452)),
    "sign_hard_hat": dict(W=300, H=300, T=4, pos=(1664, 452)),
    "sign_hall_name": dict(W=1200, H=300, T=6, pos=(0, 904)),
    "sign_control_room": dict(W=600, H=200, T=4, pos=(1216, 904)),
    "sign_exit_arrow": dict(W=400, H=200, T=3, pos=(1216, 1156)),
    "sign_flood_level": dict(W=250, H=800, T=5, pos=(1632, 904)),
}
PLACEMENT = dict(type="wall", origin="bottom-centre of back face; back on y=0; front faces -Y")


def cell_rect(sid):
    s = SIGNS[sid]
    x, y = s["pos"]
    return x + GUT, y + GUT, s["W"], s["H"]     # plate region x0,y0,W,H


# ------------------------------------------------------------------ noise
def fn(rng, H, W, beta=2.0, size=40.0, ax=1.0, ay=1.0, uniform=True):
    """Spectral noise on an HxW grid. size = smallest feature in px; ax/ay > 1 stretch along that axis."""
    F = np.fft.rfft2(rng.standard_normal((H, W)).astype(np.float32))
    fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.rfftfreq(W)[None, :]
    k = np.sqrt((fx * ax) ** 2 + (fy * ay) ** 2) * 64.0
    amp = np.maximum(k, 0.5) ** (-beta / 2.0) * np.exp(-(k / (64.0 / size)) ** 4)
    amp[0, 0] = 0
    z = np.fft.irfft2(F * amp, s=(H, W)).astype(np.float32)
    if not uniform:
        return z / (z.std() + 1e-9)
    r = np.empty(z.size, np.float32)
    r[np.argsort(z.ravel(), kind="stable")] = np.linspace(0, 1, z.size, dtype=np.float32)
    return r.reshape(z.shape)


def sm(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def drip(src, length):
    H = src.shape[0]
    k = np.exp(-np.arange(H) / max(length, 1)).astype(np.float32)
    n2 = 1 << int(np.ceil(np.log2(H * 2)))
    out = np.fft.irfft(np.fft.rfft(src, n=n2, axis=0) * np.fft.rfft(k, n=n2)[:, None], n=n2, axis=0)[:H]
    return np.clip(out / k.sum(), 0, 1).astype(np.float32)


def font(kind, px):
    return ImageFont.truetype(FONTS[kind], int(px))


# ------------------------------------------------------------- art helpers (2x supersampled canvas)
SS = 2


class Art:
    """RGB art on a supersampled canvas + 'stencil' mask of areas that are paint (not bare enamel ground)."""

    def __init__(self, W, H, ground):
        self.W, self.H = W, H
        self.im = Image.new("RGB", (W * SS, H * SS), tuple(ground))
        self.d = ImageDraw.Draw(self.im)

    def P(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def rect(self, x0, y0, x1, y1, fill, r=0):
        if r:
            self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=fill)
        else:
            self.d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill)

    def frame(self, x0, y0, x1, y1, t, color, r=0):
        if r:
            self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, outline=color, width=int(t * SS))
        else:
            self.d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], outline=color, width=int(t * SS))

    def circle(self, cx, cy, r, fill=None, outline=None, w=0):
        self.d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=fill, outline=outline, width=int(w * SS))

    def poly(self, pts, fill):
        self.d.polygon(self.P(pts), fill=fill)

    def text(self, s, cx, cy, h, fill, kind="bold", maxw=None, track=0):
        """Centre text (cx,cy) with cap height ~h px; shrinks to fit maxw."""
        px = h / 0.73
        f = font(kind, px * SS)
        w = self.d.textlength(s, font=f) + track * SS * (len(s) - 1)
        if maxw and w > maxw * SS:
            px *= maxw * SS / w
            f = font(kind, px * SS)
            w = self.d.textlength(s, font=f) + track * SS * (len(s) - 1)
        asc = f.getmetrics()[0]
        if track:
            x = cx * SS - w / 2
            for ch in s:
                self.d.text((x, cy * SS), ch, font=f, fill=fill, anchor="lm")
                x += self.d.textlength(ch, font=f) + track * SS
        else:
            self.d.text((cx * SS, cy * SS), s, font=f, fill=fill, anchor="mm")

    def final(self):
        return np.asarray(self.im.resize((self.W, self.H), Image.LANCZOS), np.float32) / 255.0

    def mask_of(self, draw_fn):
        m = Image.new("L", (self.W * SS, self.H * SS), 0)
        d = ImageDraw.Draw(m)
        draw_fn(d)
        return np.asarray(m.resize((self.W, self.H), Image.LANCZOS), np.float32) / 255.0


C = dict(
    ivory=(222, 216, 190), white=(228, 226, 214), black=(24, 23, 22), red=(168, 34, 28), yellow=(220, 176, 36),
    green=(26, 106, 70), blue=(24, 78, 150), reseda=(60, 82, 66), reseda_d=(44, 62, 50), oxide=(112, 54, 40),
    grey=(120, 124, 124), orange=(196, 92, 30), dgrey=(54, 58, 58),
)


def corner_screws(W, H, inset=18):
    return [(inset, inset), (W - inset, inset), (inset, H - inset), (W - inset, H - inset)]


# ------------------------------------------------------------------ the twelve designs
def art_hv_danger(W, H):
    a = Art(W, H, C["white"])
    a.frame(7, 7, W - 8, H - 8, 6, C["black"], r=10)
    a.rect(16, 16, W - 17, 92, C["red"])
    a.text("DANGER", W / 2, 54, 46, C["white"], "cond", maxw=W - 60, track=2)
    tri = [(W / 2, 108), (W / 2 + 108, 292), (W / 2 - 108, 292)]
    a.poly(tri, C["black"])
    a.poly([(W / 2, 132), (W / 2 + 88, 280), (W / 2 - 88, 280)], C["yellow"])
    bolt = [(0.0, -62), (-30, 12), (-6, 12), (-20, 62), (32, -14), (6, -14), (24, -62)]
    a.poly([(W / 2 + x * 0.95, 224 + y * 0.9) for x, y in bolt], C["black"])
    a.text("110 kV", W / 2, 336, 44, C["black"], "bold", maxw=W - 50)
    a.text("HIGH VOLTAGE", W / 2, 372, 16, C["black"], "cond", maxw=W - 60, track=2)
    return a


def art_unit(W, H, n, out_of_service=False):
    a = Art(W, H, C["ivory"])
    a.frame(9, 9, W - 10, H - 10, 8, C["black"], r=12)
    a.text("GENERATING UNIT", W / 2, 54, 28, C["black"], "cond", maxw=W - 90, track=4)
    a.text(f"G{n}", W / 2, 202, 214, C["black"], "bold")
    a.rect(30, 330, W - 31, 334, C["red"])
    a.text("VARDA HPP  ·  63 MW", W / 2, 362, 20, C["oxide"], "cond", maxw=W - 90, track=3)
    return a


def art_no_entry(W, H):
    a = Art(W, H, C["white"])
    a.frame(7, 7, W - 8, H - 8, 6, C["black"], r=10)
    a.circle(W / 2, 140, 108, fill=C["red"])
    a.circle(W / 2, 140, 76, fill=C["white"])
    a.rect(W / 2 - 66, 140 - 17, W / 2 + 66, 140 + 17, C["red"])
    a.text("NO ENTRY", W / 2, 286, 36, C["black"], "cond", maxw=W - 40)
    a.rect(34, 312, W - 35, 314, C["black"])
    a.text("AUTHORISED", W / 2, 342, 24, C["black"], "cond", maxw=W - 50, track=1)
    a.text("PERSONNEL ONLY", W / 2, 374, 24, C["black"], "cond", maxw=W - 50, track=1)
    return a


def art_fire_assembly(W, H):
    a = Art(W, H, C["green"])
    a.frame(12, 12, W - 13, H - 13, 5, C["white"], r=14)
    cx, cy = W / 2, 168
    for ang in (0, 90, 180, 270):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pts = [(0, -122), (24, -92), (8, -92), (8, -78), (-8, -78), (-8, -92), (-24, -92)]
        a.poly([(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts], C["white"])
    for (dx, dy, sc) in ((-30, 4, 0.9), (30, 4, 0.9), (0, -4, 1.0)):
        a.circle(cx + dx, cy + dy - 38 * sc, 13 * sc, fill=C["white"])
        a.poly([(cx + dx - 18 * sc, cy + dy + 36 * sc), (cx + dx + 18 * sc, cy + dy + 36 * sc), (cx + dx + 13 * sc, cy + dy - 18 * sc), (cx + dx - 13 * sc, cy + dy - 18 * sc)], C["white"])
    a.text("ASSEMBLY", W / 2, 322, 34, C["white"], "cond", maxw=W - 50, track=2)
    a.text("POINT  B", W / 2, 362, 34, C["white"], "cond", maxw=W - 50, track=2)
    return a


def art_exit(W, H):
    a = Art(W, H, C["green"])
    a.frame(8, 8, W - 9, H - 9, 4, C["white"], r=10)
    a.text("EXIT", W * 0.40, H / 2, 82, C["white"], "bold", maxw=W * 0.52, track=3)
    ax, ay = W * 0.80, H / 2
    a.poly([(ax - 56, ay - 20), (ax + 4, ay - 20), (ax + 4, ay - 46), (ax + 62, ay), (ax + 4, ay + 46), (ax + 4, ay + 20), (ax - 56, ay + 20)], C["white"])
    return a


def art_hard_hat(W, H):
    a = Art(W, H, C["blue"])
    a.frame(9, 9, W - 10, H - 10, 4, C["white"], r=12)
    cx, cy = W / 2, 118
    a.circle(cx, cy + 6, 78, fill=C["white"])
    a.circle(cx, cy + 6, 66, fill=C["blue"])
    # helmet: dome + brim + ridge
    a.d.pieslice([(cx - 50) * SS, (cy - 46) * SS, (cx + 50) * SS, (cy + 54) * SS], 180, 360, fill=C["white"])
    a.rect(cx - 62, cy + 4, cx + 62, cy + 20, C["white"], r=7)
    a.rect(cx - 8, cy - 46, cx + 8, cy - 8, C["blue"])
    a.text("HARD HAT", W / 2, 238, 24, C["white"], "cond", maxw=W - 50, track=2)
    a.text("MANDATORY", W / 2, 268, 24, C["white"], "cond", maxw=W - 50, track=2)
    return a


def art_hall_name(W, H):
    a = Art(W, H, C["reseda_d"])
    a.frame(12, 12, W - 13, H - 13, 6, C["ivory"], r=16)
    a.frame(26, 26, W - 27, H - 27, 2, C["ivory"], r=8)
    a.text("VARDA HPP — MACHINE HALL", W / 2, 132, 78, C["ivory"], "cond", maxw=W - 120, track=2)
    a.rect(120, 196, W - 121, 199, C["ivory"])
    a.text("GENERATING UNITS  G1 – G4", W / 2, 236, 28, C["ivory"], "cond", maxw=W - 200, track=6)
    return a


def art_control_room(W, H):
    a = Art(W, H, C["black"])
    a.frame(8, 8, W - 9, H - 9, 4, C["ivory"], r=10)
    a.text("CONTROL ROOM", W / 2, 88, 62, C["ivory"], "cond", maxw=W - 90, track=3)
    a.rect(60, 136, W - 61, 138, C["yellow"])
    a.text("ACCESS BY PERMIT ONLY", W / 2, 166, 20, C["yellow"], "cond", maxw=W - 100, track=3)
    return a


def art_flood(W, H):
    a = Art(W, H, C["white"])
    a.frame(7, 7, W - 8, H - 8, 5, C["black"], r=9)
    a.rect(16, 16, W - 17, 214, C["red"])
    a.text("MAX", W / 2, 62, 40, C["white"], "cond")
    a.text("FLOOD", W / 2, 112, 40, C["white"], "cond", maxw=W - 40)
    a.text("1987", W / 2, 170, 52, C["white"], "bold", maxw=W - 40)
    # tide staff: E-pattern graduations every 50 mm, numerals every 0.25 m (staff 0 at plate bottom)
    top, bot = 236, H - 26
    gx0, gx1 = 36, 120
    n = int((bot - top) / 50)
    for i in range(n + 1):
        y = bot - i * 50
        if i < n:
            a.rect(gx0, y - 50, gx1, y, C["black"] if i % 2 == 0 else C["white"])
        a.rect(gx1, y - 1, gx1 + (46 if i % 5 == 0 else 24), y + 1, C["black"])
    a.frame(gx0, top + (bot - top) - n * 50, gx1, bot, 2, C["black"])
    for i in range(0, n + 1, 5):
        a.text(f"{i // 5 * 0.25 + 0.0:.2f}".rstrip("0").rstrip("."), 190, bot - i * 50 - 14, 15, C["black"], "cond")
    a.text("m", 190, bot + 4 - 5, 13, C["black"], "cond")
    return a


# each design: (builder, enamel?, wear params).  fade/chip/rust/dirt in 0..1
DESIGN = {
    "sign_hv_danger": (lambda W, H: art_hv_danger(W, H), dict(kind="enamel", fade=0.25, chip=0.55, rust=0.8, dirt=0.35, dents=2, seed=11)),
    "sign_unit_g1": (lambda W, H: art_unit(W, H, 1), dict(kind="enamel", fade=0.1, chip=0.30, rust=0.5, dirt=0.30, dents=1, seed=21)),
    "sign_unit_g2": (lambda W, H: art_unit(W, H, 2), dict(kind="enamel", fade=0.3, chip=0.40, rust=0.4, dirt=0.4, dents=1, seed=22)),
    "sign_unit_g3": (lambda W, H: art_unit(W, H, 3, True), dict(kind="enamel", fade=0.2, chip=0.45, rust=0.9, dirt=0.5, dents=2, seed=23, out_of_service=True)),
    "sign_unit_g4": (lambda W, H: art_unit(W, H, 4), dict(kind="enamel", fade=0.35, chip=0.35, rust=0.45, dirt=0.35, dents=0, seed=24)),
    "sign_no_entry_authorised": (lambda W, H: art_no_entry(W, H), dict(kind="paint", fade=0.45, chip=0.6, rust=0.7, dirt=0.4, dents=1, seed=31)),
    "sign_fire_assembly": (lambda W, H: art_fire_assembly(W, H), dict(kind="enamel", fade=0.55, chip=0.2, rust=0.3, dirt=0.3, dents=0, seed=41)),
    "sign_exit_arrow": (lambda W, H: art_exit(W, H), dict(kind="enamel", fade=0.2, chip=0.35, rust=0.35, dirt=0.4, dents=1, seed=51)),
    "sign_hard_hat": (lambda W, H: art_hard_hat(W, H), dict(kind="paint", fade=0.3, chip=0.5, rust=0.5, dirt=0.3, dents=1, seed=61)),
    "sign_hall_name": (lambda W, H: art_hall_name(W, H), dict(kind="enamel", fade=0.15, chip=0.35, rust=0.55, dirt=0.55, dents=1, seed=71)),
    "sign_control_room": (lambda W, H: art_control_room(W, H), dict(kind="enamel", fade=0.2, chip=0.25, rust=0.3, dirt=0.35, dents=0, seed=81)),
    "sign_flood_level": (lambda W, H: art_flood(W, H), dict(kind="paint", fade=0.1, chip=0.5, rust=0.6, dirt=0.75, dents=0, seed=91, silt=True)),
}


def stencil_out_of_service(W, H, rng):
    """G3: the lower half is painted over in grey-oxide with a rough brush edge and a stencilled OUT OF SERVICE."""
    y0 = int(H * 0.56)
    base = np.zeros((H, W), np.float32)
    edge = (fn(rng, H, W, 2.0, 30, ax=0.3, ay=3.0, uniform=False) * 7).astype(np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None] + 0 * np.arange(W)[None, :]
    cover = sm(yy - (y0 + edge[:, :]), -1.0, 1.0)
    drips = drip(sm(cover * (yy < y0 + 24) * fn(rng, H, W, 1.2, 10, ax=1, ay=0.3), 0.4, 0.5), 30)
    cover = np.maximum(cover, sm(drips, 0.2, 0.4) * 0.9 * (1 - cover))
    # brush strokes: horizontal grain
    stroke = fn(rng, H, W, 1.3, 40, ax=0.1, ay=3.0)
    paint = np.stack([0.43 + 0.04 * stroke, 0.42 + 0.04 * stroke, 0.38 + 0.04 * stroke], -1)
    art = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(art)
    f = font("bold", 42 * SS)
    for s, cy in (("OUT OF", y0 + 62), ("SERVICE", y0 + 112)):
        w = d.textlength(s, font=f)
        d.text((W * SS / 2, cy * SS), s, font=f, fill=255, anchor="mm")
        # stencil bridges: vertical gaps through letters
        x = W * SS / 2 - w / 2
        for k in range(1, int(w // (32 * SS)) + 1):
            d.rectangle([x + k * 32 * SS, (cy - 30) * SS, x + k * 32 * SS + 3 * SS, (cy + 30) * SS], fill=0)
    stn = np.asarray(art.resize((W, H), Image.LANCZOS), np.float32) / 255.0 * (cover > 0.5)
    return cover, paint, stn


# --------------------------------------------------------------- weathering + material maps
RUST = [np.array(c, np.float32) / 255 for c in ((128, 70, 40), (96, 56, 38), (60, 40, 32))]


def weather(art, W, H, p, rng, screws):
    a = art.final()
    x = np.arange(W, dtype=np.float32)[None, :]; y = np.arange(H, dtype=np.float32)[:, None]
    ed = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) + 0 * x * y
    # rounded corners: signed distance to the outline
    R = 8.0
    dxc = np.maximum(np.abs(x - (W - 1) / 2) - ((W - 1) / 2 - R), 0); dyc = np.maximum(np.abs(y - (H - 1) / 2) - ((H - 1) / 2 - R), 0)
    sd = R - np.hypot(dxc, dyc)                     # >0 inside the rounded outline (distance to edge near corners)
    ed = np.minimum(ed, np.where((dxc > 0) & (dyc > 0), sd, ed))
    enamel = p["kind"] == "enamel"
    out_of_service = p.get("out_of_service")
    h = np.zeros((H, W), np.float32)                # metres
    rough = np.full((H, W), 0.28 if enamel else 0.55, np.float32)
    met = np.zeros((H, W), np.float32)
    # enamel gloss texture / paint grain
    peel = fn(rng, H, W, 1.2, 4, uniform=False) * 0.0000
    low = fn(rng, H, W, 2.4, 160)
    mid = fn(rng, H, W, 2.0, 40)
    hi = fn(rng, H, W, 1.0, 3)
    rough += (0.10 * (low - 0.5) + 0.05 * (hi - 0.5)) * (1 if enamel else 2)
    a = a * (1 + 0.10 * (low - 0.5) + 0.05 * (mid - 0.5))[..., None]
    h += (hi - 0.5) * 0.00006 + (mid - 0.5) * 0.00008
    # raised border/pressed rib: plates get a pressed rim 5 px inside the edge
    h += np.exp(-((ed - 5.5) / 1.4) ** 2) * 0.00045
    # sun fade: bleach + desaturate in a diagonal low-frequency pattern
    fade = p["fade"] * sm(0.55 * low + 0.45 * (1 - y / H) + 0.2 * (mid - 0.5), 0.35, 0.85)
    g = a.mean(-1, keepdims=True)
    a = a * (1 - 0.55 * fade[..., None]) + (g * 0.8 + 0.18) * 0.55 * fade[..., None]
    rough += fade * 0.18
    # paint-over (G3)
    if out_of_service:
        cover, paint, stn = stencil_out_of_service(W, H, rng)
        a = a * (1 - cover[..., None]) + paint * cover[..., None]
        a = a * (1 - 0.88 * stn[..., None]) + np.array([0.80, 0.78, 0.70]) * 0.88 * stn[..., None]
        rough = rough * (1 - cover) + 0.62 * cover
        h += cover * 0.00020
        h += cover * (fn(rng, H, W, 1.3, 40, ax=0.1, ay=3.0) - 0.5) * 0.00015
        ragged = np.clip(ndi.gaussian_filter(cover, 1.5) - cover, 0, 1)
    # chips: angular exposure of enamel ground; more along edges and around screw holes
    chipn = fn(rng, H, W, 1.6, 6) * 0.55 + fn(rng, H, W, 1.0, 2.5) * 0.45
    chipn = (np.argsort(np.argsort(chipn.ravel())).reshape(H, W) / (H * W)).astype(np.float32)
    sc_prox = np.zeros((H, W), np.float32)
    for (sx, sy) in screws:
        sc_prox = np.maximum(sc_prox, np.exp(-(np.hypot(x - sx, y - sy) / 13.0) ** 2))
    prox = np.exp(-ed / 9.0) * 0.8 + sc_prox * 1.1 + 0.025
    pr = np.clip(p["chip"] * prox, 0, 1)
    chip = sm(chipn - (1 - pr), 0, 0.02)
    deep = chip * sm(fn(rng, H, W, 1.5, 12) + 0.25 * np.exp(-ed / 12), 0.55, 0.65)
    ground = np.array((0.30, 0.31, 0.30), np.float32) if enamel else np.array((0.40, 0.17, 0.13), np.float32)  # steel under enamel / primer under paint
    a = a * (1 - chip[..., None]) + ground * chip[..., None]
    rough = rough * (1 - chip) + 0.55 * chip
    h -= chip * (0.0004 if enamel else 0.00012)
    bare = deep if not enamel else chip * sm(fn(rng, H, W, 1.5, 10), 0.4, 0.5)
    a = a * (1 - bare[..., None]) + np.array((0.42, 0.43, 0.43), np.float32) * bare[..., None]
    met = np.maximum(met, bare); rough = rough * (1 - bare) + 0.38 * bare
    # rust bleed beneath chips/screws; hue varies with sign age
    r = p["rust"]
    t = fn(rng, H, W, 1.8, 20)
    rcol = RUST[1][None, None, :] * (1 - t[..., None]) + RUST[0][None, None, :] * t[..., None]
    halo = ndi.gaussian_filter(chip, 2.5) * sm(fn(rng, H, W, 1.2, 8), 0.3, 0.7) * 1.8
    src = np.clip(chip * 0.6 + sc_prox * 0.5 * r + halo * 0.3, 0, 1) * r
    runs = fn(rng, H, W, 1.7, 6, ax=0.4, ay=6.0)
    stain = np.clip(drip(src, 70 + 90 * r) * 1.4, 0, 1) * sm(runs, 0.30, 0.65)
    stain = np.clip(np.maximum(stain, halo * r), 0, 1)
    a = a * (1 - 0.7 * stain[..., None]) + rcol * (0.7 * stain[..., None])
    rough = rough * (1 - stain * 0.7) + 0.88 * stain * 0.7
    # dirt: vertical grime tracks from the top, dust shelf collects at the bottom edge, silt on flood marker
    dk = p["dirt"]
    st = sm(fn(rng, H, W, 1.8, 6, ax=0.35, ay=7.0), 0.45, 0.8) * (0.4 + 0.6 * (1 - y / H))
    a = a * (1 - 0.30 * dk * st[..., None])
    shelf = np.exp(-(((H - 1 - y) - 5) / 9.0) ** 2) * (0.3 + 0.7 * mid)
    a = a * (1 - 0.25 * dk * shelf[..., None]) + np.array((0.45, 0.42, 0.36)) * (0.12 * dk * shelf[..., None])
    a = a * (1 - 0.45 * dk * sm(low, 0.6, 0.95)[..., None] * 0.4)
    if p.get("silt"):
        tide = H * 0.30 + (fn(rng, H, W, 2.0, 40, uniform=False) * 5)
        fl = sm(y - tide, -2.0, 2.0)
        mud = fn(rng, H, W, 2.0, 12)
        a = a * (1 - fl[..., None] * 0.62) + np.array((0.34, 0.28, 0.20)) * (fl * 0.62)[..., None] * (0.8 + 0.4 * mud[..., None])
        rough = rough * (1 - fl) + 0.95 * fl
        line = np.exp(-((y - tide) / 3.0) ** 2)
        a = a * (1 - 0.35 * line[..., None])
    # scratches
    sm_ = Image.new("L", (W, H), 0); sd_ = ImageDraw.Draw(sm_)
    for _ in range(int(14 + 24 * p["dirt"])):
        x0, y0 = rng.random() * W, rng.random() * H
        L = 8 + rng.random() * 50; an = rng.random() * math.pi
        sd_.line([(x0, y0), (x0 + L * math.cos(an), y0 + L * math.sin(an))], fill=int(110 + rng.random() * 120), width=1)
    scr = ndi.gaussian_filter(np.asarray(sm_, np.float32) / 255.0, 0.5)
    a = a * (1 - 0.40 * scr[..., None]) + np.array((0.56, 0.56, 0.54)) * (0.40 * scr[..., None])
    rough = rough * (1 - 0.3 * scr) + 0.2 * scr
    # dents: soft depressions with a lighter rim
    for _ in range(p.get("dents", 0)):
        cx, cy = rng.random() * W, rng.random() * H * 0.9 + H * 0.05
        rr = 14 + rng.random() * 22
        d = np.hypot((x - cx) * 1.0, (y - cy) * 0.8)
        h -= np.exp(-(d / rr) ** 2) * 0.0012
        a = a * (1 - 0.10 * np.exp(-(d / rr) ** 2)[..., None])
        if enamel:   # enamel cracks around the impact
            crack = np.exp(-((d - rr * 0.8) / 1.0) ** 2) * sm(fn(rng, H, W, 1.2, 3), 0.55, 0.7)
            a = a * (1 - 0.6 * crack[..., None]) + ground * 0.6 * crack[..., None]
    # outermost px ring = bevel (bare steel edge, lighter, metal)
    bev = sm(BEV - ed, 0, 1.0)
    a = a * (1 - 0.7 * bev[..., None]) + np.array((0.36, 0.37, 0.36)) * 0.7 * bev[..., None]
    met = np.maximum(met, bev * 0.9); rough = rough * (1 - bev) + 0.42 * bev
    # hint of ambient occlusion on the border pressing
    ao = np.clip(1 - 0.5 * np.exp(-((ed - 5.5 + 2.2) / 1.2) ** 2) * 0.4, 0.5, 1) * (0.92 + 0.08 * sm(ed, 0, 12))
    return np.clip(a, 0, 1), h, np.clip(rough, 0.04, 1), np.clip(met, 0, 1), ao.astype(np.float32), sd


def screw_swatch(rng, rusty):
    S = 24
    im = Image.new("RGB", (S * SS, S * SS), (60, 60, 58)); d = ImageDraw.Draw(im)
    d.ellipse([(12 - 9.5) * SS, (10.5 - 9.5) * SS, (12 + 9.5) * SS, (10.5 + 9.5) * SS], fill=(148, 150, 148))
    d.ellipse([(12 - 7) * SS, (10.5 - 7) * SS, (12 + 7) * SS, (10.5 + 7) * SS], fill=(168, 170, 168))
    ang = rng.random() * math.pi
    d.line([(12 - 7 * math.cos(ang)) * SS, (10.5 - 7 * math.sin(ang)) * SS, (12 + 7 * math.cos(ang)) * SS, (10.5 + 7 * math.sin(ang)) * SS], fill=(40, 40, 40), width=2 * SS)
    d.rectangle([0, 22 * SS, S * SS, S * SS], fill=(122, 124, 122))      # side wall strip
    a = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32) / 255.0
    yy, xx = np.mgrid[0:S, 0:S]
    rust = sm(rng.random((S, S)).astype(np.float32) * 0.6 + 0.5 * (np.hypot(xx - 12, yy - 10.5) / 10), 0.9 - 0.6 * rusty, 1.0) * rusty
    a = a * (1 - rust[..., None] * 0.65) + RUST[1] * rust[..., None] * 0.65
    return a, rust


def build_atlas(outdir=ATLAS_DIR):
    os.makedirs(outdir, exist_ok=True)
    rng0 = np.random.default_rng(1234)
    alb = np.zeros((AT, AT, 3), np.float32); nrm = np.zeros((AT, AT, 3), np.float32); orm = np.zeros((AT, AT, 3), np.float32)
    hgt = np.zeros((AT, AT), np.float32)
    # background: galvanised edge metal (side walls and unused area)
    g = fn(rng0, AT, AT, 1.2, 6)
    alb[:] = (np.array((0.43, 0.44, 0.43)) * (0.9 + 0.2 * g[..., None])).astype(np.float32)
    orm[..., 0] = 1.0; orm[..., 1] = 0.46; orm[..., 2] = 0.9
    cells = {}
    for sid, s in SIGNS.items():
        W, H = s["W"], s["H"]
        x0, y0, _, _ = cell_rect(sid)
        builder, prm = DESIGN[sid]
        rng = np.random.default_rng(prm["seed"] * 7919)
        art = builder(W, H)
        screws = corner_screws(W, H)
        a, h, r, m, ao, sd = weather(art, W, H, prm, rng, screws)
        outside = sd < 0     # beyond the rounded corner: keep the edge-metal background
        sl = (slice(y0, y0 + H), slice(x0, x0 + W))
        inside = ~outside
        alb[sl][inside] = a[inside]
        orm[sl][..., 0][inside] = ao[inside]; orm[sl][..., 1][inside] = r[inside]; orm[sl][..., 2][inside] = m[inside]
        hgt[sl][inside] = h[inside]
        # side-wall gutter: clean galvanised edge with a darker lower line
        # screw swatches under the plate
        for i in range(4):
            sw, rust_amt = screw_swatch(rng, p_rust(prm, i))
            sx, sy = x0 + 30 * i, y0 + H + 10
            alb[sy:sy + 24, sx:sx + 24] = sw
            orm[sy:sy + 24, sx:sx + 24, 0] = 1.0; orm[sy:sy + 24, sx:sx + 24, 1] = 0.40 + 0.45 * rust_amt; orm[sy:sy + 24, sx:sx + 24, 2] = 1.0 - 0.9 * rust_amt
        cells[sid] = dict(plate_px=[x0, y0, W, H], cell_px=[s["pos"][0], s["pos"][1], W + 2 * GUT, H + 2 * GUT + STRIP],
                          gutter_px=GUT, screw_swatches_px=[[x0 + 30 * i, y0 + H + 10, 24, 24] for i in range(4)],
                          uv_rect=[round(x0 / AT, 5), round(1 - (y0 + H) / AT, 5), round((x0 + W) / AT, 5), round(1 - y0 / AT, 5)],
                          size_mm=[W, H], text=DESIGN_TEXT.get(sid, ""))
    # normals from height (1 px = 1 mm)
    px = 0.001
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) / (2 * px); gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) / (2 * px)
    n = np.stack([-gx * 1.0, gy * 1.0, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    nrm = n * 0.5 + 0.5
    u8 = lambda v: (np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(u8(alb)).save(os.path.join(outdir, "signage_atlas_albedo.png"), optimize=True)
    Image.fromarray(u8(nrm)).save(os.path.join(outdir, "signage_atlas_normal.png"), optimize=True)
    Image.fromarray(u8(orm)).save(os.path.join(outdir, "signage_atlas_orm.png"), optimize=True)
    json.dump(dict(atlas_px=AT, px_per_mm=1.0, uv_origin="bottom-left (glTF/Blender)", bevel_px=BEV, cells=cells),
              open(os.path.join(outdir, "atlas_cells.json"), "w"), indent=1)
    return cells


def p_rust(prm, i):
    return float(np.clip(prm["rust"] * (0.2 + 0.25 * i), 0, 1))


DESIGN_TEXT = {
    "sign_hv_danger": "DANGER / 110 kV / HIGH VOLTAGE", "sign_unit_g1": "G1", "sign_unit_g2": "G2",
    "sign_unit_g3": "G3 (painted over: OUT OF SERVICE)", "sign_unit_g4": "G4", "sign_no_entry_authorised": "NO ENTRY / AUTHORISED PERSONNEL ONLY",
    "sign_fire_assembly": "ASSEMBLY POINT B", "sign_exit_arrow": "EXIT ->", "sign_hard_hat": "HARD HAT MANDATORY",
    "sign_hall_name": "VARDA HPP — MACHINE HALL", "sign_control_room": "CONTROL ROOM / ACCESS BY PERMIT ONLY",
    "sign_flood_level": "MAX FLOOD 1987",
}


# ------------------------------------------------------------------------- geometry
def rounded_outline(W, H, R, n=4):
    """CCW outline of a rounded rectangle (x in [-W/2,W/2], z in [0,H], metres)."""
    pts = []
    cx = [(W / 2 - R, H - R, 0), (-W / 2 + R, H - R, 90), (-W / 2 + R, R, 180), (W / 2 - R, R, 270)]
    for (x, z, a0) in cx:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((x + R * math.cos(a), z + R * math.sin(a)))
    return pts


def inset_outline(W, H, R, b, n=4):
    return rounded_outline(W - 2 * b, H - 2 * b, max(R - b, 0.0005), n)


def build_mesh(sid):
    s = SIGNS[sid]
    Wm, Hm, Tm, b = s["W"] / 1000, s["H"] / 1000, s["T"] / 1000, BEV / 1000
    R = 0.008
    n = 4
    outer = rounded_outline(Wm, Hm, R, n)
    inner = [(x, z + b) if False else (x, z) for x, z in inset_outline(Wm, Hm, R, b, n)]
    inner = [(x, z + b) for x, z in inner]          # inset outline was built at origin z in [0,H-2b]; shift by b
    x0, y0, _, _ = cell_rect(sid)
    N = len(outer)
    pos, nor, uv, tri = [], [], [], []

    def uvp(px, py):       # atlas pixel (x right, y down) -> uv
        return (px / AT, 1.0 - py / AT)

    def plate_uv(x, z):    # world x,z (m) -> atlas px on plate region (1 px = 1 mm)
        return uvp(x0 + (x + Wm / 2) * 1000, y0 + (Hm - z) * 1000)

    def add(P, Nn, UV, T):
        base = len(pos)
        pos.extend(P); nor.extend([Nn] * len(P) if isinstance(Nn, tuple) else Nn); uv.extend(UV)
        tri.extend([[base + a, base + b_, base + c] for a, b_, c in T])

    yf, yo = -Tm, -(Tm - b)
    # front face: fan from centre
    P = [(x, yf, z) for x, z in inner]; ctr = (0.0, yf, Hm / 2)
    UV = [plate_uv(x, z) for x, z in inner]
    P.append(ctr); UV.append(plate_uv(0, Hm / 2))
    T = [(i, (i + 1) % N, N) for i in range(N)]
    # winding: viewed from -Y (outward = -Y); outline is CCW in (x,z) seen from -Y?  verified by normal check below
    add(P, (0.0, -1.0, 0.0), UV, T)
    # bevel ring
    for i in range(N):
        j = (i + 1) % N
        pi, pj = inner[i], inner[j]; oi, oj = outer[i], outer[j]
        Pq = [(pi[0], yf, pi[1]), (pj[0], yf, pj[1]), (oj[0], yo, oj[1]), (oi[0], yo, oi[1])]
        # normal: tilt between -Y and outward
        mx, mz = (oi[0] + oj[0]) / 2, (oi[1] + oj[1]) / 2 - Hm / 2
        L = math.hypot(mx, mz) or 1
        edx, edz = oj[0] - oi[0], oj[1] - oi[1]
        el = math.hypot(edx, edz) or 1
        nx, nz = edz / el, -edx / el
        nv = (nx * 0.7071, -0.7071, nz * 0.7071)
        add(Pq, nv, [plate_uv(*pi), plate_uv(*pj), plate_uv(*oj), plate_uv(*oi)], [(0, 1, 2), (0, 2, 3)])
    # side walls -> gutter ring strips (4 px tall strips, distinct per quad)
    for i in range(N):
        j = (i + 1) % N
        oi, oj = outer[i], outer[j]
        edx, edz = oj[0] - oi[0], oj[1] - oi[1]
        el = math.hypot(edx, edz) or 1
        nx, nz = edz / el, -edx / el
        Pq = [(oi[0], yo, oi[1]), (oj[0], yo, oj[1]), (oj[0], 0.0, oj[1]), (oi[0], 0.0, oi[1])]
        mx, mz = (oi[0] + oj[0]) / 2, (oi[1] + oj[1]) / 2 - Hm / 2
        if abs(mz) / (Hm / 2) >= abs(mx) / (Wm / 2):     # top / bottom strip
            top = mz > 0
            ya = (y0 - 6) if top else (y0 + s["H"] + 2)
            def uvs(px):
                return [uvp(x0 + (oi[0] + Wm / 2) * 1000, ya), uvp(x0 + (oj[0] + Wm / 2) * 1000, ya),
                        uvp(x0 + (oj[0] + Wm / 2) * 1000, ya + 4), uvp(x0 + (oi[0] + Wm / 2) * 1000, ya + 4)]
            UV = uvs(0)
        else:                                            # left / right strip
            right = mx > 0
            xa = (x0 + s["W"] + 2) if right else (x0 - 6)
            ya_i = y0 + (Hm - oi[1]) * 1000; ya_j = y0 + (Hm - oj[1]) * 1000
            UV = [uvp(xa, ya_i), uvp(xa, ya_j), uvp(xa + 4, ya_j), uvp(xa + 4, ya_i)]
        add(Pq, (nx, 0.0, nz), UV, [(0, 1, 2), (0, 2, 3)])
    # screw heads: 12-gon cylinder r=4.5 mm, 1.6 mm high, with 45 degree top chamfer ring
    seg, rs, hs = 12, 0.0045, 0.0016
    for k, (sx, sz) in enumerate(corner_screws(s["W"], s["H"])):
        cx, cz = sx / 1000 - Wm / 2, Hm - sz / 1000
        sw_x, sw_y = x0 + 30 * k, y0 + s["H"] + 10
        ctop = uvp(sw_x + 12, sw_y + 10.5)
        ring, rim = [], []
        for t in range(seg):
            an = 2 * math.pi * t / seg
            ring.append((cx + rs * math.cos(an), cz + rs * math.sin(an)))
        # top disc fan (viewed from -Y); top at y = yf - hs
        yt = yf - hs
        P = [(x, yt, z) for x, z in ring] + [(cx, yt, cz)]
        UV = [uvp(sw_x + 12 + 9 * math.cos(2 * math.pi * t / seg), sw_y + 10.5 - 9 * math.sin(2 * math.pi * t / seg)) for t in range(seg)] + [ctop]
        add(P, (0.0, -1.0, 0.0), UV, [(t, (t + 1) % seg, seg) for t in range(seg)])
        # side wall: strip in the lower rows of the swatch
        for t in range(seg):
            t2 = (t + 1) % seg
            a1, a2 = 2 * math.pi * t / seg, 2 * math.pi * t2 / seg
            nv = (math.cos((a1 + a2) / 2), 0.0, math.sin((a1 + a2) / 2))
            Pq = [(ring[t][0], yf, ring[t][1]), (ring[t2][0], yf, ring[t2][1]), (ring[t2][0], yt, ring[t2][1]), (ring[t][0], yt, ring[t][1])]
            u0 = sw_x + 1 + 22 * t / seg; u1 = sw_x + 1 + 22 * (t + 1) / seg
            add(Pq, nv, [uvp(u0, sw_y + 23.6), uvp(u1, sw_y + 23.6), uvp(u1, sw_y + 22.4), uvp(u0, sw_y + 22.4)], [(0, 1, 2), (0, 2, 3)])
    pos = np.array(pos, np.float64); nor = np.array(nor, np.float64); uv = np.array(uv, np.float64); tri = np.array(tri, np.int32)
    # orient every triangle so its geometric normal agrees with the vertex normal
    for i, (a, b_, c) in enumerate(tri):
        gn = np.cross(pos[b_] - pos[a], pos[c] - pos[a])
        if np.dot(gn, nor[a] + nor[b_] + nor[c]) < 0:
            tri[i] = [a, c, b_]
    return dict(positions=np.round(pos, 6).tolist(), normals=np.round(nor, 5).tolist(), uvs=np.round(uv, 6).tolist(), tris=tri.tolist())


def write_sign(sid, root=PROPS):
    d = os.path.join(root, sid)
    os.makedirs(d, exist_ok=True)
    mesh = dict(parts={"plate": build_mesh(sid)}, id=sid, note="atlas cell UVs; 1 px = 1 mm; front faces -Y; origin bottom-centre of back face")
    json.dump(mesh, open(os.path.join(d, "mesh.json"), "w"))
    return mesh


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "atlas":
        build_atlas()
    elif cmd == "mesh":
        for sid in sys.argv[2:] or SIGNS:
            m = write_sign(sid)
            print(sid, len(m["parts"]["plate"]["tris"]), "tris")
