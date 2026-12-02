#!/usr/bin/env python3
"""Load-test generated world data in a real vanilla Minecraft dedicated server.

  mc_server.py verify --world DIR --probes probes.json [--source-npz world.npz]
                      [--structure file.nbt ...] --report out.json

Steps: download the official server jar (cached, sha1 checked), start it
headless on a void flat generator with the world copied in, force-load the
probe chunks, test blocks through RCON (`execute if block`), optionally place
structure templates, save, stop, then compare the server-saved region files
against the source voxel array.

Running the server writes eula=true into the throwaway server directory.
"""
import argparse
import hashlib
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
CACHE = ROOT / ".cache" / "mc"
MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
JAVA = {21: "/usr/lib/jvm/java-21-openjdk-amd64/bin/java"}
RCON_PW = "zodiac-local-test"


def fetch(version):
    CACHE.mkdir(parents=True, exist_ok=True)
    jar = CACHE / f"server-{version}.jar"
    if jar.exists():
        return jar
    man = json.load(urllib.request.urlopen(MANIFEST, timeout=30))
    url = next(v["url"] for v in man["versions"] if v["id"] == version)
    meta = json.load(urllib.request.urlopen(url, timeout=30))
    srv = meta["downloads"]["server"]
    data = urllib.request.urlopen(srv["url"], timeout=120).read()
    if hashlib.sha1(data).hexdigest() != srv["sha1"]:
        raise SystemExit("server jar sha1 mismatch")
    jar.write_bytes(data)
    (CACHE / f"server-{version}.json").write_text(json.dumps(
        {"url": srv["url"], "sha1": srv["sha1"], "java": meta.get("javaVersion")}, indent=1))
    return jar


class Rcon:
    def __init__(self, port, pw, timeout=60):
        end = time.time() + timeout
        while True:
            try:
                self.sock = socket.create_connection(("127.0.0.1", port), timeout=30)
                break
            except OSError:
                if time.time() > end:
                    raise
                time.sleep(1)
        self.sock.settimeout(900)
        self.id = 0
        self._send(3, pw)

    def _recv(self, n):
        buf = b""
        while len(buf) < n:
            c = self.sock.recv(n - len(buf))
            if not c:
                raise ConnectionError("rcon closed")
            buf += c
        return buf

    def _send(self, typ, body):
        self.id += 1
        p = struct.pack("<ii", self.id, typ) + body.encode() + b"\0\0"
        self.sock.sendall(struct.pack("<i", len(p)) + p)
        ln = struct.unpack("<i", self._recv(4))[0]
        d = self._recv(ln)
        if struct.unpack("<i", d[:4])[0] == -1:
            raise PermissionError("rcon auth failed")
        return d[8:-2].decode("utf-8", "replace")

    def cmd(self, c):
        return self._send(2, c)


PROPS = """level-name=world
level-type=minecraft:flat
generator-settings={{"layers":[{{"block":"minecraft:air","height":1}}],"biome":"minecraft:the_void"}}
generate-structures=false
online-mode=false
server-port={port}
enable-rcon=true
rcon.port={rport}
rcon.password={pw}
broadcast-rcon-to-ops=false
spawn-protection=0
difficulty=peaceful
spawn-monsters=false
spawn-animals=false
spawn-npcs=false
view-distance=6
simulation-distance=4
max-tick-time=-1
sync-chunk-writes=false
motd=ZODIAC ADVANTAGE load test
"""


def verify(a):
    jar = fetch(a.version)
    sd = Path(a.server_dir)
    if sd.exists():
        shutil.rmtree(sd)
    sd.mkdir(parents=True)
    shutil.copytree(a.world, sd / "world")
    for s in a.structure or []:
        for d in ("structures", "structure"):  # folder name differs between versions
            dst = sd / "world" / "generated" / "zodiac" / d
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy(s, dst / Path(s).name)
    (sd / "eula.txt").write_text("eula=true\n")
    (sd / "server.properties").write_text(PROPS.format(port=a.port, rport=a.port + 1, pw=RCON_PW))
    spec = json.loads(Path(a.probes).read_text()) if a.probes else {}
    rep = {"version": a.version, "world": str(a.world), "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    log_path = sd / "server_stdout.log"
    t0 = time.time()
    with open(log_path, "w") as log:
        p = subprocess.Popen([JAVA[21], "-Xms1G", f"-Xmx{a.xmx}", "-jar", str(jar), "--nogui"],
                             cwd=sd, stdout=log, stderr=subprocess.STDOUT)
    try:
        while "Done (" not in log_path.read_text(errors="replace"):
            if p.poll() is not None:
                raise SystemExit("server exited during startup:\n" + log_path.read_text()[-3000:])
            if time.time() - t0 > a.timeout:
                raise SystemExit("server start timeout")
            time.sleep(2)
        rep["startup_seconds"] = round(time.time() - t0, 1)
        r = Rcon(a.port + 1, RCON_PW)
        for g in ("doFireTick false", "randomTickSpeed 0", "doMobSpawning false",
                  "doDaylightCycle false", "doWeatherCycle false", "spawnRadius 0"):
            r.cmd("gamerule " + g)
        probes = spec.get("probes", [])
        chunks = sorted({(q["x"] >> 4, q["z"] >> 4) for q in probes} |
                        {(cx, cz) for x0, z0, x1, z1 in spec.get("forceload", [])
                         for cx in range(x0 >> 4, (x1 >> 4) + 1) for cz in range(z0 >> 4, (z1 >> 4) + 1)})
        for cx, cz in chunks:
            r.cmd(f"forceload add {cx * 16} {cz * 16}")
        time.sleep(4)
        rep["forceloaded_chunks"] = len(chunks)
        rep["place"] = []
        for pl in spec.get("place", []):
            out = r.cmd(f"place template {pl['template']} {pl['x']} {pl['y']} {pl['z']}")
            rep["place"].append({"cmd": pl, "response": out})
        res = {"passed": 0, "failed": [], "errors": []}
        t1 = time.time()
        for q in probes:
            c = f"execute if block {q['x']} {q['y']} {q['z']} {q['state']}"
            out = r.cmd(c)
            for _ in range(5):
                if "not loaded" not in out:
                    break
                time.sleep(2)
                out = r.cmd(c)
            if "Test passed" in out:
                res["passed"] += 1
            elif "Test failed" in out:
                res["failed"].append({**q, "actual": r.cmd(f"data get block {q['x']} {q['y']} {q['z']}")[:120]})
            else:
                res["errors"].append({**q, "response": out[:200]})
        res["total"] = len(probes)
        res["seconds"] = round(time.time() - t1, 1)
        res["failed"], res["errors"] = res["failed"][:40], res["errors"][:40]
        rep["probes"] = res
        if a.load_all:  # touch every chunk so the server relights and re-saves the full map
            n = 0
            for x0, z0, x1, z1 in a.load_all_boxes:
                for cx in range(x0 >> 4, (x1 >> 4) + 1, 8):
                    for cz in range(z0 >> 4, (z1 >> 4) + 1, 8):
                        r.cmd(f"forceload add {cx * 16} {cz * 16} {min(cx * 16 + 127, x1)} {min(cz * 16 + 127, z1)}")
                        n += 1
            x0, z0, x1, z1 = a.load_all_boxes[0]
            pts = [(x, z) for x in range(x0 + 8, x1, 48) for z in range(z0 + 8, z1, 48)]
            t2, pend = time.time(), pts
            while pend and time.time() - t2 < a.load_all_wait:
                time.sleep(3)
                pend = [q for q in pend if "Test passed" not in r.cmd(f"execute if loaded {q[0]} 64 {q[1]}")]
            rep["load_all"] = {"batches": n, "sample_points": len(pts), "not_loaded_after_wait": len(pend),
                               "seconds": round(time.time() - t2, 1)}
            print("load_all", rep["load_all"], flush=True)
        rep["tps_query"] = r.cmd("tick query")[:400]
        Path(a.report).write_text(json.dumps(rep, indent=1))
        r.cmd("forceload remove all")
        t3 = time.time()
        rep["save"] = r.cmd("save-all flush")
        rep["save_seconds"] = round(time.time() - t3, 1)
        print("saved in", rep["save_seconds"], flush=True)
        t3 = time.time()
        try:
            r.cmd("stop")
        except Exception as e:
            print("stop:", e)
        p.wait(timeout=540)
        rep["stop_seconds"] = round(time.time() - t3, 1)
    finally:
        if p.poll() is None:
            p.kill()
    log = log_path.read_text(errors="replace")
    bad = [l for l in log.splitlines() if "/WARN]" in l or "/ERROR]" in l or "Exception" in l]
    rep["log_warn_error_lines"] = len(bad)
    rep["log_warn_error_sample"] = bad[:25]
    rep["total_seconds"] = round(time.time() - t0, 1)
    if a.source_npz:
        from zworld import World
        from zworld.validate import compare_regions
        w = World.load(a.source_npz)
        rep["roundtrip_after_server_save"] = compare_regions(w, str(sd / "world" / "region"))
    if a.keep_level_dat:
        shutil.copy(sd / "world" / "level.dat", a.keep_level_dat)
    Path(a.report).write_text(json.dumps(rep, indent=1))
    pr = rep.get("probes", {})
    print(json.dumps({k: rep[k] for k in rep if k not in ("probes", "roundtrip_after_server_save", "log_warn_error_sample")}, indent=1))
    print("probes: passed", pr.get("passed"), "of", pr.get("total"), "failed", len(pr.get("failed", [])),
          "errors", len(pr.get("errors", [])))
    if "roundtrip_after_server_save" in rep:
        print("roundtrip:", json.dumps(rep["roundtrip_after_server_save"], indent=1)[:1500])
    print("log sample:", *bad[:8], sep="\n  ")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--world", required=True)
    v.add_argument("--probes")
    v.add_argument("--source-npz")
    v.add_argument("--structure", action="append")
    v.add_argument("--report", required=True)
    v.add_argument("--version", default="1.21.1")
    v.add_argument("--server-dir", default="/tmp/zodiac_mcsrv")
    v.add_argument("--port", type=int, default=25577)
    v.add_argument("--xmx", default="3G")
    v.add_argument("--timeout", type=int, default=420)
    v.add_argument("--load-all", action="store_true")
    v.add_argument("--load-all-wait", type=int, default=300)
    v.add_argument("--bounds", default="")
    v.add_argument("--keep-level-dat")
    f = sub.add_parser("fetch")
    f.add_argument("--version", default="1.21.1")
    a = ap.parse_args()
    if a.cmd == "fetch":
        print(fetch(a.version))
    else:
        a.load_all_boxes = [tuple(int(t) for t in a.bounds.split(","))] if a.bounds else []
        verify(a)
