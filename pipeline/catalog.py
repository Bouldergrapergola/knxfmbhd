"""Generate WEAPON_CATALOG.json from produced assets (work/*/spec.json + reports) and the planned roster.
usage: python3 pipeline/catalog.py
"""
import json, os, glob, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(p)) if os.path.exists(p) else {}

PLANNED = [
    ("adv.wpn.sidearm.cvn17_pyxis", "Corvane CV-17 \"Pyxis\"", "sidearm", "cvn17", "corvane_polymer_systems", "A3 reference #2"),
    ("adv.wpn.rifle.grz74_lupus", "Gorizont GRZ-74 \"Lupus\"", "rifle", "grz74", "gorizont_works", "A3 reference #3 (wood, stamped steel)"),
    ("adv.wpn.compact.ash02_corvus", "Ashgrove ASH-02 \"Corvus\"", "compact_automatic", "ash02", "ashgrove_salvage", "A3 reference #4 (ZODIAC-native salvage)"),
    ("adv.wpn.shotgun.kmc12_ara", "Kestrel Mechanica KMC-12 \"Ara\"", "shotgun", "kmc12", "kestrel_mechanica", "A3 reference #5"),
    ("adv.wpn.bullpup.cvn30_vela", "Corvane CV-30 \"Vela\"", "bullpup", "cvn30", "corvane_polymer_systems", "A6"),
    ("adv.wpn.precision.kmc21_norma", "Kestrel Mechanica KMC-21 \"Norma\"", "precision_rifle", "kmc21", "kestrel_mechanica", "A6"),
    ("adv.wpn.support.grz90_taurus", "Gorizont GRZ-90 \"Taurus\"", "support", "grz90", "gorizont_works", "A6"),
    ("adv.wpn.sidearm.grz6_pictor", "Gorizont GRZ-6 \"Pictor\"", "sidearm", "grz6", "gorizont_works", "A6"),
]


def produced(short):
    spec = J(os.path.join(ROOT, "work", short, "spec.json"))
    ex = J(os.path.join(ROOT, "work", short, "exports.json"))
    icons = J(os.path.join(ROOT, "work", short, "icons.json"))
    val = J(os.path.join(ROOT, "reports", short, "validation.json"))
    gates = val.get("gates", [])
    vsum = {"automated_pass": sum(g["pass"] for g in gates), "automated_total": len(gates),
            "failed": [g["gate"] for g in gates if not g["pass"]], "report": f"reports/{short}/VALIDATION.md",
            "art_review": f"reports/{short}/ART_REVIEW.md"}
    man = J(os.path.join(ROOT, "assets", "textures", short, "texture_manifest.json"))
    st = spec["build_stats"]
    ts_info = spec["texture_sets"]

    def tex(ts):
        return {"size": ts_info[ts]["size"], "density_px_per_m": round(ts_info[ts]["density_px_per_m"]),
                "conditions": {c: v for c, v in man.get(ts, {}).items()}}

    base_objs = [o for o in ts_info[next(iter(spec["texsets"]))]["objects"]]
    recs = []
    glb = val.get("glb", {})
    base = {
        "id": spec["asset_id"], "display_name": spec["display_name"], "kind": "base_weapon", "category": spec["category"],
        "family": spec["family"], "manufacturer": spec["manufacturer"], "maturity": "A3-candidate",
        "source": {"definition": f"assets/defs/{short}.py", "blend": ex.get("blend")},
        "exports": {"base_glb": ex.get("base"), "configs": ex.get("configs"), "lod1": ex.get("lod1"), "anim_demo": ex.get("anim_demo")},
        "texture_sets": {ts: tex(ts) for ts in spec["texsets"]},
        "materials": ["M_" + ts for ts in spec["texsets"]], "library_surfaces": "library/materials.json",
        "anchors": spec["anchors"], "configs": spec["configs"], "default_config": spec["default_config"],
        "compatible_attachments": {slot: [a for a, v in spec["attachments"].items() if v["slot"] == slot]
                                   for slot in sorted({v["slot"] for v in spec["attachments"].values()})},
        "geometry": {"base_tris": sum(st[o]["tris"] for o in base_objs if o in st),
                     **{f"{k}_tris_glb": v["tris"] for k, v in glb.items() if k.startswith("cfg_") or k in ("base", "lod1")}},
        "icons": {k: v for k, v in icons.items() if k in ("base",) or k.startswith("cfg_")},
        "previews": sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "renders", short, "*.png"))),
        "validation": vsum,
        "known_limitations": [
            "UV atlas fill about 41% on body set (convex packing), so texture memory is not optimal",
            "LOD1 is automatic collapse-decimation; dropped-item LOD2 not produced yet",
            "Runtime compatibility unverified (see INTEGRATION_PENDING.md)"],
        "provenance": {"author": "ADVANTAGE ARMORY-001 (AI production session)", "created": str(datetime.date.today()),
                       "third_party_assets": "none; fonts Roboto Condensed (Apache-2.0) / DejaVu (free license) used for markings",
                       "generator": "pipeline/*.py + Blender 4.2.3 LTS"},
    }
    recs.append(base)
    for aid, a in spec["attachments"].items():
        ts = a["texset"]
        recs.append({
            "id": aid, "display_name": a["display_name"], "kind": "attachment", "slot": a["slot"], "parent_family": spec["family"],
            "manufacturer": "lumen_ostra" if a["slot"] == "optic" else spec["manufacturer"], "maturity": "A3-candidate",
            "source": {"definition": f"assets/defs/{short}.py", "blend": ex.get("blend"), "collection": "ATT_" + ts},
            "exports": {"glb": ex.get("attachments", {}).get(aid)},
            "texture_sets": {ts: tex(ts)}, "materials": ["M_" + ts] + (["M_glass_window", "M_reticle_ara"] if "ara" in ts else ["M_glass_lens"] if "norma" in ts else []),
            "mount": {"root": a["root"], "slot": a["slot"], "eye_point": a.get("eye")},
            "compatible_with": [spec["asset_id"]],
            "geometry": {"tris": sum(st[o]["tris"] for o in a["objects"] if o in st), "tris_glb": glb.get(aid, {}).get("tris")},
            "icon": icons.get(aid, {}), "validation": {"intersections": {k: v for k, v in J(os.path.join(ROOT, "reports", short, "validate_blend.json")).get("intersections", {}).items() if k.endswith(aid)}},
            "provenance": base["provenance"],
        })
    return recs


assets = []
for sp in sorted(glob.glob(os.path.join(ROOT, "work", "*", "spec.json"))):
    assets += produced(os.path.basename(os.path.dirname(sp)))
for pid, name, cat, fam, man, when in PLANNED:
    assets.append({"id": pid, "display_name": name, "kind": "base_weapon", "category": cat, "family": fam, "manufacturer": man,
                   "maturity": "planned", "planned_stage": when})
cat = {"catalog": "ARMORY-001", "namespace": "adv.*  (independent ADVANTAGE namespace, not a runtime id)", "version": 1,
       "generated": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z",
       "maturity_scale": "planned < A2 < A3-candidate (gates pass, art review open) < A3 (signed off) < A8 (integrated)",
       "coordinate_convention": "WEAPON_TECHNICAL_DESIGN.md#coordinate-conventions", "assets": assets}
json.dump(cat, open(os.path.join(ROOT, "WEAPON_CATALOG.json"), "w"), indent=1)
print("CATALOG", len(assets), "records")
