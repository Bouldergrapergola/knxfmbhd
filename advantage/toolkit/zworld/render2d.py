"""2D map products rendered from actual voxel data: top-down, elevation, annotated plan."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .blocks import color_of, shape_of


def _font(size, bold=False):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""),
              "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular")):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def top_ids(w):
    """Highest visible block per column (skips invisible helper blocks)."""
    vis = np.array([shape_of(s)[0] != "none" for s in w.palette])
    top = w.surface(vis[w.b])
    idx = np.clip(top - w.y0, 0, w.sy - 1)
    ids = np.take_along_axis(w.b, idx[:, :, None], 2)[:, :, 0]
    return top, ids


def hillshade(h):
    gx, gz = np.gradient(h.astype(float))
    n = np.sqrt(gx * gx + gz * gz + 1)
    s = (gx * 0.55 + gz * 0.55 + 0.63) / n  # light from the north-west... inverted gradient
    return np.clip(0.55 + 0.75 * (s / 0.63) * 0.6, 0.35, 1.3)


def topdown(w, scale=2, shade=True):
    lut = np.array([color_of(s) if shape_of(s)[0] != "none" else (0, 0, 0) for s in w.palette], float)
    top, ids = top_ids(w)
    rgb = lut[ids]
    if shade:
        rgb = rgb * hillshade(top)[..., None]
        rgb *= (0.86 + 0.28 * (top - top.min()) / max(1, np.ptp(top)))[..., None]
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8).transpose(1, 0, 2))
    return img.resize((w.sx * scale, w.sz * scale), Image.NEAREST)


def elevation(w, scale=2, step=10):
    top, _ = top_ids(w)
    t = (top - 56) / 140.0
    stops = np.array([[38, 70, 110], [70, 120, 90], [150, 160, 100], [190, 160, 110], [140, 110, 90], [235, 235, 235]], float)
    f = np.clip(t, 0, 0.999) * (len(stops) - 1)
    i = f.astype(int)
    rgb = stops[i] * (1 - (f - i))[..., None] + stops[i + 1] * (f - i)[..., None]
    c = top // step
    edge = np.zeros_like(top, bool)
    edge[1:] |= c[1:] != c[:-1]
    edge[:, 1:] |= c[:, 1:] != c[:, :-1]
    rgb[edge] *= 0.62
    rgb *= hillshade(top)[..., None] ** 0.6
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8).transpose(1, 0, 2))
    return img.resize((w.sx * scale, w.sz * scale), Image.NEAREST)


DCOL = [(230, 80, 60), (60, 140, 230), (240, 190, 40), (120, 200, 200), (240, 130, 200), (170, 120, 60),
        (160, 160, 160), (110, 90, 70), (250, 250, 120), (90, 190, 90), (60, 150, 110)]


def plan_map(w, plan, gameplay=None, scale=2, title=""):
    """Annotated master-plan sheet over the real top-down image."""
    base = topdown(w, scale).convert("RGB")
    g = Image.fromarray((np.asarray(base).astype(float) * 0.55 + 100).clip(0, 255).astype(np.uint8))
    ov = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_s, f_m, f_b = _font(11), _font(14, True), _font(22, True)
    S = scale
    for i, ds in enumerate(plan.DISTRICTS):
        col = DCOL[i % len(DCOL)]
        pts = [(x * S, z * S) for x, z in ds["poly"]]
        d.polygon(pts, fill=col + (46,), outline=col + (255,))
        d.line(pts + [pts[0]], fill=col + (255,), width=3)
        d.text((pts[0][0] + 6, pts[0][1] + 4), f"{ds['id']} {ds['name']}", font=f_m, fill=(255, 255, 255, 255),
               stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for b in plan.BUILDINGS:
        x0, z0, x1, z1 = b["rect"]
        d.rectangle((x0 * S, z0 * S, (x1 + 1) * S, (z1 + 1) * S), outline=(255, 255, 255, 255), width=2)
        d.text((x0 * S + 2, z0 * S + 1), b["id"], font=f_s, fill=(255, 255, 0, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    for lm in plan.LANDMARKS:
        x, z = lm["x"] * S, lm["z"] * S
        d.regular_polygon((x, z, 7), 3, fill=(255, 60, 60, 255), outline=(0, 0, 0, 255))
        d.text((x + 9, z - 7), lm["name"], font=f_s, fill=(255, 220, 220, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    if gameplay:
        for e in gameplay.get("extraction_zones", []):
            x, z = e["pos"][0] * S, e["pos"][2] * S
            d.ellipse((x - 9, z - 9, x + 9, z + 9), outline=(60, 255, 90, 255), width=4)
            d.text((x + 11, z - 6), "EXFIL " + e["name"], font=f_s, fill=(140, 255, 150, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        for sp in gameplay.get("player_spawn_regions", []):
            x0, z0, x1, z1 = sp["rect"]
            d.rectangle((x0 * S, z0 * S, x1 * S, z1 * S), outline=(90, 200, 255, 255), width=2)
            d.text((x0 * S + 2, z0 * S - 13), sp["id"], font=f_s, fill=(160, 225, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    for gx in range(0, w.sx, 128):
        d.line((gx * S, 0, gx * S, w.sz * S), fill=(255, 255, 255, 50))
        d.text((gx * S + 3, w.sz * S - 16), f"x{gx}", font=f_s, fill=(255, 255, 255, 220))
    for gz in range(0, w.sz, 128):
        d.line((0, gz * S, w.sx * S, gz * S), fill=(255, 255, 255, 50))
        d.text((3, gz * S + 2), f"z{gz}", font=f_s, fill=(255, 255, 255, 220))
    d.rectangle((w.sx * S - 250, 12, w.sx * S - 50, 18), fill=(255, 255, 255, 255))
    d.text((w.sx * S - 250, 22), "100 m (100 blocks)", font=f_s, fill=(255, 255, 255, 255))
    d.text((w.sx * S - 40, 8), "N^", font=f_m, fill=(255, 255, 255, 255))
    d.text((10, 6), title, font=f_b, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    return Image.alpha_composite(g.convert("RGBA"), ov).convert("RGB")
