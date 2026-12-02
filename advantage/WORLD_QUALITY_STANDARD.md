# World Quality Standard

## Maturity vocabulary (use exactly these words in status reports)
| Term | Meaning |
|---|---|
| Research | sourced notes; no asset |
| Concept | intent expressed as text, data or sketch |
| Prototype | proves a technique; not for use in the map |
| Blockout | correct position, size, access and floor plan; placeholder surfaces; rooms undressed |
| Reference asset | complete enough to judge style and scale; not validated in the game |
| Production asset | meets the criteria below and has passed review from previews |
| Integration-ready | production asset + formats, dependencies and interfaces documented and validated |
| Verified playable | loaded and exercised in the actual ZODIAC runtime by the main developer |

A milestone is never reported complete on documentation alone.

## Acceptance criteria
A = automated check exists, P = automated check planned, R = human/agent review of previews.

| Area | Criterion | How |
|---|---|---|
| Identity | From any outdoor point in D02-D06 at least one named landmark is in view | P (viewshed) + R |
| Identity | A first-time viewer can name the purpose of every building from outside | R |
| Architectural realism | Storey heights, door and corridor sizes follow `WORLD_ART_DIRECTION.md` | R, P |
| Architectural realism | Every building has an entrance at grade and a stair to every floor | P (reachability) |
| Spatial coherence | Every road ends at a destination or a boundary; no orphan buildings | R on master-plan sheet |
| Spatial coherence | Each district has at least 3 distinct ways in or out | R, P |
| Interior detail | Production rooms: purpose-specific furniture, at least one story beat per building | R |
| Interior detail | No empty rectangular room in a production building | R |
| Diversity | No identical dressed room twice within one line of sight | R |
| Material consistency | Only palette blocks from the art direction; under 256 states | A (palette size), R |
| Repetition | No touchable surface with one block type over about 60 % | P (surface statistics) |
| World data integrity | 0 mismatches after real-server load and save of all chunks | A (`mc_server.py`) |
| World data integrity | 0 unsupported water blocks | A |
| World data integrity | 0 unsupported gravity blocks and plants | P |
| File compatibility | Region files and `.nbt` load in the target version without warnings | A |
| File compatibility | `.schem` loads in WorldEdit for the target version | not yet tested |
| Metadata | Every anchor in bounds and standable; every spawn has an extract beyond 250 m | A (`gameplay.validate`) |
| Metadata | Every loot zone references an existing building or district | P |
| Reproducibility | Two clean builds give byte-identical region files | A (`tools/package.py` records hashes) |
| Performance | Build under 60 s; world under 50 MB; server tick under 10 ms with all chunks forced | A (measured) |
| Performance | Client frame-rate budget | undefined until an integration client exists |
| Integration readiness | HANDOFF lists formats, versions, assumptions and known limitations | R |

## Vertical-slice gate (M4)
The slice passes only if, judged from eye-level renders and (when available) in-game screenshots:
1. it does not read as a default Minecraft build at first glance;
2. exterior, interior, ground, props and lighting are all present in one continuous space;
3. three story beats can be found without text;
4. it loads in the server with zero data problems;
5. the method used is cheap enough to repeat across the map (hours, not weeks, per building).
A failed gate means changing the method, not lowering the bar.

## Review practice
Every review looks at actual renders at eye level, not only overviews. Findings are written into
`WORLD_STATUS.md` as defects with locations. Numbers never substitute for looking.
