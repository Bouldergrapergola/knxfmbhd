"""Build a delivery ZIP for one asset batch.
usage: python3 pipeline/package.py <asset> [--condition field] [--max-mb 48]
Core package (fits chat delivery limits): master .blend, default-condition textures, base/attachment/default-config
GLBs, LOD1, icons, review sheets, reports, catalogue, docs, definitions, library and pipeline sources.
Full-resolution renders, other condition textures and remaining GLBs live in the repository (paths in MANIFEST.json).
"""
import os, sys, json, zipfile, glob, hashlib, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
short = sys.argv[1]
cond = sys.argv[sys.argv.index("--condition") + 1] if "--condition" in sys.argv else "field"
maxmb = float(sys.argv[sys.argv.index("--max-mb") + 1]) if "--max-mb" in sys.argv else 48
ex = json.load(open(os.path.join(ROOT, "work", short, "exports.json")))
spec = json.load(open(os.path.join(ROOT, "work", short, "spec.json")))

files = []
add = lambda pats: [files.append(p) for pat in pats for p in sorted(glob.glob(os.path.join(ROOT, pat), recursive=True)) if os.path.isfile(p)]
add(["*.md", "WEAPON_CATALOG.json", "reference/*.md", "library/*.json", "pipeline/*.py", "pipeline/*.sh", f"assets/defs/{short}.py",
     f"reports/{short}/*", f"assets/icons/{short}/*.png", f"renders/{short}/*_SHEET.png",
     f"assets/textures/{short}/*/{cond}/*.png", f"assets/textures/{short}/shared/*.png", f"assets/textures/{short}/texture_manifest.json"])
for k in ("blend", "base", "lod1"):
    files.append(os.path.join(ROOT, ex[k]))
files.append(os.path.join(ROOT, ex["configs"][spec["default_config"]]))
files += [os.path.join(ROOT, p) for p in ex["attachments"].values()]
files += [os.path.join(ROOT, "renders", short, f) for f in ("studio_34_cfg_standard.png", "fp_sim_ready_captioned.png", "fp_sim_ads_captioned.png")]
files = list(dict.fromkeys(f for f in files if os.path.exists(f)))

os.makedirs(os.path.join(ROOT, "delivery"), exist_ok=True)
zp = os.path.join(ROOT, "delivery", f"ARMORY-001_batch01_{short}.zip")
manifest = {"package": os.path.basename(zp), "asset": spec["asset_id"], "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "default_condition": cond, "note": "Blend references textures relatively: keep the folder structure. Other conditions under assets/textures/<asset>/<texset>/<condition>/ in the repository.",
            "files": {}}
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for f in files:
        rel = os.path.relpath(f, ROOT)
        z.write(f, rel)
        manifest["files"][rel] = {"bytes": os.path.getsize(f), "sha256": hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]}
    z.writestr("MANIFEST.json", json.dumps(manifest, indent=1))
mb = os.path.getsize(zp) / 1e6
print("PACKAGE", os.path.relpath(zp, ROOT), f"{mb:.1f} MB", len(files), "files", "OK" if mb <= maxmb else "OVER LIMIT")
