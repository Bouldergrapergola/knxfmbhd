#!/usr/bin/env python3
"""Print a compact summary of maps/<map>/out/build_report.json."""
import json
import sys

r = json.load(open(sys.argv[1]))
print("stages", r["stages"], "total", r["total_seconds"])
print("anvil", r.get("anvil"))
s = r.get("structures", {})
gv = s.get("gameplay_validation", {})
print("gameplay ok:", gv.get("ok"), gv.get("problems"))
print("counts", gv.get("counts"))
print("vegetation", s.get("vegetation"))
print("water", r.get("water"), "unsupported:", r.get("unsupported_water_blocks"))
print("palette", r.get("palette_size"), "non-air", r.get("non_air_blocks"), "missing colours", r.get("preview_missing_colors"))
print("connections fixed", r.get("connections_fixed"))
bs = r.get("block_states")
print("block states", bs if isinstance(bs, str) else {k: bs[k] for k in ("states_checked", "ok", "invalid")})
sl = s.get("slice")
if sl:
    print("slice", json.dumps({k: v for k, v in sl.items()}, default=str)[:900])
rc = r.get("slice_reachability")
if rc:
    print("reach: iterations", rc["iterations"], "reached", rc["reached_cells"], "of standable", rc["standable_cells"])
    print("  targets unreached:", rc["targets_unreached"])
    print("  rooms unreached:", rc["rooms_unreached"])
    print("  rooms:", {k: v["fraction"] for k, v in rc["rooms"].items()})
