# World Production Pipeline

All commands run from `advantage/`. Python is `/tmp/venv/bin/python` (see `TOOLCHAIN.md`).
Shell policy in this environment rejects `$(...)` and inline interpreter heredocs: put code in
files and run plain commands.

## 0. Environment
```
bash ../.hoplite/setup.sh        # Blender, Java 21, venv with numpy pillow scipy trimesh nbtlib
```

## 1. Build the map (deterministic, about 6 s)
```
/tmp/venv/bin/python maps/spillway/build/build.py
/tmp/venv/bin/python tools/report_summary.py maps/spillway/out/build_report.json
```
Stages: heightfield (`terrain.base_height`) -> pads -> contour road -> quarry -> road benches ->
voxelise -> dam -> tunnels -> water -> structures -> vegetation -> gameplay metadata -> maps ->
Anvil. `--stop-after terrain|dam` and `--no-anvil` shorten iteration.

## 2. Look at it
```
maps/spillway/out/maps/spillway_topdown.png | _elevation.png | _masterplan.png
/tmp/venv/bin/python tools/render_shots.py --world maps/spillway/out/world.npz \
    --shots maps/spillway/data/shots.json --out maps/spillway/out/renders [--only name,name]
```
Shots are grouped by mesh (whole map, or a box with a `clip_y` cut for interior cutaways).

## 3. Verify in a real server
```
/tmp/venv/bin/python tools/make_probes.py maps/spillway/out/world.npz \
    maps/spillway/out/data/gameplay.json /tmp/spillway_probes.json 5
/tmp/venv/bin/python tools/mc_server.py verify --world maps/spillway/out/world \
    --probes /tmp/spillway_probes.json --source-npz maps/spillway/out/world.npz \
    --report maps/spillway/out/validation/server_load_1.21.1.json \
    --load-all --bounds 0,0,895,511 --keep-level-dat maps/spillway/out/world/level.dat
```
Pass = all probes pass, `roundtrip_after_server_save.ok` is true, no log lines beyond the
offline-mode warning. The tool writes `eula=true` in its throwaway server directory.

## 4. Export pieces
`zworld.export.write_structure(world, box, path)` and `write_schem(...)`; `tools/package.py`
exports the standard set (powerhouse, dam centre, church) and assembles the delivery ZIP.

## 5. Props
```
bash tools/assets/build_all.sh        # rebuilds assets/props/* (Blender, several minutes)
```

## 6. Package
```
/tmp/venv/bin/python tools/package.py           # dist/ZODIAC_WORLD-001_SPILLWAY_<stage>.zip
```

## How to change the map
| Change | Edit |
|---|---|
| Move or add a building, road, pad, landmark | `maps/spillway/build/plan.py` |
| New building type or interior rule | `STY`, `INTERIOR` in `structures.py` |
| Terrain shape | station tables in `plan.py`, profile in `terrain.base_height` |
| Dam details | `dam.py` |
| Spawns, extracts, loot, events | `gameplay.py` |
| Hand-authored set pieces | a dedicated function in `structures.py` (see `powerhouse`) |

Rules: never edit region files by hand; every hand-made detail is code or data so that it survives
a rebuild. Keep the random generator order stable (one `rng` threaded through the build) and
record any intentional reseed in `DECISIONS.md`.
