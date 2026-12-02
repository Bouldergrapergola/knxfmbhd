"""Kit: collects charts from primitives, packs one 2048 working atlas, paints,
downsamples to 1024 PBR maps (albedo / normal / ORM) and writes mesh.json.
"""
import json
import math
import os
import time

import numpy as np
from PIL import Image, ImageDraw

from propgeo import *          # noqa: F401,F403
from propgeo import (Chart, FACES, box_face_chart, lathe_charts, sweep_charts,
                     prism_charts, recalc_normals, T, Rx, Ry, Rz, mul, about)
from proppaint import *        # noqa: F401,F403
from proppaint import Panel, raster_attrs, weather, M, INK, Ink

WORK = 2048
OUT = 1024
PAD = 4
MINPX = 6


_LATHE_KW = {"subdiv", "facet", "crease", "paint", "phase", "params", "seg_params", "seg_mult", "deform", "deform_n"}
_SWEEP_KW = {"closed", "caps", "paint", "params", "n0"}
_PRISM_KW = {"smooth", "crease", "paint", "params", "caps"}


def _split(kw, known):
    """Unknown keyword args are chart weathering params (wear, rust, flood...)."""
    out = {k: v for k, v in kw.items() if k in known}
    extra = {k: v for k, v in kw.items() if k not in known}
    if extra:
        p = dict(out.get("params") or {})
        p.update(extra)
        out["params"] = p
    return out


class Kit:
    def __init__(self, prop_id, seed=1, flood_h=0.35):
        self.id = prop_id
        self.seed = seed
        self.flood_h = flood_h
        self.charts = []
        self.parts = []

    # ---------------------------------------------------------- primitives
    def _add(self, charts):
        for c in charts:
            if c.part not in self.parts:
                self.parts.append(c.part)
            c.drop_degenerate()
            self.charts.append(c)
        return charts

    def box(self, part, lo, hi, mat, xf=None, mult=1.0, faces=None, skip=(), name=None, **params):
        faces = faces or {}
        name = name or part
        out = []
        for f in FACES:
            if f in skip:
                continue
            fd = dict(faces.get(f, {}))
            fm = fd.pop("mat", mat)
            fmult = fd.pop("mult", mult)
            paint = fd.pop("paint", [])
            if callable(paint):
                paint = [paint]
            prm = dict(params); prm.update(fd)
            out.append(box_face_chart(part, name, lo, hi, f, fm, fmult, paint, prm, xf))
        return self._add(out)

    def lathe(self, part, name, profile, segs, mat, xf=None, mult=1.0, **kw):
        kw = _split(kw, _LATHE_KW)
        return self._add(lathe_charts(part, name, profile, segs, mat, mult=mult, xf=xf, **kw))

    def cyl(self, part, name, r, z0, z1, segs, mat, xf=None, mult=1.0, caps=(True, True), **kw):
        prof = []
        if caps[0]: prof.append((0.0, z0))
        prof += [(r, z0), (r, z1)]
        if caps[1]: prof.append((0.0, z1))
        return self.lathe(part, name, prof, segs, mat, xf=xf, mult=mult, **kw)

    def sweep(self, part, name, path, radius, segs, mat, xf=None, mult=1.0, **kw):
        kw = _split(kw, _SWEEP_KW)
        return self._add(sweep_charts(part, name, path, radius, segs, mat, mult=mult, xf=xf, **kw))

    def prism(self, part, name, poly, depth, mat, xf=None, mult=1.0, **kw):
        kw = _split(kw, _PRISM_KW)
        return self._add(prism_charts(part, name, poly, depth, mat, mult=mult, xf=xf, **kw))

    # composite parts used by several props -----------------------------
    def hexbolt(self, part, name, xf, af, h, mat="zinc", shaft=None, shaft_len=0.0, mult=0.35, **params):
        """Hex head/nut (axis +Z from z=0), optional round shaft below."""
        r = af / math.sqrt(3)
        out = self.lathe(part, name + ".hex", [(r * 0.0 + r, 0.0), (r, h), (r * 0.82, h * 1.02), (0, h * 1.02)], 6,
                         mat, xf=xf, mult=mult, facet=True, crease=0, params=params)
        if shaft:
            out += self.cyl(part, name + ".shaft", shaft, -shaft_len, 0.0, 8, mat, xf=xf, mult=mult,
                            caps=(True, False), params=params)
        return out

    def meter(self, part, name, xf, R, spec, mat="bakelite", mult_dial=3.0):
        """Panel meter: bezel ring + dial disc.  Local +Z is out of the panel."""
        Rb = R
        prof = [(Rb, 0.0), (Rb, 0.017), (Rb - 0.008, 0.017), (Rb - 0.008, 0.011), (0.0, 0.011)]
        return self.lathe(part, name, prof, 28, mat, xf=xf, mult=0.6,
                          paint={3: [lambda P, s=spec: P.dial(**s)]}, seg_mult={3: mult_dial},
                          seg_params={3: {"wear": 0.0, "dust": 0.6, "rust": 0.0}})

    def lamp(self, part, name, xf, r, mat, segs=12):
        prof = [(r * 1.4, 0.0), (r * 1.4, 0.006), (r * 1.12, 0.008), (r, 0.008), (r, 0.013),
                (r * 0.78, 0.0185), (r * 0.42, 0.0215), (0.0, 0.0225)]
        out = self.lathe(part, name + ".bezel", prof[:3] + [prof[3]], segs, "galv", xf=xf, mult=0.3,
                         params={"wear": 0.0})
        out += self.lathe(part, name + ".lens", prof[3:], segs, mat, xf=xf, mult=0.35,
                          params={"wear": 0.0, "rust": 0.0})
        return out

    def pushbutton(self, part, name, xf, r, mat, segs=14, h=0.014):
        prof = [(r * 1.3, 0.0), (r * 1.3, 0.004), (r * 1.15, 0.006), (r, 0.006), (r, h),
                (r * 0.85, h + 0.0025), (0.0, h + 0.0025)]
        out = self.lathe(part, name + ".ring", prof[:4], segs, "galv", xf=xf, mult=0.3, params={"wear": 0.0})
        out += self.lathe(part, name + ".cap", prof[3:], segs, mat, xf=xf, mult=0.35, params={"wear": 0.1})
        return out

    def knob(self, part, name, xf, r, h, mat="bakelite", segs=16):
        prof = [(r, 0.0), (r, h * 0.55), (r * 0.82, h * 0.8), (r * 0.8, h), (0, h)]
        out = self.lathe(part, name, prof, segs, mat, xf=xf, mult=0.4, crease=50, params={"wear": 0.0})
        # pointer ridge
        out += self.box(part, (-r * 0.08, 0.0, h * 0.98), (r * 0.08, r * 0.86, h * 1.1), "ivory", name=name + ".ptr",
                        xf=xf, mult=0.3, wear=0.0)
        return out

    # --------------------------------------------------------------- packing
    def _sizes(self, D):
        sizes = []
        for ch in self.charts:
            ppm = D * ch.mult
            Wp = max(MINPX, int(math.ceil(ch.w * ppm)))
            Hp = max(MINPX, int(math.ceil(ch.h * ppm)))
            lim = WORK - 2 * PAD
            if Wp > lim or Hp > lim:
                s = lim / max(Wp, Hp)
                Wp = max(MINPX, int(Wp * s)); Hp = max(MINPX, int(Hp * s))
            sizes.append((Wp, Hp))
        return sizes

    def _pack(self, sizes):
        """MaxRects, best short side fit."""
        free = [(0, 0, WORK, WORK)]
        order = sorted(range(len(sizes)), key=lambda i: -(sizes[i][0] + 2 * PAD) * (sizes[i][1] + 2 * PAD))
        pos = {}
        for i in order:
            w = sizes[i][0] + 2 * PAD; h = sizes[i][1] + 2 * PAD
            best = None
            for fx, fy, fw, fh in free:
                if fw >= w and fh >= h:
                    sc = (min(fw - w, fh - h), max(fw - w, fh - h))
                    if best is None or sc < best[0]:
                        best = (sc, fx, fy)
            if best is None:
                return None
            _, px, py = best
            pos[i] = (px, py)
            new = []
            for fx, fy, fw, fh in free:
                if px >= fx + fw or px + w <= fx or py >= fy + fh or py + h <= fy:
                    new.append((fx, fy, fw, fh)); continue
                if px > fx: new.append((fx, fy, px - fx, fh))
                if px + w < fx + fw: new.append((px + w, fy, fx + fw - px - w, fh))
                if py > fy: new.append((fx, fy, fw, py - fy))
                if py + h < fy + fh: new.append((fx, py + h, fw, fy + fh - py - h))
            new = list(dict.fromkeys(new))
            free = [r for r in new if not any(
                o is not r and o[0] <= r[0] and o[1] <= r[1] and o[0] + o[2] >= r[0] + r[2]
                and o[1] + o[3] >= r[1] + r[3] for o in new)]
        return pos

    def pack(self):
        lo, hi = 60.0, 3000.0
        best = None
        for _ in range(16):
            mid = (lo + hi) / 2
            sizes = self._sizes(mid)
            pos = self._pack(sizes)
            if pos is not None:
                lo = mid; best = (mid, sizes, pos)
            else:
                hi = mid
        D, sizes, pos = best
        self.D = D
        for i, ch in enumerate(self.charts):
            ch.px = sizes[i]; ch.rect = (*pos[i], sizes[i][0] + 2 * PAD, sizes[i][1] + 2 * PAD)
            Wp, Hp = ch.px
            rx, ry = pos[i]
            u = (rx + PAD + ch.L[:, 0] * Wp / ch.w) / WORK
            v = 1 - (ry + PAD + Hp - ch.L[:, 1] * Hp / ch.h) / WORK
            ch.uv = np.stack([u, v], 1)
        used = sum((c.rect[2] * c.rect[3]) for c in self.charts)
        self.fill = used / (WORK * WORK)
        return D

    # ------------------------------------------------------------------ bake
    def bake(self, outdir, verbose=True):
        t0 = time.time()
        D = self.pack()
        tex_dir = os.path.join(outdir, "textures")
        os.makedirs(tex_dir, exist_ok=True)
        A = np.zeros((WORK, WORK, 3), np.float32) + 0.5
        N = np.zeros((WORK, WORK, 3), np.float32); N[..., 2] = 1; N = N * 0.5 + 0.5
        O = np.zeros((WORK, WORK, 3), np.float32); O[..., 0] = 1; O[..., 1] = 0.8
        for ci, ch in enumerate(self.charts):
            rng = np.random.default_rng(self.seed * 100003 + ci)
            Wp, Hp = ch.px
            P = Panel(ch, Wp, Hp)
            P.attr = raster_attrs(ch, Wp, Hp)
            for fn in ch.paint:
                fn(P)
            a, n, o = weather(P, ch, rng, self.flood_h)
            rx, ry, rw, rh = ch.rect
            for dst, src in ((A, a), (N, n), (O, o)):
                dst[ry:ry + rh, rx:rx + rw] = np.pad(src, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge")
        # downsample 2x
        a1 = A.reshape(OUT, 2, OUT, 2, 3).mean((1, 3))
        n1 = (N * 2 - 1).reshape(OUT, 2, OUT, 2, 3).mean((1, 3))
        n1 = n1 / np.maximum(np.linalg.norm(n1, axis=-1, keepdims=True), 1e-6)
        n1 = n1 * 0.5 + 0.5
        o1 = O.reshape(OUT, 2, OUT, 2, 3).mean((1, 3))
        def save(arr, name):
            Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(
                os.path.join(tex_dir, name), optimize=True)
        pid = self.id
        save(a1, f"{pid}_albedo.png"); save(n1, f"{pid}_normal.png"); save(o1, f"{pid}_orm.png")
        self._write_mesh(outdir)
        self._uv_layout(outdir, a1)
        if verbose:
            print(f"[{pid}] charts={len(self.charts)} D={D:.0f}px/m@2048 ({D/2:.0f}px/m@1024) "
                  f"fill={self.fill*100:.0f}% bake={time.time()-t0:.1f}s")

    # ------------------------------------------------------------------ export
    def _write_mesh(self, outdir):
        parts = {}
        flipped = 0; total = 0
        for ch in self.charts:
            p = parts.setdefault(ch.part, {"positions": [], "normals": [], "uvs": [], "tris": []})
            off = len(p["positions"])
            p["positions"] += np.round(ch.V, 6).tolist()
            p["normals"] += np.round(ch.N, 5).tolist()
            p["uvs"] += np.round(ch.uv, 6).tolist()
            p["tris"] += (ch.Tr + off).tolist()
            a, b, c = (ch.V[ch.Tr[:, i]] for i in range(3))
            fn = np.cross(b - a, c - a)
            vn = ch.N[ch.Tr[:, 0]] + ch.N[ch.Tr[:, 1]] + ch.N[ch.Tr[:, 2]]
            d = np.einsum("ij,ij->i", fn, vn)
            flipped += int((d < 0).sum()); total += len(d)
        self.flipped = flipped; self.total_tris = total
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, "mesh.json"), "w") as f:
            json.dump({"id": self.id, "parts": parts}, f, separators=(",", ":"))
        print(f"[{self.id}] tris={total} flipped_vs_normals={flipped} parts={len(parts)}")
        print("   per-part tris:", {k: len(v["tris"]) for k, v in parts.items()})

    def _uv_layout(self, outdir, albedo):
        im = Image.fromarray((np.clip(albedo, 0, 1) * 120).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(im)
        for ch in self.charts:
            uv = ch.uv * OUT
            for t in ch.Tr:
                pts = [(uv[i][0], OUT - uv[i][1]) for i in t]
                d.polygon(pts, outline=(255, 210, 60))
            x, y, w, h = ch.rect
            d.rectangle([x / 2, y / 2, (x + w) / 2, (y + h) / 2], outline=(60, 200, 255))
        im.save(os.path.join(outdir, "uv_layout.png"))
