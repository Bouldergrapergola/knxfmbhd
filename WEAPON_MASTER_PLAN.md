# ARMORY-001 — Weapon Master Plan

Owner: ADVANTAGE / ARMORY-001 · Project: ZODIAC · Status: A2 complete, A3 in progress (see `WEAPON_STATUS.md`)

All assets here are fictional, non-functional visual game art. ARMORY-001 delivers only the external
appearance of the weapons: geometry, materials, textures, presentation and cosmetic motion. There are no internal
mechanisms, real-world dimensions or manufacturing data. Gameplay, statistics and runtime integration
belong to the primary ZODIAC developer.

## 1. Artistic vision

The equipment should read like it belongs in a grounded extraction shooter from 2030: believable, worn
and handled. It should be manufacturer-driven and highly customizable, at the level of artistic ambition of Escape from Tarkov
but with its own fictional world. Minecraft is the delivery platform, not the visual ceiling, so the
masters are authored as dense mid-poly hard-surface models with physically based materials. Any blocky
runtime simplification happens downstream and stays reversible. Details live in `WEAPON_ART_DIRECTION.md`.

## 2. Production approaches considered

| Approach | Quality ceiling | Throughput | Reproducible | Verdict |
|---|---|---|---|---|
| A. Native Minecraft cuboid models (Blockbench JSON) | Low: no bevels, no PBR, the "pixel gun" look the brief rejects | High | Yes | Rejected as master format; possible downstream LOD only |
| B. Hand-modelled high-poly → low-poly bake (Substance-style) | Highest | Very low without interactive DCC/GPU tools | Poor | Not feasible headless; techniques borrowed |
| C. Photogrammetry / AI mesh generation | Uncontrolled topology, licensing risk | Medium | No | Rejected |
| D. **Script-authored mid-poly hard surface + mesh-map-driven procedural PBR** | High (mid-poly bevels and weighted normals are the AAA prop/weapon standard) | High once kits exist | Fully (source = code + library) | **Selected** |
| E. Geometry Nodes procedural kits | High | High | Yes, but node graphs are hard to diff and review headless | Kept for later kit pieces (rails, knurl rings) |

**Why D:** every asset is regenerated from a readable definition file (`assets/defs/<asset>.py`), a
shared geometry kit (`pipeline/zgeo.py`) and a shared material library (`library/*.json`). Corrections
propagate to the whole library. Wear and finish stay consistent because every texture comes from the same
layered material model. Everything runs on a CPU-only, 2-core headless box.

## 3. Asset family organisation

* **Manufacturers** each have a design language (see art direction). Initial roster:
  Kestrel Mechanica (KMC, faceted machined alloy, sand/black two-tone),
  Gorizont Works (GRZ, stamped steel, plum polymer, laminated wood),
  Corvane Polymer Systems (CVN, sculpted polymer sidearms and PDWs),
  Ashgrove Salvage (ASH, ZODIAC-native field-built weapons from scrap: tube, tape, wire),
  Lumen Ostra (optics and electronics), Halden Outfitters (soft goods, slings, covers).
* **Naming:** `<maker code>-<number> "<constellation>"`, for example KMC-9 "Lyra" or LO-1 "Ara". Constellations
  are the series theme that ties the arsenal to ZODIAC.
* **IDs:** `adv.wpn.<category>.<family>` for base weapons and `adv.att.<slot>.<id>` for cosmetic attachments. This is an independent ADVANTAGE
  namespace until runtime IDs are confirmed.

## 4. Long-term catalogue scope (provisional, quality-gated)

| Category | Target base models | Example silhouettes |
|---|---|---|
| Sidearm | 6–8 | polymer striker-style, steel slab-side, revolver-style, machine-pistol |
| Compact automatic | 5–7 | PDW, side-folding SMG, top-loading oddity |
| Carbine | 6–8 | KMC-9 Lyra (done), GRZ stamped carbine, short-stroke bullpup-adjacent |
| Rifle | 5–7 | battle-rifle-style, wood-furniture classic, modern piston-style |
| Bullpup | 3–4 | sculpted polymer, angular alloy |
| Shotgun | 4–5 | pump-style, box-fed, double-barrel salvage |
| Precision rifle | 4–6 | chassis-style, wood stock classic, anti-materiel-style |
| Support | 2–3 | belt-fed-style, drum-fed LMG |
| ZODIAC-native salvage | 4–6 | ASH field-built weapons, unique to the game world |
| **Total** | **40–55** | |

Attachments: 150–220 cosmetic pieces across optic, muzzle, grip, stock, magazine, handguard,
rail accessory, cover and charm/patch slots. Each base model ships with 3 to 6 slot-compatible variants.
Every texture set ships in 4 condition variants: factory, field, worn and repaint.

## 5. Initial production priorities

1. **Reference asset gate (A3).** Five visually distinct references that each stress the pipeline differently:
   * KMC-9 "Lyra" carbine with 10 attachments: modularity, two-tone coatings, optics, engraving. **Produced this session.**
   * CVN-17 "Pyxis" sidearm: small scale, polymer and steel contrast, slide serrations, inventory 2x1.
   * GRZ-74 "Lupus" rifle: wood, stamped steel, plum polymer. Exercises wood and fabric materials.
   * ASH-02 "Corvus" salvage SMG: welded tube, tape and wire. Tests ZODIAC identity and non-factory wear.
   * KMC-12 "Ara" pump shotgun: tube magazine silhouette, large shell-like volumes.
2. Fix the known pipeline gaps (§11) before mass production.
3. Expand attachments horizontally (optics and muzzles fit every rail and muzzle anchor).

## 6. Standards summary (full detail in technical design and quality standard)

* **Modelling:** profile extrusion, 3-view boolean intersection and lathe in an exact boolean solver.
  Angle-limited chamfers of 0.4–2.2 mm with 2–3 segments, hardened plus weighted normals,
  no interior mechanisms, invisible faces simplified.
* **Materials:** one PBR metal-rough material per texture set, with BaseColor (sRGB), ORM and Normal (OpenGL).
  Glass and emissive parts are separate untextured materials.
* **Texture workflow:** Cycles bakes mesh maps (surface ID, position, normal, AO, two edge-curvature
  widths). NumPy then synthesises a layered coat, undercoat and substrate in asset space. It is seamless,
  condition-parameterised and driven by handling zones. Decals and markings are projected in 3D, so they never repeat or clip.
* **Texel density:** 2,400 px/m target (about 2.4 px/mm) for first-person LOD0. Size is chosen automatically per
  texture set (256–2048).
* **Modularity:** anchors are `ANC_<slot>` empties on the weapon. Each attachment has an `ATT_<texset>` root whose origin
  is its mount point. Configurations are data (`configs` in the definition) and render or export without manual work.
* **Animation readiness:** named pivots (trigger, selector, release button, magazine root), the
  `ANIM_*` action naming convention, and a glTF animation demo export.
* **Export:** GLB (Y-up, metres, -Z forward after conversion) for base, attachments, configurations,
  LOD1 and animation. The editable `.blend` is the master.

## 7. Performance budgets (estimates until a runtime is benchmarked)

| Context | Tris (weapon + attachments) | Textures | Draw calls |
|---|---|---|---|
| First-person LOD0 | ≤ 60k (KMC-9 cfg_standard: 33,074 measured) | body 2048 + attachments 256–1024 | 1 per texture set + glass (≈7–8) |
| Third-person / other players LOD1 | ≤ 0.45 × LOD0 | same set, mip 1 | same; merge candidates noted |
| Dropped item / world LOD2 | ≤ 3k | 512 atlas | 1 (planned) |
| Inventory | pre-rendered PNG icons | — | — |

## 8. Dependencies and critical path

`zgeo kit` → `asset definition` → build (model + UV) → bake → texsynth → assemble/export → render →
validate → art review → catalogue/package. The UV pack stage is the slowest step (about 5 min per asset), so the
definition-only path (`--meta-only`) exists for marking and zone changes. The critical external
dependency is the runtime format answers in `INTEGRATION_PENDING.md`. They gate A8, not A3–A7.

Relative effort per new base weapon once the kit is mature: definition authoring 60%, art review
and correction passes 25%, automation runtime 15% (about 25 min of CPU time).

## 9. Milestones (each must end with verifiable deliverables)

| Stage | Deliverable / exit criterion | Status |
|---|---|---|
| A0 Feasibility | Blender 4.2 headless, Cycles CPU, GLB, NumPy, Pillow, trimesh verified | ✅ |
| A1 Plan and direction | This plan, art direction, quality standard, provisional catalogue | ✅ |
| A2 Verified workflow | One asset through every stage with validation report and renders | ✅ KMC-9 |
| A3 Reference collection | 5 references pass `WEAPON_QUALITY_STANDARD.md` plus an art-review sign-off | 1/5 |
| A4 Cosmetic framework | Cross-weapon attachment compatibility matrix, intersection gate on every config | partial (per-weapon) |
| A5 Validated toolkit | One-command rebuild of the whole library, catalogue generation, packaging | partial |
| A6 Initial library | 12 base models plus 40 attachments at A3 quality | — |
| A7 Expanded library | 30+ base models, 120+ attachments, contact-sheet consistency review | — |
| A8 Integration candidate | Runtime-specific exports produced and verified in ZODIAC | blocked on integration answers |

## 10. Validation and acceptance

Automated gates (UV overlap, out-of-range UVs, stretch, density uniformity, mesh integrity, texture budgets,
anchor presence, attachment/base intersections, GLB load, LOD ratio, animation export) run on
every asset. **They are necessary but not sufficient:** every asset also needs a written art review
of fresh renders (studio, close-ups, simulated first-person, condition sheet, icons) with the issues
found and the fixes applied. See `WEAPON_QUALITY_STANDARD.md`.

## 11. Technical risks and known gaps

| Risk | Impact | Mitigation |
|---|---|---|
| Unknown runtime (format, PBR support, animation) | Rework of exports | Masters stay format-neutral; LOD and simplified-texture paths prepared, not committed |
| Minecraft renderers may lack PBR, normal maps or alpha blend | Flat look | BaseColor contains readable wear on its own; a baked-lighting variant is possible (planned) |
| UV pack efficiency (KMC-9 body uses about 41% of the atlas) | Wasted texture memory | Concave packing / per-part scale tuning before A6 |
| Smart-projection seams on curved parts | Small normal-map seams | Seam-aware normal synthesis; validated by stretch gate |
| Procedural wear repetition across assets | "Same-y" library | Per-asset zones and seeds, condition presets, manual zone authoring |
| Headless CPU render time (about 40–60 s per 1080p frame) | Review cadence | Low-sample review passes; final passes in background |
