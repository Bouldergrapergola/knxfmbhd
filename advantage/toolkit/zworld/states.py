"""Block-state validation against the official server data report.

The report is generated from the server jar (`tools/mc_server.py reports`) into
`.cache/mc/blocks-<version>.json`; it is never committed or shipped.
"""
import json
from pathlib import Path

from .world import split_state

_CACHE = {}


def load_report(path):
    if path not in _CACHE:
        _CACHE[path] = json.loads(Path(path).read_text())
    return _CACHE[path]


def defaults(report, name):
    b = report.get(name)
    if not b:
        return None
    for s in b["states"]:
        if s.get("default"):
            return dict(s.get("properties", {}))
    return {}


def check_state(report, state):
    """Return None if valid, else a reason string."""
    name, props = split_state(state)
    b = report.get(name)
    if b is None:
        return "unknown block"
    allowed = b.get("properties", {})
    for k, v in props.items():
        if k not in allowed:
            return f"unknown property {k}"
        if v not in allowed[k]:
            return f"bad value {k}={v}"
    return None


def check_palette(world, report_path):
    rep = load_report(report_path)
    used = set(int(i) for i in __import__("numpy").unique(world.b))
    bad = {}
    for i in sorted(used):
        r = check_state(rep, world.palette[i])
        if r:
            bad[world.palette[i]] = r
    return {"states_checked": len(used), "invalid": bad, "ok": not bad}
