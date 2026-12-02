# World Test Plan

| ID | Test | Procedure | Pass | State |
|---|---|---|---|---|
| T1 | Encoder smoke test | `tools/pipeline_smoketest.py` then `mc_server.py verify` with its probes and template | all probes pass; template places | passed |
| T2 | Offline read-back | `validate.compare_regions` with nbtlib decoder | 0 mismatches | passed (runs inside T1/T3) |
| T3 | Full-world server load | pipeline step 3 with `--load-all` | probes pass, 0 mismatches, all chunks lit, only offline-mode warnings | passed on 1.21.1 |
| T4 | Water containment | build report `unsupported_water_blocks` | 0 | passed |
| T5 | Gameplay metadata | build report `gameplay_validation.ok` | true | passed |
| T6 | Reproducibility | two clean builds, compare sha256 of region files | identical | see `validation/reproducibility.json` |
| T7 | Structure templates | `validate.check_structure`; `/place template` in server | sizes and palette consistent; placement succeeds | smoke hut placed; slice templates structure-checked only |
| T8 | Schematics | `validate.check_schem`; load in WorldEdit | entry count matches | structure-checked only; WorldEdit not run |
| T9 | Props | `assets/props/validation.json` (GLB header, trimesh reload, attributes) | all ok | see file |
| T10 | Visual review | eye-level and overview renders reviewed against the quality standard | defects logged | done for blockout; slice gate not attempted |
| T11 | Reachability | flood-fill walk graph from every spawn to every extract and every floor | all reachable | not implemented |
| T12 | Sightlines / landmark visibility | viewshed on heightmap | per criteria | not implemented |
| T13 | Traversal timing | scripted path lengths x movement speed | within raid design | not implemented |
| T14 | Newer versions | repeat T3 on the newest release (needs Java 25) | same as T3 | not run |
| T15 | Client-side | join with a real client, screenshots, frame rate | n/a | impossible here (no client, no GPU) |
| T16 | ZODIAC runtime | load in the main project | n/a | main developer |

Evidence files live in `maps/spillway/out/validation/` and are copied into each delivery archive.
A test counts as passed only for the build whose report sits next to it.
