"""Texture validator for props and the material library.

Scans assets/props/**/textures/*.png and assets/materials/**/*.png, checks each file and writes
assets/texture_validation.json.  Exit status 1 on any hard failure.

checks (all files): readable, power-of-two size, mode, per-channel min/max/mean, flat-image detection
normal maps  : decoded vectors (OpenGL, +Y up): mean blue > 0.5, |len-1| small, no flat (0,0,0) pixels
ORM maps     : AO / roughness / metallic ranges and degenerate-channel detection
tileable     : seam score = mean |wrapped-edge difference| / mean |interior neighbour difference|
               (1.0 = perfect, > SEAM_WARN visible, > SEAM_FAIL hard failure);
               repetition hint = highest normalised autocorrelation peak at lags 40 px..N/2 on high-passed luminance
               (reported, warned when high unless the material is marked periodic_by_design)

usage: /tmp/venv/bin/python tools/materials/validate_textures.py [--quiet]
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SEAM_WARN, SEAM_FAIL = 1.0, 1.6
REP_WARN = 0.55


def lum(a):
    a = a.astype(np.float32) / 255.0
    return a[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32) if a.ndim == 3 else a


def _decorr(A, B):
    """1 - Pearson correlation between two line stacks (rows = lines), averaged over lines."""
    A = A - A.mean(1, keepdims=True); B = B - B.mean(1, keepdims=True)
    den = np.sqrt((A * A).sum(1) * (B * B).sum(1)) + 1e-9
    return float(1 - ((A * B).sum(1) / den).mean())


def seam_score(g, axes="xy"):
    """Discontinuity of the wrap pair relative to the worst *interior* neighbour pair.
    For every adjacent column pair (k,k+1) we measure 1-correlation along the edge; the seam pair
    (N-1,0) is divided by the 99th percentile of all interior pairs.  A properly wrapped image
    scores <= ~1 even if a real feature (joint, groove) sits on the seam; a cut image scores >> 1."""
    out = {}
    g = g if g.ndim == 3 else g[..., None]
    g = g[..., [c for c in range(g.shape[2]) if g[..., c].std() > 1e-3] or [0]]
    for ax, key in ((1, "x"), (0, "y")):
        if key not in axes:
            continue
        v = np.moveaxis(g, ax, 0)                       # (N, lines, C): index 0 = position across the seam axis
        n = v.shape[0]
        ds = []
        for k in range(n):
            a, b = v[k], v[(k + 1) % n]
            ds.append(np.mean([_decorr(a[:, c][None], b[:, c][None]) for c in range(v.shape[2])]))
        ds = np.array(ds)
        out[key] = float(ds[-1] / (np.percentile(ds[:-1], 99) + 0.05))
    return out


def repetition(g):
    from scipy import ndimage as ndi
    n = g.shape[0]
    z = g - ndi.gaussian_filter(g, 10, mode="wrap")          # remove low-frequency cloud structure
    F = np.fft.rfft2(z)
    ac = np.fft.irfft2(F * np.conj(F), s=z.shape)
    ac = np.fft.fftshift(ac / (ac[0, 0] + 1e-9))
    c = n // 2
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(yy - c, xx - c)
    m = (r > 40) & (r < n * 0.5)
    k = np.argmax(np.where(m, ac, -1))
    py, px = np.unravel_index(k, ac.shape)
    return float(ac[py, px]), [int(px - c), int(py - c)]


def check_file(path, meta):
    rel = os.path.relpath(path, ROOT)
    res = dict(file=rel, errors=[], warnings=[])
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:  # noqa
        res["errors"].append(f"unreadable: {e}")
        return res
    w, h = im.size
    res.update(size=[w, h], mode=im.mode)
    pot = lambda v: v > 0 and (v & (v - 1)) == 0
    if not (pot(w) and pot(h)):
        res["errors"].append(f"size {w}x{h} is not power of two")
    if im.mode not in ("RGB", "RGBA", "L", "I;16"):
        res["warnings"].append(f"unusual mode {im.mode}")
    a = np.asarray(im)
    ch = a.reshape(-1, a.shape[-1]) if a.ndim == 3 else a.reshape(-1, 1)
    res["channel_min"] = ch.min(0).tolist(); res["channel_max"] = ch.max(0).tolist()
    res["channel_mean"] = [round(float(x), 2) for x in ch.mean(0)]
    name = os.path.basename(path)
    kind = "albedo" if name.endswith("_albedo.png") else "normal" if name.endswith("_normal.png") else \
        "orm" if name.endswith("_orm.png") else "height" if name.endswith("_height.png") else "other"
    res["kind"] = kind
    if (ch.max(0) - ch.min(0)).max() < 2 and kind in ("albedo", "normal"):
        res["errors"].append("flat image")
    sc = a.astype(np.float32) / 255.0 if a.dtype == np.uint8 else a.astype(np.float32) / 65535.0
    if kind == "albedo":
        L = lum(a)
        res["mean_luminance"] = round(float(L.mean()), 3)
        if L.mean() < 0.04 or L.mean() > 0.92:
            res["warnings"].append(f"albedo mean luminance {L.mean():.3f} outside PBR range")
        if L.max() > 0.97 and (L > 0.97).mean() > 0.02:
            res["warnings"].append("more than 2% of albedo is near-white")
    if kind == "normal":
        v = sc[..., :3] * 2 - 1
        ln = np.linalg.norm(v, axis=-1)
        flat0 = float((a[..., :3].sum(-1) == 0).mean())
        res["normal"] = dict(mean_blue=round(float(sc[..., 2].mean()), 3), mean_len=round(float(ln.mean()), 3),
                             max_len_dev=round(float(np.abs(ln - 1).max()), 3), mean_len_dev=round(float(np.abs(ln - 1).mean()), 4),
                             flat_zero_pixels=round(flat0, 5), mean_xy=[round(float(v[..., 0].mean()), 4), round(float(v[..., 1].mean()), 4)])
        if sc[..., 2].mean() <= 0.5:
            res["errors"].append(f"normal mean blue {sc[...,2].mean():.3f} <= 0.5")
        if np.abs(ln - 1).mean() > 0.03:
            res["errors"].append(f"normal vectors not unit length (mean dev {np.abs(ln-1).mean():.3f})")
        if flat0 > 0.005:
            res["errors"].append(f"{flat0*100:.2f}% pixels are (0,0,0) in normal map")
        if abs(v[..., 0].mean()) > 0.08 or abs(v[..., 1].mean()) > 0.08:
            res["warnings"].append("normal map has large average XY tilt")
    if kind == "orm":
        rng = {n: [round(float(sc[..., i].min()), 3), round(float(sc[..., i].max()), 3), round(float(sc[..., i].mean()), 3)] for i, n in enumerate(["ao", "roughness", "metallic"])}
        res["orm"] = rng
        if sc[..., 1].max() - sc[..., 1].min() < 0.02:
            res["warnings"].append("roughness channel is nearly constant")
        if sc[..., 1].min() < 0.03:
            res["warnings"].append("roughness reaches ~0 (perfect mirror)")
        if sc[..., 0].mean() < 0.4:
            res["warnings"].append("AO channel very dark on average")
        if sc[..., 0].min() < 0.0 or sc[..., 2].max() > 1.0:
            res["errors"].append("ORM out of range")
    if meta:
        ax = meta.get("tileable_axes", "xy")
        if kind in ("albedo", "normal", "orm", "height") and ax:
            g = lum(a) if kind == "albedo" else (sc[..., :2] if kind == "normal" else sc)
            s = seam_score(g, ax)
            res["seam_score"] = {k: round(v, 3) for k, v in s.items()}
            worst = max(s.values())
            if worst > SEAM_FAIL:
                res["errors"].append(f"visible seam (score {worst:.2f} > {SEAM_FAIL})")
            elif worst > SEAM_WARN:
                res["warnings"].append(f"seam score {worst:.2f} > {SEAM_WARN}")
            if kind == "albedo":
                pk, lag = repetition(lum(a))
                res["repetition"] = dict(peak=round(pk, 3), lag_px=lag, periodic_by_design=bool(meta.get("periodic_by_design")))
                if pk > REP_WARN and not meta.get("periodic_by_design"):
                    res["warnings"].append(f"autocorrelation peak {pk:.2f} at lag {lag} suggests repetition")
    return res


def main():
    quiet = "--quiet" in sys.argv
    mj = os.path.join(ROOT, "assets", "materials", "materials.json")
    mats = {}
    if os.path.exists(mj):
        for m in json.load(open(mj)).get("materials", []):
            mats[m["id"]] = m
    files = sorted(glob.glob(os.path.join(ROOT, "assets", "props", "*", "textures", "*.png")) +
                   glob.glob(os.path.join(ROOT, "assets", "materials", "**", "*.png"), recursive=True))
    files = [f for f in files if os.path.basename(f) != "material_library.png"]
    results = []
    for f in files:
        meta = None
        parts = os.path.relpath(f, os.path.join(ROOT, "assets")).split(os.sep)
        if parts[0] == "materials" and len(parts) >= 3 and parts[1] in mats:
            m = mats[parts[1]]
            if m.get("tileable_axes", "xy"):
                meta = dict(m)
        results.append(check_file(f, meta))
    n_err = sum(len(r["errors"]) for r in results); n_warn = sum(len(r["warnings"]) for r in results)
    seams = [max(r["seam_score"].values()) for r in results if "seam_score" in r]
    summary = dict(files=len(results), files_with_errors=sum(1 for r in results if r["errors"]),
                   files_with_warnings=sum(1 for r in results if r["warnings"]), hard_failures=n_err, warnings=n_warn,
                   tileable_files_checked=len(seams), worst_seam_score=round(max(seams), 3) if seams else None,
                   thresholds=dict(seam_warn=SEAM_WARN, seam_fail=SEAM_FAIL, repetition_warn=REP_WARN), passed=n_err == 0)
    json.dump(dict(summary=summary, results=results), open(os.path.join(ROOT, "assets", "texture_validation.json"), "w"), indent=1)
    if not quiet:
        for r in results:
            for e in r["errors"]:
                print("ERROR  ", r["file"], e)
            for w in r["warnings"]:
                print("warn   ", r["file"], w)
    print(json.dumps(summary))
    sys.exit(0 if n_err == 0 else 1)


if __name__ == "__main__":
    main()
