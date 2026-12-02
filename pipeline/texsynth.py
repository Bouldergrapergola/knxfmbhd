"""ZTEX - mesh-map driven PBR texture synthesis (system python3: numpy, scipy, Pillow).
usage: python3 pipeline/texsynth.py <asset> [--conditions factory,field,worn,repaint] [--texsets a,b]

All procedural detail is evaluated in asset space (baked position map), so it is seamless across
UV islands and has a constant physical scale on every asset. Wear is driven by baked edge
curvature + AO + authored handling zones, not uniform noise.
Outputs assets/textures/<asset>/<texset>/<cond>/T_<texset>_<cond>_{BaseColor,ORM,Normal}.png
(ORM = R occlusion, G roughness, B metallic; Normal = OpenGL/glTF +Y).
"""
import numpy as np, json, os, sys, math, time, zlib
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = json.load(open(os.path.join(ROOT, "library", "materials.json")))
COND = json.load(open(os.path.join(ROOT, "library", "conditions.json")))["presets"]
SURF_NAMES = list(LIB["surfaces"].keys())
FONTS = {
    "RobotoCondensed-Bold": "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Bold.ttf",
    "RobotoCondensed-Medium": "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Medium.ttf",
    "DejaVuSans-Bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
}


def lin(h):
    h = h.lstrip("#"); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ noise
class Noise:
    def __init__(self, seed=7, res=96):
        rng = np.random.default_rng(seed)
        v = ndimage.gaussian_filter(rng.random((res, res, res)).astype(np.float32), 1.3, mode="wrap")
        self.v = ((v - v.mean()) / v.std() * 0.19 + 0.5).astype(np.float32)
        self.res = res
        self.rots = [np.linalg.qr(rng.normal(size=(3, 3)))[0].astype(np.float32) for _ in range(64)]
        self.offs = rng.random((64, 3)).astype(np.float32) * res

    def at(self, q, k=0):
        """q: (M,3) lattice-space coordinates."""
        q = q @ self.rots[k % 64].T + self.offs[k % 64]
        return ndimage.map_coordinates(self.v, q.T, order=1, mode="grid-wrap").astype(np.float32)

    def fbm(self, P, freq, octaves=3, k=0, gain=0.5):
        s = np.zeros(len(P), np.float32); a = 1.0; tot = 0.0; f = freq
        for o in range(octaves):
            s += a * self.at(P * f, k * 7 + o); tot += a; a *= gain; f *= 2.03
        return (s / tot - 0.5) * (1.0 + 0.35 * (octaves - 1)) + 0.5


# ------------------------------------------------------------------ decals
def logo_image(px=512):
    """Kestrel Mechanica mark: hexagon frame + stylised stooping-kestrel chevrons (original)."""
    im = Image.new("L", (px, px), 0); d = ImageDraw.Draw(im)
    c = px / 2; R = px * 0.47
    hexo = [(c + R * math.cos(math.radians(90 + 60 * i)), c - R * math.sin(math.radians(90 + 60 * i))) for i in range(6)]
    d.polygon(hexo, fill=255)
    Ri = R * 0.84
    hexi = [(c + Ri * math.cos(math.radians(90 + 60 * i)), c - Ri * math.sin(math.radians(90 + 60 * i))) for i in range(6)]
    d.polygon(hexi, fill=0)
    s = px / 512
    for dy, w in ((0, 1.0), (70, 0.78)):
        pts = [(256 - 170 * w, 190 + dy), (256, 290 + dy), (256 + 170 * w, 190 + dy), (256 + 170 * w, 235 + dy), (256, 335 + dy), (256 - 170 * w, 235 + dy)]
        d.polygon([(x * s, y * s) for x, y in pts], fill=255)
    d.polygon([(x * s, y * s) for x, y in [(256, 95), (296, 165), (256, 200), (216, 165)]], fill=255)
    return np.asarray(im, np.float32) / 255


def decal_mask(dc, ppm=40000):
    if dc["type"] == "logo":
        m = logo_image(512); return m, dc["height"], dc["height"]
    font = ImageFont.truetype(FONTS[dc.get("font", "RobotoCondensed-Bold")], int(dc["height"] * ppm / 0.72))
    l, t, r, b = font.getbbox(dc["text"])
    pad = 6
    im = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad - l, pad - t), dc["text"], font=font, fill=255)
    m = np.asarray(im, np.float32) / 255
    return m, m.shape[1] / ppm, m.shape[0] / ppm


def project_decal(dc, P, Nn):
    m, Wm, Hm = decal_mask(dc)
    n = np.array(dc["normal"], np.float32); n /= np.linalg.norm(n)
    up = np.array(dc["up"], np.float32)
    rgt = np.cross(up, n)
    if dc.get("rotate"):
        a = math.radians(dc["rotate"]); ca, sa = math.cos(a), math.sin(a)
        rgt, up = rgt * ca + up * sa, -rgt * sa + up * ca
    d = P - np.array(dc["center"], np.float32)
    s = d @ rgt / Wm + 0.5; t = d @ up / Hm + 0.5; dist = np.abs(d @ n)
    ok = (s > 0) & (s < 1) & (t > 0) & (t < 1) & (dist < dc.get("max_dist", 0.002)) & ((Nn @ n) > 0.5)
    out = np.zeros(len(P), np.float32)
    if ok.any():
        rows = (1 - t[ok]) * (m.shape[0] - 1); cols = s[ok] * (m.shape[1] - 1)
        out[ok] = ndimage.map_coordinates(m, [rows, cols], order=1)
    return out


# ------------------------------------------------------------------ main synthesis
def surface_tables():
    n = len(SURF_NAMES)
    T = {k: np.zeros(n, np.float32) for k in ["rough", "metal", "cvar", "rvar", "wmode", "wrough", "wmetal", "wedge", "wscr", "depth",
                                              "drough", "dmetal", "mtype", "amp", "freq", "pitch", "axis", "dirt", "hasdeep"]}
    T["base"] = np.zeros((n, 3), np.float32); T["wcol"] = np.zeros((n, 3), np.float32); T["dcol"] = np.zeros((n, 3), np.float32)
    modes = {"reveal": 0, "chip": 1, "scuff": 2, "polish": 3}
    mtypes = {"none": 0, "grain": 1, "peel": 2, "stipple": 3, "brushed": 4, "ribs": 5, "knurl": 6}
    for i, (name, s) in enumerate(LIB["surfaces"].items()):
        T["base"][i] = lin(s["base"]); T["rough"][i] = s["rough"]; T["metal"][i] = s["metal"]
        T["cvar"][i] = s.get("color_var", 0.05); T["rvar"][i] = s.get("rough_var", 0.05); T["dirt"][i] = s.get("dirt", 1.0)
        w = s.get("wear", {"mode": "scuff", "color": s["base"], "rough": s["rough"], "metal": s["metal"], "edge": 0, "scratch": 0})
        T["wmode"][i] = modes[w["mode"]]; T["wcol"][i] = lin(w["color"]); T["wrough"][i] = w["rough"]; T["wmetal"][i] = w["metal"]
        T["wedge"][i] = w.get("edge", 1); T["wscr"][i] = w.get("scratch", 1); T["depth"][i] = w.get("depth", 0)
        if "deep_color" in w:
            T["dcol"][i] = lin(w["deep_color"]); T["drough"][i] = w["deep_rough"]; T["dmetal"][i] = w["deep_metal"]; T["hasdeep"][i] = 1
        mi = s.get("micro", {"type": "none"})
        T["mtype"][i] = mtypes[mi["type"]]; T["amp"][i] = mi.get("amp", 0); T["freq"][i] = mi.get("freq", 1000)
        T["pitch"][i] = mi.get("pitch", 0.002); T["axis"][i] = mi.get("axis", 2)
    return T


def synth_texset(short, ts, spec, conds, noise, outroot):
    t0 = time.time()
    mp = np.load(os.path.join(ROOT, "work", short, "maps", ts + ".npz"))
    rep = json.load(open(os.path.join(ROOT, "work", short, "maps", "bake_report.json"))).get(ts, {})
    sid = mp["sid"]; H, W = sid.shape
    cov = sid >= 0
    flat = np.flatnonzero(cov.ravel())
    P = mp["pos"].reshape(-1, 3)[flat]
    Nn = mp["nrm"].reshape(-1, 3)[flat].astype(np.float32)
    Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-6)
    ao = mp["ao"].ravel()[flat].astype(np.float32)
    e1 = mp["e1"].ravel()[flat].astype(np.float32); e2 = mp["e2"].ravel()[flat].astype(np.float32)
    S = sid.ravel()[flat].astype(np.int64); part = mp["part"].ravel()[flat].astype(np.int64)
    T = surface_tables()
    density = spec["texture_sets"][ts]["density_px_per_m"]; texel = 1.0 / density

    # ---- shared fields (condition independent)
    n_lo = noise.fbm(P, 9, 3, 1); n_mid = noise.fbm(P, 45, 3, 2); n_mid2 = noise.fbm(P, 60, 2, 3)
    n_hi = noise.fbm(P, 260, 2, 4); n_vhi = noise.at(P * 1400, 5)
    e1n = np.clip(e1 / max(np.percentile(e1, 99.5), 1e-4), 0, 1)
    e2n = np.clip(e2 / max(np.percentile(e2, 99.0), 1e-4), 0, 1)
    convex = sstep(0.25, 0.6, ao)
    edge = np.maximum(e1n, 0.8 * e2n) * convex
    cav = np.clip((1 - ao) * 1.7, 0, 1)
    zone = np.zeros(len(P), np.float32)
    for z in spec["zones"]:
        if z["texset"] != ts: continue
        d = np.linalg.norm(P - np.array(z["center"], np.float32), axis=1)
        zone = np.maximum(zone, z["strength"] * np.exp(-(d / z["radius"]) ** 2))
    soot = np.zeros(len(P), np.float32)
    for a in spec["attachments"].values():
        if a["texset"] == ts:
            for s_ in a.get("soot", []):
                d = np.linalg.norm(P - np.array(s_["center"], np.float32), axis=1)
                soot = np.maximum(soot, np.exp(-(d / s_["radius"]) ** 2))

    def scratches(k, stretch_axis_angle):
        a = math.radians(stretch_axis_angle)
        R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]], np.float32)
        q = (P @ R.T) * np.array([700, 45, 700], np.float32)
        r = 1 - np.abs(2 * noise.at(q, 40 + k) - 1)
        return 0.35 * sstep(0.975, 0.994, r) * sstep(0.62, 0.78, noise.fbm(P, 22, 2, 50 + k)) * np.clip(0.2 + zone, 0, 1)
    scr = np.maximum(scratches(0, 8), 0.8 * scratches(1, -35))

    # ---- micro height (condition independent)
    mt = T["mtype"][S]; amp = T["amp"][S]
    h_micro = np.zeros(len(P), np.float32)
    m = mt == 1; h_micro[m] = (n_vhi[m] - 0.5) * amp[m]
    m = mt == 2; h_micro[m] = (noise.fbm(P[m], 700, 2, 9) - 0.5) * amp[m] if m.any() else 0
    m = mt == 3
    if m.any():
        st = noise.at(P[m] * T["freq"][S[m]][:, None], 11)
        h_micro[m] = sstep(0.58, 0.70, st) * amp[m]
    m = mt == 4
    if m.any(): h_micro[m] = (noise.at(P[m] * np.array([3000, 40, 3000], np.float32), 12) - 0.5) * amp[m]
    m = mt == 5
    if m.any():
        ax = T["axis"][S[m]].astype(int); coord = P[m][np.arange(m.sum()), ax]
        h_micro[m] = np.abs(np.sin(np.pi * coord / T["pitch"][S[m]])) ** 0.6 * amp[m]
    m = mt == 6
    if m.any():
        idx = np.flatnonzero(m); hk = np.zeros(len(idx), np.float32)
        for pi, (ax, c1, c2) in rep.get("knurl", {}).items():
            sel = part[idx] == int(pi)
            if not sel.any(): continue
            Q = P[idx[sel]]; ax = int(ax); o = [i for i in range(3) if i != ax]
            u = Q[:, o[0]] - c1; v = Q[:, o[1]] - c2
            arc = np.arctan2(v, u) * np.sqrt(u * u + v * v); s = Q[:, ax]
            pt = T["pitch"][S[idx[sel]]]
            hk[sel] = np.abs(np.sin(np.pi * (arc + s) / pt)) * np.abs(np.sin(np.pi * (arc - s) / pt))
        h_micro[idx] = (1 - hk ** 0.5) * -amp[idx]

    # ---- decals
    decals = [(d, project_decal(d, P, Nn)) for d in spec["decals"] if d["texset"] == ts]

    rng = np.random.default_rng(zlib.crc32(ts.encode()))
    pj = rng.normal(0, 0.025, 64).astype(np.float32)[np.clip(part, 0, 63)]
    posfull = mp["pos"]
    out_info = {}
    for cname in conds:
        c = COND[cname]
        base = T["base"][S]
        cfac = 1 + 2 * T["cvar"][S] * ((n_lo - 0.5) + 0.5 * (n_mid - 0.5))
        col = base * cfac[:, None] * (1 + pj)[:, None]
        rough = T["rough"][S] + T["rvar"][S] * 2 * (n_mid2 - 0.5)
        metal = T["metal"][S].copy()
        height = h_micro.copy()

        wv = edge * (0.5 + 1.0 * n_hi) + zone * c["zone"] * 0.55 * (0.3 + 0.9 * n_mid)
        thr = 1.0 - c["edge"] * T["wedge"][S] * 0.8
        wear = sstep(thr, thr + 0.05, wv)
        deep = sstep(thr + 0.22, thr + 0.27, wv) * T["hasdeep"][S]
        sc = scr * sstep(0.0, 0.3, c["scratch"] * T["wscr"][S]) * (n_lo > (0.62 - 0.35 * c["scratch"]))
        mode = T["wmode"][S]
        wc = T["wcol"][S]; wr = T["wrough"][S]; wm = T["wmetal"][S]
        # reveal / chip / scuff / polish
        w_all = np.maximum(wear, sc)
        k = np.where(mode == 2, 0.7, 1.0) * w_all
        k = np.where(mode == 3, 0.0, k)
        col = col * (1 - k[:, None]) + wc * k[:, None]
        rough = rough * (1 - w_all) + wr * w_all
        metal = metal * (1 - k) + wm * k
        dsel = deep * (mode == 1)
        col = col * (1 - dsel[:, None]) + T["dcol"][S] * dsel[:, None]
        rough = rough * (1 - dsel) + T["drough"][S] * dsel; metal = metal * (1 - dsel) + T["dmetal"][S] * dsel
        height -= (wear * (mode == 1)) * T["depth"][S] + sc * 1.2e-5
        # decals (under any overpaint)
        for dc, mk in decals:
            if dc["mode"] in ("engrave", "paint"):
                dcol = lin(dc["color"])
                col = col * (1 - mk[:, None]) + dcol * mk[:, None]
                rough = rough * (1 - mk) + (0.45 if dc["mode"] == "engrave" else 0.55) * mk
                metal = metal * (1 - mk)
            if dc["mode"] == "engrave": height -= mk * dc["depth"]
            if dc["mode"] == "emboss": height += mk * dc["depth"]
        # overpaint (field repaint)
        if "overpaint" in c:
            op = c["overpaint"]
            pm = ~np.isin(S, [SURF_NAMES.index(s) for s in op["skip"]])
            pw = edge * (0.5 + 1.0 * n_hi) + zone * 0.7 * (0.3 + 0.9 * n_mid)
            pthr = 1.05 - op["edge"] * 0.75
            chip = np.maximum(sstep(pthr, pthr + 0.05, pw), scr * (n_lo > 0.45) * op["scratch"])
            cover = pm * (1 - chip) * (0.92 + 0.08 * sstep(0.3, 0.7, n_mid))
            pc = lin(op["color"]) * (1 + 0.12 * (n_lo - 0.5))[:, None] * (1 + 0.06 * (noise.fbm(P, 120, 2, 21) - 0.5))[:, None]
            col = col * (1 - cover[:, None]) + pc * cover[:, None]
            rough = rough * (1 - cover) + op["rough"] * cover; metal = metal * (1 - cover)
            height += cover * op["depth"] + (pm * cover) * (noise.fbm(P, 500, 2, 22) - 0.5) * 1.2e-5
        # environment: dirt in cavities, dust on up-facing, smudges, fade, soot
        dirt = np.clip(cav ** 1.3 * c["dirt"] * (0.45 + 0.9 * n_mid) * T["dirt"][S], 0, 1)
        dust = np.clip(np.clip(Nn[:, 2], 0, 1) ** 2 * c["dust"] * (0.2 + 0.9 * n_lo) * (0.5 + 0.6 * n_hi), 0, 0.8)
        g = lin(LIB["grime_color"]); du = lin(LIB["dust_color"])
        col = col * (1 - 0.75 * dirt[:, None]) + g * 0.75 * dirt[:, None]
        col = col * (1 - 0.5 * dust[:, None]) + du * 0.5 * dust[:, None]
        rough = np.clip(rough + 0.25 * dirt + 0.3 * dust, 0, 1); metal = metal * (1 - 0.6 * np.maximum(dirt, dust))
        smud = c["smudge"] * zone * sstep(0.55, 0.72, n_mid2)
        rough = rough * (1 - 0.35 * smud)
        fade = c["fade"] * np.clip(Nn[:, 2], 0, 1) * (0.5 + 0.5 * n_lo)
        col = col * (1 - fade[:, None]) + lin(LIB["fade_color"]) * col.mean(1, keepdims=True) * 2.2 * fade[:, None]
        sk = np.clip(soot * c["soot"] * (0.4 + 0.8 * n_mid) * (0.6 + 0.6 * cav), 0, 0.95)
        col = col * (1 - sk[:, None]) + lin(LIB["soot_color"]) * sk[:, None]
        rough = rough * (1 - sk) + 0.82 * sk; metal = metal * (1 - sk)

        # ---- to image grids
        def grid(vals, ch=1, fill=0.0):
            g = np.full((H * W, ch), fill, np.float32); g[flat] = vals.reshape(len(flat), ch); return g.reshape(H, W, ch)
        Hg = grid(height)[..., 0]
        # seam-aware finite differences (neighbours must be covered and spatially continuous)
        def deriv(axis):
            fwd = np.roll(Hg, -1, axis); bwd = np.roll(Hg, 1, axis)
            pf = np.roll(posfull, -1, axis); pb = np.roll(posfull, 1, axis)
            cf = np.roll(cov, -1, axis) & (np.linalg.norm(pf - posfull, axis=2) < 3 * texel)
            cb = np.roll(cov, 1, axis) & (np.linalg.norm(pb - posfull, axis=2) < 3 * texel)
            d = np.where(cf & cb, (fwd - bwd) / 2, np.where(cf, fwd - Hg, np.where(cb, Hg - bwd, 0)))
            return d / texel
        strength = 4.5
        nx = -deriv(1) * strength; ny = -deriv(0) * strength
        nl = np.sqrt(nx * nx + ny * ny + 1)
        nmap = np.stack([nx / nl, ny / nl, 1 / nl], -1) * 0.5 + 0.5
        bc = grid(to_srgb(col), 3); orm = grid(np.stack([np.clip(ao * 0.85 + 0.15, 0, 1), np.clip(rough, 0.04, 1), np.clip(metal, 0, 1)], 1), 3)
        # dilate into empty texels (prevents mip/filter bleed of background)
        inds = ndimage.distance_transform_edt(~cov, return_distances=False, return_indices=True)
        d = os.path.join(outroot, ts, cname); os.makedirs(d, exist_ok=True)
        paths = {}
        for nm, arr in (("BaseColor", bc), ("ORM", orm), ("Normal", nmap)):
            arr = arr[inds[0], inds[1]]
            img = Image.fromarray(np.flipud((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)), "RGB")
            p = os.path.join(d, f"T_{ts}_{cname}_{nm}.png"); img.save(p, optimize=True); paths[nm] = os.path.relpath(p, ROOT)
        out_info[cname] = paths
    print(f"TEX {ts} {W}px conds={conds} {time.time() - t0:.1f}s", flush=True)
    return out_info


def main():
    short = sys.argv[1]
    conds = ["factory", "field", "worn", "repaint"]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--conditions": conds = sys.argv[i + 1].split(",")
        if a == "--texsets": only = set(sys.argv[i + 1].split(","))
    spec = json.load(open(os.path.join(ROOT, "work", short, "spec.json")))
    noise = Noise()
    outroot = os.path.join(ROOT, "assets", "textures", short)
    man_p = os.path.join(outroot, "texture_manifest.json")
    manifest = json.load(open(man_p)) if os.path.exists(man_p) else {}
    for ts in spec["texture_sets"]:
        if only and ts not in only: continue
        manifest[ts] = synth_texset(short, ts, spec, conds, noise, outroot)
    json.dump(manifest, open(man_p, "w"), indent=1)
    print("TEXSYNTH_OK")


if __name__ == "__main__":
    main()
