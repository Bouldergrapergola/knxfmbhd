# WEAPON_STATUS — 2026-12-02 (end of session 1)

**Maturity: A2 complete · A3 1/5 (KMC-9 "Lyra" = A3-candidate).** Nothing is integrated or runtime-verified.

## Produced assets
| Asset | Kind | Tris (GLB) | Textures | State |
|---|---|---|---|---|
| adv.wpn.carbine.kmc9_lyra (base) | base weapon | 22,292 | 2048 set ×4 conditions | A3-candidate |
| cfg_standard (LO-1 Ara, tri-comp, G1, S1, P30) | configuration | 33,074 (8 materials, 30 meshes) | — | exported |
| cfg_recon (LO-4 Norma, prong, G2, S2 Lupus, S30 OD) | configuration | 39,264 | — | exported |
| LOD1 of cfg_standard | LOD | 11,604 (0.35×) | shared | exported |
| 10 attachments (2 optics, 2 muzzles, 2 grips, 2 stocks, 2 mags) | cosmetic | 1.4k–8.1k each | 256–1024 ×4 conditions | A3-candidate |
| Animation demo (`ANIM_inspect`, `ANIM_mag_cycle`) | glTF anim | — | — | exported |

## Measured quality
* Automated gates: **87/90 pass** (`reports/kmc9_lyra/VALIDATION.md`). Open failures:
  1. Body atlas UV overlap 0.45% of used texels (gate 0.2%). Source not yet localised.
  2. G1/G2 grip fronts overlap the trigger-guard rear post by a few mm (22/14 tri pairs). Fix: move
     `ANC_grip` about 4 mm aft or trim the post.
* Texel density medians are 2,277–3,600 px/m (target 2,400) with 0% of area outside ±35%. Stretch p95 is ≤ 1.33.
* Art review: `reports/kmc9_lyra/ART_REVIEW.md`. 10 correction passes were applied. 3 Minor items are open.
* Timing (2 vCPU): model 3 s, UV 5 min, bake 2.5 min, textures 1.5 min (11 sets × 4 conditions),
  40 spp renders 40–100 s each.

## Active stage
A3: reference collection (next reference: CVN-17 "Pyxis" sidearm). See `WEAPON_HANDOFF.md`.
