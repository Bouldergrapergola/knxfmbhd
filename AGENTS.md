# AGENTS.md — ARMORY-001 (ADVANTAGE weapon asset production for ZODIAC)

Read `CONTEXT.md` first, then `WEAPON_STATUS.md` and `WEAPON_HANDOFF.md` for the next task.

## Rules
* All content is fictional, **non-functional visual game art**. Model exterior appearance only: no
  internal mechanisms, real-world dimensions, manufacturing data or real brand marks.
* Do not claim ZODIAC runtime compatibility or integration until it is verified. Track unknowns in
  `INTEGRATION_PENDING.md`.
* Source of truth = `assets/defs/*.py` + `library/*.json` + `pipeline/*.py`. Never hand-edit exported
  GLBs or generated textures. Regenerate them.
* `library/materials.json` surface order is **append-only** (ids are baked into meshes).
* Every asset change ends with a fresh render review **and** `validate_glb.py`. Record real findings in
  `reports/<asset>/ART_REVIEW.md`. Numerical gates alone do not complete an asset.
* Label simulated first-person renders as simulations.
* Record decisions in `DECISIONS.md`. Keep the recovery docs short and current.

## Environment
Ubuntu 24.04, 2 vCPU / 8 GiB, no GPU. Blender 4.2.3 LTS at `/opt/blender-4.2.3-linux-x64`
(symlinked to `blender`). It is not preinstalled: see `TOOLCHAIN.md` to reinstall. System python3 needs
`numpy scipy pillow trimesh pygltflib`. Inline heredoc/python `-` scripts are blocked by the sandbox
policy, so write scripts to files.

## Commands
`./pipeline/run_asset.sh <asset> [--with-build] [--samples N]`. Stage details are in `WEAPON_PRODUCTION_PIPELINE.md`.
