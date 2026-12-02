# ARMORY-001 — Production Pipeline

## Workspace
```
assets/defs/<asset>.py        editable source: geometry definition, anchors, decals, wear zones, configs
assets/blend/<asset>.blend    editable master (materials, anchors, configs as collections, ANIM_* actions)
assets/export/glb/            base, configs; att/ = one GLB per attachment
assets/export/lod/            LOD1 GLBs        assets/export/anim/  animation demo GLBs
assets/textures/<asset>/<texset>/<condition>/T_<texset>_<cond>_{BaseColor,ORM,Normal}.png
assets/textures/<asset>/shared/  reticles and other shared images
assets/icons/<asset>/         transparent inventory PNGs
library/materials.json        surface library (append-only ids)    library/conditions.json  condition presets
pipeline/                     all tools (see below)
renders/<asset>/              studio, close-up, simulated FP, condition, contact sheets
reports/<asset>/              VALIDATION.md, validation.json, validate_blend.json, ART_REVIEW.md
reference/                    reference library (links + principles; no third-party assets)
work/                         intermediates, git-ignored (build.blend, baked mesh maps .npz)
delivery/                     zip packages, git-ignored
```

## Stages
| # | Command | Output | Typical time (2 vCPU) |
|---|---|---|---|
| 1 | `blender -b --factory-startup -P pipeline/build.py -- <asset>` | work/<a>/model.blend, build.blend, spec.json | about 3 s model + about 5 min UV pack |
| 1b | `... build.py -- <asset> --meta-only` | refresh decals, zones, configs only | about 5 s |
| 1c | `blender -b work/<a>/model.blend -P pipeline/build.py -- <asset> --uv-only` | re-run UV stage | about 5 min |
| 2 | `blender -b work/<a>/build.blend -P pipeline/bake.py -- <asset> [texset]` | work/<a>/maps/*.npz | about 2.5 min |
| 3 | `python3 pipeline/texsynth.py <asset> [--conditions ..] [--texsets ..]` | textures × 4 conditions | about 1.5 min |
| 4 | `blender -b work/<a>/build.blend -P pipeline/assemble.py -- <asset> [condition]` | master .blend + GLBs + LOD1 + anim | about 5 s |
| 5 | `blender -b assets/blend/<a>.blend -P pipeline/render.py -- <asset> [jobs] --samples N` | renders + icons | about 20 min at 40 spp |
| 6 | `blender -b assets/blend/<a>.blend -P pipeline/validate_blend.py -- <asset>` then `python3 pipeline/validate_glb.py <asset>` | reports/<a>/VALIDATION.md | about 1 min |
| 7 | `python3 pipeline/contact_sheet.py <asset>` | CONTACT_SHEET, CONDITIONS_SHEET, ICONS_SHEET | seconds |
| 8 | `python3 pipeline/catalog.py` | WEAPON_CATALOG.json | seconds |
| all | `./pipeline/run_asset.sh <asset> [--with-build] [--samples N]` | stages 2(opt)–7 | |

Quick clay geometry review: `blender -b work/<a>/build.blend -P pipeline/review_clay.py -- <asset> work/review/x 16`.

## Adding a new base weapon
1. Copy the structure of `assets/defs/kmc9_lyra.py`: `build(S)` returns metadata, parts are tagged with
   `S.tag(obj, texset, part)` and `S.surface(...)` assigns library surfaces.
2. Build, then run the clay review. Iterate on silhouette **before** texturing.
3. Author handling `zones` and `decals` (3D-projected, so they need no UV work), then `--meta-only` and texsynth.
4. Run the full pipeline, write `reports/<asset>/ARTISTIC_REVIEW` notes, fix issues, re-run.
5. Add the asset to the catalogue with `pipeline/catalog.py`, then package.

## Key techniques
* **Mid-poly hard surface:** booleans are applied immediately, then `finish()` adds an angle-limited bevel (harden
  normals) plus weighted normals. No baking from high-poly is needed. The chamfers *are* the highlights.
* **Mesh-map procedural texturing:** surface ID, part, position, normal, AO and two bevel-probe
  curvature maps are baked once. All texture detail is computed in asset space, so it is seamless,
  scale-consistent and re-finishable for any condition in seconds.
* **3D-projected decals:** markings are rendered with Pillow and projected along an authored
  normal with depth and facing limits. They never repeat and never clip across UV islands.
* **Seam-aware normal synthesis:** height gradients use only neighbours that are continuous in 3D
  (position check), so island borders don't produce seams.
* **Headless UV operators:** `smart_project` needs a 3D-view context. `zgeo.uv_unwrap` borrows the
  startup window's VIEW_3D area through `temp_override`.

## Gotchas
* Exact booleans must not get self-overlapping operands. Union overlapping pieces one at a time
  (this was the cause of an empty scope mount).
* Python's `hash()` is randomised per process. Use `zlib.crc32` for seeds.
* Watch NumPy broadcasting in texsynth (`(M,1)*(M,)` allocates M² and was an OOM).
* Inline heredoc scripts are blocked in this sandbox. Write scripts to files.
