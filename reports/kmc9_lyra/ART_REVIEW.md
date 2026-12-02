# Art review — adv.wpn.carbine.kmc9_lyra (Kestrel Mechanica KMC-9 "Lyra")

Reviewed against fresh Cycles renders in `renders/kmc9_lyra/` (contact, conditions and icon sheets).
Scores: Pass / Minor / Must-fix.

## Correction passes performed this session (evidence-driven)
| Pass | Observed in render | Fix |
|---|---|---|
| Clay 1 | Handguard rear open (hollow gap behind receiver). Receiver sides plain slabs. Bland magwell front. Scope mounted too high | Closed rear wall with barrel pass-through. Facet ledges on upper. Nine magwell serrations. Scope axis lowered 5.5 mm |
| Clay 1 | Scope mount empty (0 faces) | Overlapping boolean operands → sequential unions |
| Texture 1 | Lighting ≈8–10× overexposed (black anodizing read mid-grey) | Studio rig re-balanced against value targets |
| Texture 1 | Scratches formed dense swirl/contour lines | Sparser, axis-aligned, zone-weighted, reveal capped at 35% |
| Texture 1 | Stipple read as large blobs | Feature size ≈1 mm, sparse-dot threshold |
| Texture 1 | Magazine marking clipped by raised panel | Moved to clean area (`--meta-only` path) |
| Texture 2 | Edge wear nearly absent: AO-based convexity mask rejected half of edges next to adjacent parts | Convexity window widened, wide-probe edge weight raised |
| Final 1 | Scope print "LUMEN OSTRA LO-4" clipped by mount ring | Moved to objective bell, both sides |
| Final 1 | First-person: attachments did not follow the weapon (configs positioned but not parented to anchors), so the optic was missing in FP/ADS and attachments would not follow `ANIM_inspect` | `build_config` now parents attachment roots to anchors. Configs and animation GLBs re-exported |
| Final 1 | FP environment overexposed. Weapon framed too low/right | Sky and sun re-balanced, FP pose moved forward/up |
| Final 1 | ADS reticle invisible in the reopened master (generated image not reloaded from disk) | Reticle image switched to file source after save |
| Validation 1 | 1,350+ sub-10 µm sliver faces from booleans and bevels (mostly the magazine groove cuts) | Post-bevel sliver collapse in `zgeo.finish`. Library total dropped from 67.6k to 50.2k tris with no visible change |
| Validation 2 | Raked grip top penetrated the lower by up to about 5 mm. Muzzle socket narrower than the barrel shoulder chamfer | Grip top re-flattened after rake. Muzzle sockets widened to clear the shoulder |
| Final 2 | Reticle invisible in ADS (untextured quad had no UVs). Icons and side renders mis-framed (bounding box read stale matrices of just-parented attachments). Tall icons cropped | Planar UV for the reticle. View-layer update in `zscene.bbox`. Icon ortho scale covers the larger dimension. Verified in `fp_sim_ads.png` and `ICONS_SHEET.png` |

## Checklist (current state)
| # | Item | Score | Note |
|---|---|---|---|
| 1 | Silhouette | Pass | Long hex-cut handguard, faceted receiver, cheek-riser stock. Two configs clearly different in side icons |
| 2 | Proportions | Pass | Optic height, grip angle (16°) and magazine curve read as plausible. Stock tube exposure about 9 cm |
| 3 | Detail density | Minor | Upper receiver upper band and stock S1 flanks are still large flat areas at FP distance |
| 4 | Shading | Pass | Chamfer highlights clean. No faceting on lathe parts (32–40 segments) |
| 5 | Materials | Pass | Anodized / sand coat / nitride / polymer / rubber / glass separate in studio and daylight |
| 6 | Wear | Minor | Contact logic is right. Some faint swirl streaks remain on large anodized faces, and chips can read as a regular dotted line on long straight edges |
| 7 | Markings | Pass | Engraved KMC mark, model, serial and selector glyphs legible, not repeated. Scope label fixed |
| 8 | Close range | Minor | 2,400–3,600 px/m holds up. Body atlas fill only about 41%, so density could double at equal memory |
| 9 | Modularity | Minor | 10 attachments mount in both configs. Muzzle, optic, stock and mag pass the intersection gate. Grip front overlaps the trigger-guard post (hidden), fix queued |
| 10 | Icons | Pass | Uniform rig, transparent, cell-fitted |
| 11 | Conditions | Pass | Factory / field / worn / repaint are clearly different and keep their identity |
| 12 | Consistency | Pass | Values follow the art-direction ranges |

**Verdict:** A3-candidate. No visible must-fix items remain. Before full A3 sign-off, close the 2 open gate failures and the Minor items
(detail density pass on the receiver top band and stock flank, swirl-free roughness variation,
higher atlas fill).
