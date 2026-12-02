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
