"""Validate GLBs, check UV overlap/density, write manifest.json, validation.json, contact_sheet.png.
Usage: /tmp/venv/bin/python finish_assets.py [props_root]
"""
import json
import os
import struct
import sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"

PROPS = [
    ("relay_cabinet_a", "Relay / protection cabinet RZ-14 (110 kV feeder 2).",
     "Hero prop for the control building and switchyard relay rooms. Interactable searchable container (electronics/wiring "
     "salvage); also solid cover. Reuse with per-instance wear variants."),
    ("control_desk_a", "Unit 3 generator control console with mimic diagram.",
     "Centrepiece of the turbine-hall control room; keycard/quest-document location; line-of-sight blocker (waist-high ledge, "
     "chest-high panel); readable storytelling (frozen meters, shift log, mug)."),
    ("steel_locker_double", "Double personnel locker, left door padlocked, right door ajar.",
     "Searchable container for changing rooms and shift offices; padlocked variant = locked container needing a key; "
     "interior (vest, boots, calendar) tells the 'left in a hurry' story."),
    ("gate_valve_dn300", "DN300 PN10 pipe spool with bolted rising-stem gate valve.",
     "Industrial set dressing for pump galleries and penstock service tunnels; interactable valve (handwheel) for "
     "environmental events (flooding / pressure); waist-high pipe cover."),
    ("oil_drum_200l", "200 L steel drum of transformer oil, dented, hazard band.",
     "Scatter prop around the transformer yard and workshops; low-value flammable loot container / explosive-hazard "
     "candidate; repeatable with colour/wear variants."),
    ("distribution_transformer_a", "630 kVA oil-filled auxiliary-services transformer on a skid.",
     "Landmark prop for substation yards and town electrical rooms; large cover object; loot (copper) / quest objective; "
     "environmental hazard (oil spill) candidate."),
]


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack("<4sII", data[:12])
    pos = 12
    js = None
    bin_len = 0
    while pos < len(data):
        clen, ctype = struct.unpack("<I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + clen]
        if ctype == b"JSON":
            js = json.loads(chunk.decode("utf-8"))
        elif ctype.startswith(b"BIN"):
            bin_len = clen
        pos += 8 + clen
    return data, magic, version, length, js, bin_len


def accessor_array(js, binchunk, idx):
    acc = js["accessors"][idx]
    bv = js["bufferViews"][acc["bufferView"]]
    comp = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[acc["componentType"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride")
    cnt = acc["count"]
    isz = np.dtype(comp).itemsize * n
    if stride and stride != isz:
        raw = np.frombuffer(binchunk, np.uint8, count=stride * cnt, offset=off).reshape(cnt, stride)[:, :isz].copy()
        return raw.view(comp).reshape(cnt, n)
    return np.frombuffer(binchunk, comp, count=cnt * n, offset=off).reshape(cnt, n)


def bin_chunk(data):
    pos = 12
    while pos < len(data):
        clen, ctype = struct.unpack("<I4s", data[pos:pos + 8])
        if ctype.startswith(b"BIN"):
            return data[pos + 8:pos + 8 + clen]
        pos += 8 + clen
    return b""


def uv_stats(js, data):
    """Overlap + density + mirroring from the GLB's actual TEXCOORD_0 / POSITION / indices."""
    bc = bin_chunk(data)
    P = []; UV = []; IDX = []
    off = 0
    for m in js["meshes"]:
        for prim in m["primitives"]:
            p = accessor_array(js, bc, prim["attributes"]["POSITION"]).astype(np.float64)
            uv = accessor_array(js, bc, prim["attributes"]["TEXCOORD_0"]).astype(np.float64)
            ix = accessor_array(js, bc, prim["indices"]).astype(np.int64).reshape(-1, 3)
            P.append(p); UV.append(uv); IDX.append(ix + off); off += len(p)
    P = np.concatenate(P); UV = np.concatenate(UV); IDX = np.concatenate(IDX)
    UVb = UV.copy(); UVb[:, 1] = 1 - UVb[:, 1]          # back to Blender convention (v up)
    R = 2048
    cover = np.zeros((R, R), np.uint16)
    owner = np.full((R, R), -1, np.int64)
    overlap = np.zeros((R, R), bool)
    dens = []; stretch = []; wts = []; mirrored = 0; degenerate = 0
    for t, tri in enumerate(IDX):
        a, b, c = UVb[tri] * R
        area2 = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        p0, p1, p2 = P[tri]
        n3 = np.cross(p1 - p0, p2 - p0)
        A3 = np.linalg.norm(n3) / 2
        if A3 < 1e-9:
            continue
        if abs(area2) < 1e-6:
            degenerate += 1
            continue
        # glTF UV is v-down, converted v up; image rows are v down so the raster (x, R-y) flips again.
        # signed area in "v up" space should be positive for non-mirrored charts (u right, v up viewed from outside)
        if area2 < 0:
            mirrored += 1
        # density (px per metre at 1024) and stretch from the Jacobian
        e1, e2 = p1 - p0, p2 - p0
        d1 = (UVb[tri[1]] - UVb[tri[0]]) * 1024; d2 = (UVb[tri[2]] - UVb[tri[0]]) * 1024
        M = np.array([d1, d2])                   # 2x2 uv (pixels)
        E = np.array([e1, e2])                   # 2x3 metres
        try:
            J = np.linalg.solve(M, E)            # d(world)/d(pixel) 2x3
            s = np.linalg.svd(J, compute_uv=False)
            dens.append(1.0 / np.sqrt(max(s[0] * s[1], 1e-18)))
            stretch.append(s[0] / max(s[1], 1e-12)); wts.append(A3)
        except np.linalg.LinAlgError:
            degenerate += 1
        x0 = int(max(0, np.floor(min(a[0], b[0], c[0])))); x1 = int(min(R, np.ceil(max(a[0], b[0], c[0])) + 1))
        y0 = int(max(0, np.floor(min(a[1], b[1], c[1])))); y1 = int(min(R, np.ceil(max(a[1], b[1], c[1])) + 1))
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        w0 = ((b[0] - gx) * (c[1] - gy) - (b[1] - gy) * (c[0] - gx)) / area2
        w1 = ((c[0] - gx) * (a[1] - gy) - (c[1] - gy) * (a[0] - gx)) / area2
        w2 = 1 - w0 - w1
        eps = 1e-7
        ins = (w0 > eps) & (w1 > eps) & (w2 > eps)
        sub = (slice(y0, y1), slice(x0, x1))
        prev = owner[sub]
        clash = ins & (prev >= 0) & (prev != t)
        overlap[sub] |= clash
        owner[sub] = np.where(ins, t, prev)
        cover[sub] += ins.astype(np.uint16)
    covered = int((cover > 0).sum())
    ovp = int(overlap.sum())
    dens = np.array(dens); stretch = np.array(stretch); wts = np.array(wts)

    def wpct(x, q):
        o = np.argsort(x); c = np.cumsum(wts[o]) / wts.sum()
        return float(x[o][min(np.searchsorted(c, q), len(x) - 1)])
    return {
        "method": "strict-inside pixel-centre raster of every triangle at 2048x2048; a pixel claimed by 2 different triangles = overlap",
        "overlapping_pixels": ovp,
        "covered_pixels": covered,
        "overlap_fraction": round(ovp / max(covered, 1), 6),
        "result": "PASS" if ovp == 0 else "FAIL",
        "mirrored_triangles": int(mirrored),
        "degenerate_uv_triangles": int(degenerate),
        "texel_density_px_per_m_1024": {"min": round(float(dens.min()), 1), "p10": round(float(np.percentile(dens, 10)), 1),
                                        "median": round(float(np.median(dens)), 1), "p90": round(float(np.percentile(dens, 90)), 1),
                                        "max": round(float(dens.max()), 1)},
        "uv_stretch_ratio_area_weighted": {"median": round(wpct(stretch, 0.5), 3), "p95": round(wpct(stretch, 0.95), 3)},
        "texel_density_area_weighted_px_per_m_1024": {"p10": round(wpct(dens, 0.1), 1), "median": round(wpct(dens, 0.5), 1), "p90": round(wpct(dens, 0.9), 1)},
        "uv_stretch_ratio": {"median": round(float(np.median(stretch)), 3), "p95": round(float(np.percentile(stretch, 95)), 3),
                             "max": round(float(stretch.max()), 3)},
    }, IDX, P


manifest = {"project": "ZODIAC / SPILLWAY", "generator": "ADVANTAGE tools/assets (propgeo/proppaint/propkit)", "units": "metres",
            "convention": "Blender Z-up, origin at centre of ground footprint, front faces -Y; GLB exported Y-up (glTF)",
            "props": []}
validation = {"validator": "finish_assets.py", "files": []}

for pid, desc, use in PROPS:
    d = os.path.join(ROOT, pid)
    glb = os.path.join(d, f"{pid}.glb")
    data, magic, version, length, js, bin_len = read_glb(glb)
    ok_header = magic == b"glTF" and version == 2 and length == len(data)
    # trimesh reload
    tm = {"ok": False}
    try:
        sc = trimesh.load(glb, force="scene")
        geoms = list(sc.geometry.values())
        tm = {"ok": True, "geometries": len(geoms), "vertices": int(sum(len(g.vertices) for g in geoms)),
              "triangles": int(sum(len(g.faces) for g in geoms)),
              "has_uv": all(getattr(g.visual, "uv", None) is not None for g in geoms),
              "bounds_min": np.round(sc.bounds[0], 4).tolist(), "bounds_max": np.round(sc.bounds[1], 4).tolist()}
        ext = sc.bounds[1] - sc.bounds[0]
    except Exception as e:           # noqa
        tm = {"ok": False, "error": repr(e)}
        ext = np.zeros(3)
    attrs = set()
    tris = verts = 0
    for m in js["meshes"]:
        for prim in m["primitives"]:
            attrs |= set(prim["attributes"].keys())
            verts += js["accessors"][prim["attributes"]["POSITION"]]["count"]
            tris += js["accessors"][prim["indices"]]["count"] // 3
    mats = js.get("materials", [])
    mat0 = mats[0] if mats else {}
    pbr = mat0.get("pbrMetallicRoughness", {})
    tex_in_mat = {
        "baseColorTexture": "baseColorTexture" in pbr,
        "metallicRoughnessTexture": "metallicRoughnessTexture" in pbr,
        "normalTexture": "normalTexture" in mat0,
        "occlusionTexture": "occlusionTexture" in mat0,
    }
    mr_img = pbr.get("metallicRoughnessTexture", {}).get("index")
    occ_img = mat0.get("occlusionTexture", {}).get("index")
    uvs, IDX, P = uv_stats(js, data)
    # normals vs winding sanity on exported data
    nrm = None
    try:
        bc = bin_chunk(data)
        pos_i = js["meshes"][0]["primitives"][0]["attributes"]
        nrm = "NORMAL" in pos_i
    except Exception:
        pass
    tex_sizes = {}
    for k in ("albedo", "normal", "orm"):
        im = Image.open(os.path.join(d, "textures", f"{pid}_{k}.png"))
        tex_sizes[k] = list(im.size)
    # size in glTF axes: x width, y height, z depth
    dims = {"width_x_m": round(float(ext[0]), 3), "depth_y_m": round(float(ext[2]), 3), "height_z_m": round(float(ext[1]), 3)}
    validation["files"].append({
        "id": pid, "file": f"{pid}/{pid}.glb", "bytes": len(data),
        "header": {"magic": magic.decode("ascii", "replace"), "version": version, "declared_length": length, "actual_length": len(data),
                   "ok": bool(ok_header)},
        "trimesh_reload": tm,
        "attributes": sorted(attrs),
        "required_attributes_present": all(a in attrs for a in ("POSITION", "NORMAL", "TEXCOORD_0")),
        "meshes": len(js["meshes"]), "nodes": len(js["nodes"]),
        "materials": len(mats), "textures": len(js.get("textures", [])), "images": len(js.get("images", [])),
        "material_texture_slots": tex_in_mat,
        "occlusion_and_metallicRoughness_share_texture": (mr_img is not None and mr_img == occ_img),
        "double_sided": bool(mat0.get("doubleSided", False)),
        "extensions_used": js.get("extensionsUsed", []),
        "uv": uvs,
    })
    objs = [n["name"] for n in js["nodes"] if "mesh" in n]
    manifest["props"].append({
        "id": pid,
        "description": desc,
        "files": {"blend": f"{pid}/{pid}.blend", "glb": f"{pid}/{pid}.glb",
                  "textures": [f"{pid}/textures/{pid}_{k}.png" for k in ("albedo", "normal", "orm")],
                  "preview": f"{pid}/preview.png", "preview_detail": f"{pid}/preview_detail.png" if os.path.exists(os.path.join(d, "preview_detail.png")) else None,
                  "uv_layout": f"{pid}/uv_layout.png", "mesh_source": f"{pid}/mesh.json"},
        "dimensions_m": dims,
        "bounds_note": "from exported GLB bounds, glTF axes mapped back: width=x, depth=glTF z, height=glTF y",
        "triangles": tris, "vertices": verts, "objects": objs,
        "texture_sizes_px": tex_sizes,
        "texture_channels": {"albedo": "sRGB", "normal": "OpenGL tangent-space (+Y up)", "orm": "R=AO G=roughness B=metallic"},
        "uv_overlap_check": {"result": uvs["result"], "overlapping_pixels": uvs["overlapping_pixels"],
                             "overlap_fraction": uvs["overlap_fraction"]},
        "texel_density_px_per_m_1024": uvs["texel_density_area_weighted_px_per_m_1024"],
        "uv_stretch_ratio_area_weighted": uvs["uv_stretch_ratio_area_weighted"],
        "intended_use": use,
        "maturity": "reference asset",
    })

with open(os.path.join(ROOT, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
with open(os.path.join(ROOT, "validation.json"), "w") as f:
    json.dump(validation, f, indent=2)

# ------------------------------------------------------------- contact sheet
W, H = 640, 480; LAB = 54
sheet = Image.new("RGB", (W * 3, (H + LAB) * 2), (24, 26, 28))
dr = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 17)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 14)
for i, p in enumerate(manifest["props"]):
    x = (i % 3) * W; y = (i // 3) * (H + LAB)
    im = Image.open(os.path.join(ROOT, p["files"]["preview"])).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (x, y))
    dm = p["dimensions_m"]
    dr.text((x + 10, y + H + 6), p["id"], fill=(236, 232, 214), font=font)
    dr.text((x + 10, y + H + 29), f'{dm["width_x_m"]:.2f} x {dm["depth_y_m"]:.2f} x {dm["height_z_m"]:.2f} m   {p["triangles"]} tris   UV {p["uv_overlap_check"]["result"]}',
            fill=(170, 176, 170), font=small)
sheet.save(os.path.join(ROOT, "contact_sheet.png"), optimize=True)
print(json.dumps([{k: p[k] for k in ("id", "triangles", "vertices", "dimensions_m", "uv_overlap_check")} for p in manifest["props"]], indent=1))
for v in validation["files"]:
    print(v["id"], "header", v["header"]["ok"], "trimesh", v["trimesh_reload"]["ok"], "attrs", v["required_attributes_present"],
          "mats", v["materials"], "tex", v["textures"], "dbl", v["double_sided"], "occ=mr", v["occlusion_and_metallicRoughness_share_texture"],
          "mirrored", v["uv"]["mirrored_triangles"], "dens(area-w median)", v["uv"]["texel_density_area_weighted_px_per_m_1024"]["median"], "stretch95(area-w)", v["uv"]["uv_stretch_ratio_area_weighted"]["p95"])
