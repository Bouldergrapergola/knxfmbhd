# ARMORY-001 — Weapon Technical Design

## Coordinate conventions (verified in exports)
* **Blender master:** metres, **+Y = muzzle forward, +Z = up, +X = weapon right side**.
* **GLB** (exporter Y-up conversion): +Y up, **−Z forward (muzzle)**, +X right. Standard glTF.
* **Weapon origin `WPN_ROOT`:** on the bore line, above the front of the grip. This is the natural rotation pivot for
  first-person sway and inspection.
* **Attachment origin `ATT_<texset>`:** the attachment's mount point. Placing it means copying the anchor's world transform.

## Hierarchy
```
WPN_ROOT (empty, extras: zd_asset)
├─ upper, lower, handguard, barrel, top_rail, ... (mesh parts, single material M_<texset>)
├─ trigger / selector / release_button  (origins on visual pivots, animation-ready)
├─ ANC_optic | ANC_muzzle | ANC_grip | ANC_stock | ANC_mag   (empties, extras: zd_slot)
└─ HND_primary | HND_support                                 (hand placement references)
ATT_<texset> (empty, extras: zd_asset, zd_slot)
├─ attachment meshes
└─ EYE_<name> (optics only: eye point for aim-down-sight alignment)
```
Custom properties export as glTF `extras` (`export_extras=True`).

## Slots and compatibility (cosmetic only)
| Slot | Anchor | Compatibility key (provisional) |
|---|---|---|
| optic | `ANC_optic` (rail top centre) | `rail_top_v1`: any rail-mounted optic |
| muzzle | `ANC_muzzle` (barrel shoulder) | `muzzle_s` (KMC small-bore family) |
| grip | `ANC_grip` (lower, grip contact face) | `grip_kmc` |
| stock | `ANC_stock` (tube front face) | `tube_kmc` |
| magazine | `ANC_mag` (magwell ceiling) | `mag_kmc_std` |
These are visual fit families only. Gameplay compatibility is the main developer's decision.

## Surface library and materials
* `library/materials.json` is append-only. A surface's index is baked into the `zd_surface` face attribute,
  so editing the JSON and re-running texsynth re-finishes every asset that uses that surface.
* Per texture set: `M_<texset>` = Principled with BaseColor (sRGB), ORM (R AO, G roughness,
  B metallic, glTF-compatible packing) and Normal (tangent space, OpenGL +Y). Occlusion is wired through the
  `glTF Material Output` group so the exporter writes `occlusionTexture`.
* Untextured: `M_glass_window` and `M_glass_lens` (alpha blend), `M_reticle_ara` (emissive + alpha, uses
  KHR_materials_emissive_strength).

## Texel density and resolution policy
Target is 2,400 px/m for LOD0. After UV packing, the smallest power of two that reaches 92% of the
target is chosen, capped per texture set (body 2048, attachments 1024). The measured median density is
reported per set.

## Intentional UV overlap
None. All texture sets are uniquely unwrapped (overlap gate ≤ 0.2%), because wear and markings
are unique per location.

## Animation readiness
* Pivots: `trigger` (pivot at its top), `selector` (axis through its boss), `release_button`,
  magazine root (`ATT_att_mag_*` at the magwell ceiling), stock root (tube front).
* Action naming: `ANIM_<verb>[_<variant>]`, for example `ANIM_inspect` and `ANIM_mag_cycle`. 30 fps.
* Demo export: `assets/export/anim/<asset>__anim_demo.glb`. Two glTF animations show that the
  hierarchy animates cleanly. These are presentation motions, not gameplay logic.

## LODs
* LOD0 is the master mid-poly mesh.
* LOD1 is collapse-decimated to 35% on parts with more than 60 faces. It reuses LOD0 textures and is meant for third person and other players.
* LOD2 (dropped/world, ≤ 3k tris, 512 atlas) is planned. It needs a re-bake onto a merged atlas.

## File layout
See `WEAPON_PRODUCTION_PIPELINE.md` §Workspace.
