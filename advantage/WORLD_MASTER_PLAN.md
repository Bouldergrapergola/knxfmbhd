# WORLD-001 "SPILLWAY" — Master Plan

Owner: ADVANTAGE (independent world/content division of ZODIAC). Status of every claim in this
file is tracked in `WORLD_STATUS.md`; this file is the plan, not the progress report.

## 1. Product vision
ZODIAC is an extraction shooter that happens to run on Minecraft technology. A ZODIAC map must
therefore work like a place first and a block build second: a territory with a reason to exist,
districts that depend on each other, interiors you can read, and enough route and loot variety
that raid 200 still differs from raid 1. ADVANTAGE supplies the place: world data, assets, spatial
and gameplay metadata, and the tools that rebuild all of it from source. The gameplay systems
(inventory, weapons, traders, AI) belong to the main developer and are never assumed here.

## 2. Concepts considered
Five original settings were developed far enough to compare. Scores are 1-5, higher is better
("production" = 5 means cheapest to build well).

| | A SPILLWAY | B BREAKWATER | C KOMBINAT | D JUNCTION | E SANATORIUM RIDGE |
|---|---|---|---|---|---|
| Setting | Gravity dam, drained reservoir, company town in a gorge | River port, shipbreaking yard, customs quay | Open-pit mine, concentrator, mono-town | Border rail yard and customs terminal | Mountain health resort, cable car |
| Gameplay potential | 5 | 4 | 4 | 4 | 3 |
| Environmental quality | 5 | 4 | 4 | 3 | 4 |
| Atmosphere | 5 | 4 | 4 | 3 | 4 |
| Feasibility at 1 m voxels | 4 | 2 | 4 | 5 | 3 |
| Production cost | 3 | 2 | 3 | 4 | 3 |
| Replayability | 4 | 4 | 3 | 3 | 3 |
| Distinctiveness | 5 | 3 | 4 | 2 | 2 |
| Expansion room | 5 | 4 | 4 | 3 | 3 |
| **Total** | **36** | 27 | 30 | 27 | 25 |

Why the others lost:
- **BREAKWATER**: ship hulls, cranes and cable geometry are the worst case for cubic voxels, the site
  is flat (weak verticality) and large open water is dead play space.
- **KOMBINAT**: strong runner-up. The pit is one huge exposed bowl and the plant is one building type;
  kept as the leading candidate for WORLD-002.
- **JUNCTION**: cheapest to build, but a customs/rail/warehouse map invites direct comparison with
  the genre's best-known map and offers no terrain identity.
- **SANATORIUM RIDGE**: the hero building is a resort hotel, which the reference game already owns.

## 3. Selected concept: SPILLWAY
**The Varda hydroelectric dam, its drained reservoir and the company town below it.**

Rationale:
1. **Voxels flatter it.** Mass concrete, lift joints, penstocks, panel housing and orthogonal
   mid-century public buildings are honest at 1 m resolution; nothing important needs curves.
2. **The landform is the level design.** A gorge gives natural boundaries on two sides, a 110 m
   vertical range, and a dam that is simultaneously landmark, wall, bridge and dungeon: three
   crossing levels (crest road, internal galleries, toe/tailrace) plus a tunnel around it.
3. **Two opposite combat spaces.** Upstream is negative space (mud flats, a drowned village,
   600 m sightlines); downstream is dense interiors (apartments, public buildings, works).
4. **Unused territory.** None of the reference maps is built around a dam or a drained lake bed,
   so the map gets an identity of its own.
5. **Story is visible, not written.** A bathtub ring 46 m above the water, a gate jammed half open,
   a generator in pieces, a burnt transformer, a village that was underwater for fifty years.

## 4. Intended gameplay experience
- Raid target: 10-14 players, 35-40 minutes (design assumption, to be tuned by the gameplay team).
  This sits inside the range the research found for the reference game (7-16 players, 20-45
  minutes, mostly 35-40), which comes from a guide site rather than the developer.
- Spawns on the periphery in four groups (west, north, east, south); assigned extracts lie across
  the map, so every raid crosses the dam line or the town.
- Loot-risk gradient rises toward the dam: Powerhouse control gallery, relay house, admin safe room,
  cordon post are the top tier; apartments and village cellars are the low tier.
- The dam line is the map's central decision: exposed and fast (crest), slow and blind
  (galleries), wet and low (tailrace, diversion tunnel), or long (through town and over the bridge).
- Map-altering interactions are specified as abstract events (power restore, bottom-outlet surge,
  church bell, fog) so raids differ without geometry changes.
Details: `LEVEL_DESIGN.md`, data: `maps/spillway/out/data/gameplay.json`.

## 5. Setting and history (original fiction, provisional names)
The Varda river cuts a gorge through a highland republic. 1961-1969 the state built Varda HPP: a
62 m concrete gravity dam, four units, a 110 kV switchyard, and the company town Novaya Varda for
its builders. The old village, Stara Varda, was cleared and flooded. Three years before the raids
begin, a slope failure upstream ("the Slide") drove a surge down the reservoir during an overhaul:
unit 3 was dismantled, spillway gate 3 jammed, transformer T2 burned. Operators opened the bottom
outlets and drew the reservoir down 46 m; the valley was evacuated and cordoned at the East Narrows.
What remains: a half-working plant, payroll and archives nobody collected, contractor stockpiles,
and people who never left. Global ZODIAC lore is not ours to define; all names are placeholders.

## 6. Scale
896 x 512 blocks (1 block = 1 m), 56 x 32 chunks, two region files; elevation 59-190, dam crest 126.
Roughly 0.33 km2 is playable; the rest is rim. Reasons: one long axis (about 800 m) gives real
travel time and sniper lines, the short axis keeps squads in contact, and the whole map builds in
seconds and fits two region files, so iteration stays cheap. No sourced per-map dimensions exist
for the reference game (see `research/eft_environment_research.md`), so scale is validated by
traversal timing in M6, not by imitation.

## 7. Technical architecture (summary)
Source of truth is code + data, never a hand-edited world:
`maps/spillway/build/plan.py` (spatial data) -> `terrain.py`, `dam.py`, `structures.py`,
`gameplay.py` -> `zworld` toolkit -> Anvil regions, structure templates, schematics, JSON, maps,
Cycles previews. Target: Java Edition 1.21.1 (DataVersion 3955), vanilla blocks only, provisional.
Details: `WORLD_TECHNICAL_DESIGN.md`, `WORLD_PRODUCTION_PIPELINE.md`.

## 8. Asset requirements
Priority order for original (non-block) assets, driven by where players spend time:
1. Powerhouse set: relay cabinet, control desk, locker, valve, switchgear, cable trays, generator trim.
2. Loot containers: crates, lockers, tool cabinets, safes, medical cabinets, duffels.
3. Town set: beds, stoves, radiators, school desks, shop counters, signage.
4. Exterior set: drums, transformers, fences, lamp standards, barriers, vehicles (wrecks).
First six props are in `assets/props/` as reference assets. In-game format depends on the mod
loader decision (see `research/mc_custom_geometry_research.md`).

## 9. Milestones (each ends with files, not prose)
| ID | Milestone | Exit evidence |
|---|---|---|
| M0 | Research and feasibility | research/*.md, capability test archive |
| M1 | Master plan and concept | this file, WORLD_DESIGN, LEVEL_DESIGN, masterplan.json |
| M2 | Verified pipeline | region files load in a real 1.21.1 server; round-trip report with 0 mismatches |
| M3 | Complete spatial blockout | every district, road, landmark and building present as world data; gameplay.json validates |
| M4 | Vertical slice | Powerhouse + dam toe + crest section at final quality, passing WORLD_QUALITY_STANDARD gate review |
| M5 | Alpha environment | every building enterable and dressed to slice standard; exterior ground detail |
| M6 | Gameplay readiness | traversal timing, sightline and reachability validators pass; metadata frozen at schema 1.0 |
| M7 | Visual refinement and optimisation | repetition audit, lighting pass, custom props placed, performance budgets measured |
| M8 | Production candidate | clean rebuild from source, full test plan passed in the integration target |

Order of work and why: M2 before any art (a map that cannot load is worth nothing); M3 before M4
so the slice is judged in its real surroundings; M4 before M5 so weak solutions are not copied 30
times. The integration contract (Minecraft version, mod loader, prop format) is needed before M5
custom props and before M8; nothing earlier depends on it.

Relative effort (ADVANTAGE sessions of this size): M0-M2 1, M3 1, M4 2-3, M5 6-8, M6 1-2, M7 3-4, M8 1.

## 10. Critical path and dependencies
M2 pipeline -> M3 blockout -> M4 slice gate -> M5 mass production -> M6 validators -> M8.
External dependencies: (1) integration contract from the main developer; (2) decision on vanilla
textures vs an original resource pack; (3) whether custom props render through a mod loader or
display entities. Each has a fallback: stay on vanilla blocks, keep props as metadata + GLB.

## 11. Risks
| Risk | Effect | Mitigation |
|---|---|---|
| Target version or loader differs from 1.21.1 | re-export, possible block renames | world is rebuilt from source; DataVersion is one constant; worlds upgrade forward |
| Props cannot be rendered as meshes in the game | interiors fall back to block furniture | every prop has a block placeholder and a metadata instance |
| Blockout quality gets mass-produced | generic map | M4 gate must pass before M5; slice judged from renders and in-engine screenshots |
| Block updates destabilise water, gravity blocks or plants | holes, floods after first edit | validators (water containment today; gravity and plant support planned) + server round-trip |
| Previews flatter the map | false confidence | previews use own colours, not game textures; in-engine screenshots required at M4 |
| 2 vCPU / no GPU | slow renders | 1-2.5 min per frame measured; batch renders; no real-time preview |

## 12. Quality and acceptance
See `WORLD_QUALITY_STANDARD.md` (criteria) and `WORLD_TEST_PLAN.md` (procedures). Headline budgets:
full rebuild under 60 s, world under 50 MB, palette under 256 states, zero round-trip mismatches,
zero unsupported water, every gameplay anchor standable.

## 13. Integration requirements
ADVANTAGE delivers a self-contained package (`HANDOFF.md`). The main developer supplies: target
Minecraft version and loader, coordinate offset wanted for the map, prop rendering path, and the
gameplay schema they want metadata mapped to. Until then all bindings stay abstract.

## 14. Expansion
Downstream city and rail junction (east), upper reservoir villages beyond the Slide (west),
underground: turbine pits, drainage adits and a civil-defence shelter under the town; WORLD-002
candidate KOMBINAT shares the toolkit, the art direction and the asset library.
