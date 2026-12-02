# ADVANTAGE — compact context

**Who:** ADVANTAGE is the independent world/content division of ZODIAC, an extraction shooter built
on Minecraft (Java) technology with the environmental ambition of Escape from Tarkov. The game code
is written elsewhere by another developer; this repository only produces worlds, assets, tools
and metadata for hand-off.

**What exists:** WORLD-001 **SPILLWAY** — the Varda hydroelectric dam, its drained reservoir with a
drowned village, and the company town below. 896 x 512 blocks, Java 1.21.1, vanilla blocks. The
whole map is generated from `maps/spillway/build/` in about 6 seconds and has been load-tested in
the official 1.21.1 server with zero block mismatches.

**Stage:** M0-M2 complete, M3 (spatial blockout) essentially complete, M4 (vertical slice) started
with a first pass of the powerhouse. Nothing is production quality yet. See `WORLD_STATUS.md`.

**Next task:** M4 vertical slice of the powerhouse and dam toe (exact steps in `WORLD_STATUS.md`).

**Blocked on the main developer:** target Minecraft version and mod loader, how original meshes
can be shown in the game, the gameplay data schema.

## Document index
| File | Read it for |
|---|---|
| `../AGENTS.md` | rules and environment quirks |
| `WORLD_STATUS.md` | what is real today, defects, next executable task |
| `WORLD_MASTER_PLAN.md` | concept comparison, milestones, risks |
| `WORLD_DESIGN.md` | setting, history, districts, landmarks |
| `LEVEL_DESIGN.md` | routes, spawns, extracts, risk/reward, interior rules |
| `WORLD_ART_DIRECTION.md` | proportions, material language, anti-patterns |
| `WORLD_TECHNICAL_DESIGN.md` | formats, toolkit modules, stability rules, measured numbers |
| `WORLD_PRODUCTION_PIPELINE.md` | commands to build, preview, verify, package |
| `WORLD_QUALITY_STANDARD.md` | maturity vocabulary, acceptance criteria, slice gate |
| `WORLD_TEST_PLAN.md` | tests and their state |
| `TOOLCHAIN.md`, `TECHNICAL_CONSTRAINTS.md` | tools, limits, unknowns |
| `DECISIONS.md` | why things are the way they are |
| `HANDOFF.md` | what the main developer receives and how to use it |
| `research/*.md` | sourced notes on reference-map design and Minecraft geometry options |

## Key paths
`maps/spillway/build/plan.py` (all spatial data) · `structures.py` (buildings) · `dam.py` ·
`terrain.py` · `gameplay.py` · `toolkit/zworld/` · `tools/mc_server.py` · `tools/package.py` ·
`assets/props/` · generated output in `maps/spillway/out/` (not committed).
