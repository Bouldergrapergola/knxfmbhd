# DECISIONS

| # | Date | Decision | Why | Revisit if |
|---|---|---|---|---|
| D1 | 2026-12-02 | Blender 4.2.3 LTS official tarball (not apt 4.0.2) | LTS, current glTF exporter, bundled OIDN | runtime needs another exporter |
| D2 | 2026-12-02 | Script-authored mid-poly hard surface as the master method | Highest quality reachable headless. Fully reproducible and library-wide fixable | an interactive DCC/GPU workstation becomes available |
| D3 | 2026-12-02 | Texturing = baked mesh maps + NumPy layered synthesis in asset space | Seamless, consistent scale, condition variants in seconds, no Substance | quality plateaus. Add hand-painted masks |
| D4 | 2026-12-02 | Markings via 3D-projected decals | Fixes the crate-test failure (repeating or clipped labels on projected UVs) | — |
| D5 | 2026-12-02 | Unique UVs, no intentional overlap | Wear and markings are location-unique | texture memory becomes critical (then mirror symmetric parts) |
| D6 | 2026-12-02 | Texel target 2,400 px/m with auto power-of-two sizing | ≈2.4 px/mm holds up at 25–60 cm FP distance on 1080p | runtime limits textures |
| D7 | 2026-12-02 | +Y forward / +Z up in Blender, origin on bore line above grip | Clean glTF −Z forward. A sensible sway/inspect pivot | FP rig requires another pivot |
| D8 | 2026-12-02 | Attachments are separate GLBs + texture sets, configs are data | Mix-and-match without re-export. Matches Tarkov-style modding | draw-call budget forces atlasing |
| D9 | 2026-12-02 | Smart UV project (52°) + convex pack | Concave pack was 2–3× slower. Convex is acceptable for A2 | atlas fill must improve (open: ~41% body fill) |
| D10 | 2026-12-02 | First reference asset: KMC-9 "Lyra" carbine + 10 attachments | Carbine stresses modularity, optics, two-tone finishes and markings at once | — |
| D11 | 2026-12-02 | Lighting rig values tuned against rendered evidence (first pass was about 8× overexposed) | Value ranges must match art direction | — |
