#!/usr/bin/env python3
"""Export standard structure pieces, check reproducibility and assemble the delivery archive.

  package.py prepare          # structures + schematics + reproducibility + template probes
  package.py zip [STAGE]      # dist/ZODIAC_WORLD-001_SPILLWAY_<STAGE>.zip
"""
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from zworld import World, export, validate  # noqa: E402

OUT = ROOT / "maps" / "spillway" / "out"
VAL = OUT / "validation"
SLICES = {
    "spillway_powerhouse": (312, 58, 198, 348, 86, 262),
    "spillway_dam_centre": (258, 58, 254, 322, 140, 306),
    "spillway_drowned_church": (136, 84, 170, 154, 124, 206),
    "spillway_house_of_culture": (590, 68, 150, 646, 96, 190),
    "spillway_apartment_block_3": (646, 66, 218, 700, 96, 240),
}
PLACE_AT = (80, 100, 0)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def prepare():
    VAL.mkdir(parents=True, exist_ok=True)
    sdir = OUT / "structures"
    sdir.mkdir(exist_ok=True)
    w = World.load(OUT / "world.npz")
    rep = {}
    for name, box in SLICES.items():
        a = export.write_structure(w, box, str(sdir / f"{name}.nbt"))
        b = export.write_schem(w, box, str(sdir / f"{name}.schem"))
        rep[name] = {"box": box, "nbt": validate.check_structure(str(sdir / f"{name}.nbt")),
                     "schem": validate.check_schem(str(sdir / f"{name}.schem")),
                     "nbt_bytes": (sdir / f"{name}.nbt").stat().st_size,
                     "schem_bytes": (sdir / f"{name}.schem").stat().st_size, "write": [a, b]}
        print(name, rep[name]["nbt"]["size"], rep[name]["nbt"]["ok"], rep[name]["schem"]["ok"])
    (VAL / "structures_check.json").write_text(json.dumps(rep, indent=1))
    # probes for placing the powerhouse template (65 blocks long: beyond the 48 structure-block limit)
    box = SLICES["spillway_powerhouse"]
    sub = w.b[box[0]:box[3] + 1, box[2]:box[5] + 1, box[1] - w.y0:box[4] - w.y0 + 1]
    rng = np.random.default_rng(3)
    xs, zs, ys = np.nonzero(sub)
    probes = []
    for k in rng.choice(len(xs), 120, replace=False):
        probes.append({"x": PLACE_AT[0] + int(xs[k]), "y": PLACE_AT[1] + int(ys[k]), "z": PLACE_AT[2] + int(zs[k]),
                       "state": w.palette[sub[xs[k], zs[k], ys[k]]], "via": "template"})
    spec = {"forceload": [[PLACE_AT[0], PLACE_AT[2], PLACE_AT[0] + box[3] - box[0], PLACE_AT[2] + box[5] - box[2]]],
            "place": [{"template": "zodiac:spillway_powerhouse", "x": PLACE_AT[0], "y": PLACE_AT[1], "z": PLACE_AT[2]}],
            "probes": probes}
    (VAL / "template_probes.json").write_text(json.dumps(spec))
    # reproducibility: clean second build, compare hashes
    tmp = Path("/tmp/zodiac_repro")
    shutil.rmtree(tmp, ignore_errors=True)
    subprocess.run([sys.executable, str(ROOT / "maps/spillway/build/build.py"), "--out", str(tmp)],
                   check=True, capture_output=True)
    files = ["world/region/r.0.0.mca", "world/region/r.1.0.mca", "data/masterplan.json", "data/gameplay.json"]
    cmp = {f: {"a": sha(OUT / f), "b": sha(tmp / f)} for f in files}
    for v in cmp.values():
        v["identical"] = v["a"] == v["b"]
    res = {"identical": all(v["identical"] for v in cmp.values()), "files": cmp}
    (VAL / "reproducibility.json").write_text(json.dumps(res, indent=1))
    print("reproducible:", res["identical"])


def zip_(stage):
    name = f"ZODIAC_WORLD-001_SPILLWAY_{stage}"
    stg = ROOT / "dist" / name
    shutil.rmtree(stg, ignore_errors=True)
    stg.mkdir(parents=True)

    def cp(src, dst, pats=("*",)):
        src, dst = Path(src), stg / dst
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
            return
        for pat in pats:
            for f in src.rglob(pat):
                if f.is_file() and "__pycache__" not in f.parts and ".cache" not in f.parts:
                    t = dst / f.relative_to(src)
                    t.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(f, t)
    cp(ROOT / "HANDOFF.md", "README.md")
    for f in list(ROOT.glob("*.md")) + [ROOT.parent / "AGENTS.md"]:
        cp(f, f"docs/{f.name}")
    cp(ROOT / "research", "docs/research")
    cp(OUT / "world", "world/spillway_1.21.1_source_build")
    for r in ("r.0.0.mca", "r.1.0.mca"):
        p = Path("/tmp/spillway_relit_region") / r
        if p.exists():
            cp(p, f"world/spillway_1.21.1_relit_by_server/region/{r}")
    if (OUT / "world" / "level.dat").exists():
        cp(OUT / "world" / "level.dat", "world/spillway_1.21.1_relit_by_server/level.dat")
    cp(OUT / "structures", "structures")
    cp(OUT / "data", "data")
    cp(ROOT / "maps/spillway/data", "data")
    cp(OUT / "maps", "previews/maps")
    cp(OUT / "renders", "previews/renders", ("*.png",))
    cp(OUT / "validation", "validation")
    cp(OUT / "build_report.json", "validation/build_report.json")
    for f in ("offline_report.json", "server_report.json"):
        if Path("/tmp/zodiac_smoke", f).exists():
            cp(Path("/tmp/zodiac_smoke") / f, f"validation/pipeline_smoketest_{f}")
    cp(ROOT / "assets", "assets", ("*.json", "preview.png", "contact_sheet.png"))  # binaries ship in the props archive
    cp(ROOT / "toolkit", "source/toolkit", ("*.py",))
    cp(ROOT / "tools", "source/tools", ("*.py", "*.sh"))
    cp(ROOT / "maps/spillway/build", "source/maps/spillway/build", ("*.py",))
    cp(ROOT.parent / ".hoplite" / "setup.sh", "source/setup.sh")
    manifest = {str(f.relative_to(stg)): {"bytes": f.stat().st_size, "sha256": sha(f)}
                for f in sorted(stg.rglob("*")) if f.is_file()}
    (stg / "MANIFEST.json").write_text(json.dumps(manifest, indent=0))
    zpath = ROOT / "dist" / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(stg.rglob("*")):
            if f.is_file():
                z.write(f, f"{name}/{f.relative_to(stg)}")
    with zipfile.ZipFile(zpath) as z:
        bad = z.testzip()
    print(zpath, zpath.stat().st_size, "bytes,", len(manifest), "files, zip test:", "ok" if bad is None else bad)


def zip_props(tag):
    """Second archive: prop binaries (kept separate to stay under the 50 MB upload limit)."""
    zpath = ROOT / "dist" / f"ZODIAC_ADVANTAGE_PROPS_{tag}.zip"
    zpath.parent.mkdir(exist_ok=True)
    n = 0
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        base = ROOT / "assets" / "props"
        for pat in ("*/*.glb", "*/*.blend", "*/preview.png", "manifest.json", "validation.json", "contact_sheet.png"):
            for f in sorted(base.glob(pat)):
                z.write(f, f"ZODIAC_ADVANTAGE_PROPS_{tag}/props/{f.relative_to(base)}")
                n += 1
        for f in sorted((ROOT / "tools" / "assets").glob("*")):
            if f.is_file():
                z.write(f, f"ZODIAC_ADVANTAGE_PROPS_{tag}/source/tools/assets/{f.name}")
                n += 1
    with zipfile.ZipFile(zpath) as z:
        bad = z.testzip()
    print(zpath, zpath.stat().st_size, "bytes,", n, "files, zip test:", "ok" if bad is None else bad)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "zip-props":
        zip_props(sys.argv[2] if len(sys.argv) > 2 else "SPILLWAY_SET01")
    else:
        zip_(sys.argv[2] if len(sys.argv) > 2 else "M3")
