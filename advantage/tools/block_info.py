#!/usr/bin/env python3
"""Print properties/defaults of given blocks from the server's blocks.json report."""
import json
import sys

d = json.load(open(sys.argv[1]))
for n in sys.argv[2:]:
    k = n if ":" in n else "minecraft:" + n
    if k not in d:
        print(n, "MISSING")
        continue
    b = d[k]
    dflt = next((s.get("properties", {}) for s in b["states"] if s.get("default")), {})
    print(n, {p: v for p, v in b.get("properties", {}).items()}, "default:", dflt)
