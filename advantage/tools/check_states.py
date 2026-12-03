#!/usr/bin/env python3
"""Validate every block state in a world cache against the official report.

  check_states.py world.npz [report.json]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from zworld import World  # noqa: E402
from zworld.states import check_palette  # noqa: E402

rep = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / ".cache/mc/blocks-1.21.1.json")
r = check_palette(World.load(sys.argv[1]), rep)
print(json.dumps(r, indent=1))
sys.exit(0 if r["ok"] else 1)
