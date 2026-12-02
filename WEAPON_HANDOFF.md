# WEAPON_HANDOFF — resume here

## State at end of session 1 (2026-12-02)
* Pipeline A0–A2 complete and validated end to end on **KMC-9 "Lyra"** + 10 attachments (A3-candidate).
* Everything is reproducible from `assets/defs/kmc9_lyra.py` + `library/` + `pipeline/`.
* Deliverables: `assets/blend/kmc9_lyra.blend`, `assets/export/**`, `assets/textures/kmc9_lyra/**`,
  `assets/icons/kmc9_lyra/`, `renders/kmc9_lyra/`, `reports/kmc9_lyra/`, `WEAPON_CATALOG.json`,
  delivery zip `delivery/ARMORY-001_batch01_kmc9_lyra.zip` (git-ignored; rebuild with `python3 pipeline/package.py kmc9_lyra`).

## Environment restore (fresh sandbox)
See `TOOLCHAIN.md`: install the Blender 4.2.3 tarball, pip packages and fonts, then
`./pipeline/run_asset.sh kmc9_lyra --with-build` (about 40 min) regenerates all outputs.

## Next executable task (in order)
0. **Close the 3 failing gates** (`reports/kmc9_lyra/VALIDATION.md`): set `ANC_grip` to
   `(0, -0.0705, -0.047)` in `assets/defs/kmc9_lyra.py` (or trim the trigger-guard rear post). For the body
   UV overlap, write the `cnt > 1` raster from `validate_blend.py` to a PNG to locate the
   overlapping islands, then fix them. Re-run `./pipeline/run_asset.sh kmc9_lyra --with-build`.
1. **KMC-9 minor items from `reports/kmc9_lyra/ART_REVIEW.md`:**
   a. Replace `n_mid2` roughness variation with a lower-contrast, two-scale blend to remove the faint
      swirl streaks on large anodized faces (texsynth.py, "rough =" line). Add a short-segment scratch
      generator instead of ridged noise.
   b. Break the regular dotted edge-chip pattern by modulating chip threshold with `n_mid` along edges.
   c. Raise atlas fill (body set about 41%): try `shape_method="CONCAVE"` only for the body set, or
      `margin=0.003` and island scale normalisation. Re-measure texel density.
   d. Detail pass: stock S1 flank and upper receiver top band (relief lines / pocket).
2. **A3 reference #2: CVN-17 "Pyxis" sidearm.** Create `assets/defs/cvn17_pyxis.py` using the KMC-9
   file as a template (slide + frame + mag + 2 attachments: compact optic, light). Grip cells 2x1,
   new surfaces only if needed (append to `materials.json`).
3. Then GRZ-74 (adds `wood_walnut`, `steel_stamped_enamel`, `polymer_plum` surfaces), ASH-02, KMC-12.

## Open questions
All runtime questions are in `INTEGRATION_PENDING.md`. Do not block on them.
