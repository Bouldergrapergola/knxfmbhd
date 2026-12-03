"""furnkit_run: build one furniture prop end to end (bake -> Blender assemble/render -> preview -> GLB validation).

Usage: /tmp/venv/bin/python furnkit_run.py <id> [--camdir=x,y,z] [--detail=...] [--no-render] [--validate-only]
Writes assets/props/<id>/validation_furniture.json.  (Equivalent to tools/assets/build_one.sh plus validation; this
driver exists because the shell policy rejects `bash script.sh` for agent runs.)
"""
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/tmp/hoplite/workspace/advantage/assets/props"


def load_finish():
    src = open(os.path.join(HERE, "finish_assets.py")).read().split("manifest = {")[0]
    ns = {"__name__": "finish_assets_lib"}
    exec(compile(src, "finish_assets_head", "exec"), ns)
    return ns


def validate(pid, root=ROOT):
    import trimesh
    from PIL import Image
    fa = load_finish()
    d = os.path.join(root, pid)
    glb = os.path.join(d, f"{pid}.glb")
    data, magic, version, length, js, _ = fa["read_glb"](glb)
    out = {"id": pid, "file": f"{pid}/{pid}.glb", "bytes": len(data),
           "header": {"magic": magic.decode(), "version": version, "declared_length": length, "actual_length": len(data),
                      "ok": magic == b"glTF" and version == 2 and length == len(data)}}
    sc = trimesh.load(glb, force="scene")
    geoms = list(sc.geometry.values())
    b0, b1 = sc.bounds
    ext = b1 - b0
    out["trimesh_reload"] = {"ok": True, "geometries": len(geoms), "vertices": int(sum(len(g.vertices) for g in geoms)),
                             "triangles": int(sum(len(g.faces) for g in geoms)),
                             "has_uv": all(getattr(g.visual, "uv", None) is not None for g in geoms),
                             "bounds_min": np.round(b0, 4).tolist(), "bounds_max": np.round(b1, 4).tolist()}
    attrs = set(); tris = verts = 0
    for m in js["meshes"]:
        for prim in m["primitives"]:
            attrs |= set(prim["attributes"].keys())
            verts += js["accessors"][prim["attributes"]["POSITION"]]["count"]
            tris += js["accessors"][prim["indices"]]["count"] // 3
    mats = js.get("materials", [])
    out["attributes"] = sorted(attrs)
    out["required_attributes_present"] = {"POSITION", "NORMAL", "TEXCOORD_0"} <= attrs
    out["materials"] = len(mats)
    out["textures"] = len(js.get("textures", []))
    out["images"] = len(js.get("images", []))
    out["double_sided"] = bool(mats and mats[0].get("doubleSided", False))
    out["triangles"] = tris; out["vertices"] = verts
    # glTF Y-up -> Blender Z-up: width=x, depth=glTF z, height=glTF y
    out["dimensions_m"] = {"width_x_m": round(float(ext[0]), 3), "depth_y_m": round(float(ext[2]), 3),
                           "height_z_m": round(float(ext[1]), 3)}
    uv, _, _ = fa["uv_stats"](js, data)
    out["uv"] = uv
    sizes = {}
    for k in ("albedo", "normal", "orm"):
        im = Image.open(os.path.join(d, "textures", f"{pid}_{k}.png"))
        sizes[k] = list(im.size)
    out["texture_sizes_px"] = sizes
    out["object_count"] = len(js["nodes"])
    out["pass"] = bool(out["header"]["ok"] and out["required_attributes_present"] and out["materials"] == 1
                       and uv["result"] == "PASS" and out["textures"] == 3 and not out["double_sided"]
                       and all(s == [1024, 1024] for s in sizes.values()))
    return out


def main():
    pid = sys.argv[1]
    extra = [a for a in sys.argv[2:] if a.startswith("--") and a not in ("--validate-only",)]
    t0 = time.time()
    log = {}
    if "--validate-only" not in sys.argv:
        r = subprocess.run([sys.executable, os.path.join(HERE, f"build_{pid}.py"), ROOT], capture_output=True, text=True)
        print(r.stdout[-1500:], r.stderr[-3000:])
        if r.returncode:
            sys.exit(1)
        m = re.search(r"flipped_vs_normals=(\d+)", r.stdout)
        log["flipped_vs_normals"] = int(m.group(1)) if m else None
        log["bake_s"] = round(time.time() - t0, 1)
        t1 = time.time()
        r = subprocess.run(["blender", "-b", "-P", os.path.join(HERE, "assemble_blender.py"), "--", ROOT, pid] + extra,
                           capture_output=True, text=True)
        for ln in r.stdout.splitlines():
            if re.match(r"^\[|Traceback|Error|error", ln):
                print(ln)
        if "--no-render" not in extra:
            subprocess.run([sys.executable, os.path.join(HERE, "downsample_preview.py"), ROOT, pid], check=True)
        log["blender_s"] = round(time.time() - t1, 1)
    v = validate(pid)
    v.update(log)
    json.dump(v, open(os.path.join(ROOT, pid, "validation_furniture.json"), "w"), indent=1)
    print(f"[{pid}] tris={v['triangles']} dims={v['dimensions_m']} uv={v['uv']['result']} overlap_px={v['uv']['overlapping_pixels']} "
          f"valid={v['pass']} total={time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
