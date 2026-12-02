# WORLD-001 SPILLWAY — Level Design

Coordinates: X east, Y up, Z south; origin at the NW map corner; 1 block = 1 m.
All positions below exist in `maps/spillway/build/plan.py` / `gameplay.py` and are exported as JSON.

## Topology
A west-east valley split by the dam line at x 262-316. Four ways across that line:

| Route | Level | Character | Counter |
|---|---|---|---|
| Crest road | Y 126 | fastest, 276 m without cover except piers, crane and head-house | watched from quarry rim, point block roof, both abutments |
| Upper gallery | Y 100 | enclosed, 250 m, one balcony onto the downstream face | sound carries, lamps mostly dead |
| Lower gallery + adits | Y 69 | links shaft, powerhouse door and south toe door | three doors that can be held |
| Diversion tunnel | Y 78 to 66 | bypasses the dam through the south abutment, 150 m, dark | both portals are open ground |

East of the dam the town offers three parallel east-west lanes (Upper Road on the slope, Garden
Street through the microdistrict, Valley Road by the river) and the south bank offers one (Works
Road and rail). The Town Bridge and the tailrace are the only river crossings below the dam.

## Circulation data
Roads R1-R10 and rail RL1-RL2 (`ROADS`), bridge B1, tunnels TN1 (diversion) and TN2 (east rail).
The Upper Road is generated as a contour road climbing 77 to 126 at about 1:10 so vehicles and
players never meet an unclimbable step; asphalt uses half-slab steps.

## Player flow
- Nine spawn regions in four groups on the periphery (`player_spawn_regions`).
- Seven extracts (`extraction_zones`): two always-open east (cordon, rail tunnel), one always-open
  north-west (Upper Road barrier), and four with conditions (climbing gear over the Slide, paid
  single-use quarry road, powered diversion hatch, cooperative skiff).
- Proposed rule: a spawn group may only use extracts on a far side. The validator reports the
  straight-line spawn-to-extract distances and fails any spawn with no assigned extract beyond 250 m.

## Risk and reward
| Tier | Where | Why it is dangerous |
|---|---|---|
| 5 | Powerhouse control gallery | one stair, glazed onto the hall, boss anchor |
| 4 | Relay house, admin safe room, cordon post, upper gallery dead end, quarry magazine | locked, guarded or far from any extract |
| 3 | Goods shed, motor pool, clinic, fire station, belfry, point block roof, hoist house | exposed approaches |
| 1-2 | Apartments, school, store, village cellars, wagons | many of them, quick to check |

## NPC logic (abstract archetypes)
Scavengers hold the town, works and village; guards hold the switchyard and patrol the crest;
elite guards hold the cordon; snipers sit on quarry benches; a boss with escort may hold the
powerhouse (30 % proposal) and roams the control gallery, generator floor and lower gallery.

## Interactions and events (abstract)
Relay-house breaker restores station power for 7 minutes (lights, diversion hatch, lethal busbars).
Bottom-outlet hoist floods the stilling basin for 90 s after a 30 s warning. Church bell and town
siren pull NPCs and reveal position. A fog bank may fill the Drawdown.

## Interior planning rules (applied by the generators)
- Apartment blocks: stair sections of about 11.5 m, two flats per landing, front and back rooms,
  half-landing switchback stairs reachable from the entrance on every floor.
- Public and admin buildings: central corridor, rooms of about 6 m, stair at one end, lobby at the door.
- Halls: clear span with trusses, vehicle doors per bay, a foreman's office.
- House of Culture: portico, lobby, double-height auditorium with seat rows and stage.
- Powerhouse: generator floor with four units (unit 3 open pit), crane, mezzanine control gallery,
  doors to the erection bay, river side and dam adit.

## Known level-design gaps (next work)
- No stair yet from the upper-gallery balcony down the abutment; shaft is ladder-only.
- Dead ends: several apartment back rooms; needs second exits (balcony drops, wall breaches).
- The Drawdown has little mid-range cover between the village and the pool.
- East river corridor is closed only by a rule volume; needs physical cordon works.
- Reachability, sightline and traversal-time validators are planned (M6), not written.
