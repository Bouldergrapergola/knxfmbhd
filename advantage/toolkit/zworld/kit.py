"""Authoring kit for hand-designed set pieces.

Everything here writes vanilla blocks (Layer A) and, where an original mesh
asset exists or is planned, records a Layer B placement with its Layer A
fallback cells, so an integrator can swap fallback blocks for meshes.

Coordinates: Minecraft blocks, X east, Y up, Z south. A placement position is
in metres (floats); floor props stand on the top face of the floor block, so
for a floor block at y=65 the prop's pos y is 66.0.
Yaw: degrees, 0 = asset front faces south (+Z), 90 west, 180 north, 270 east
(Minecraft yaw convention).
"""
import numpy as np

DIRS = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
YAW = {"south": 0, "west": 90, "north": 180, "east": 270}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
LEFT = {"north": "west", "west": "south", "south": "east", "east": "north"}   # turn left when looking toward key
RIGHT = {v: k for k, v in LEFT.items()}


def step(x, z, d, n=1):
    dx, dz = DIRS[d]
    return x + dx * n, z + dz * n


class Placements:
    """Layer B placement manifest builder."""

    def __init__(self):
        self.items = []
        self.rooms = []
        self.anchors = {}

    def add(self, asset, pos, yaw=0, scale=1.0, room=None, fallback=(), caps=("static_mesh", "pbr_orm"),
            mount="floor", note=None, variant=None):
        self.items.append(dict(id=f"PB{len(self.items):04d}", asset=asset, variant=variant,
                               pos=[round(float(p), 3) for p in pos], yaw=yaw % 360, scale=scale,
                               mount=mount, room=room, fallback_cells=[list(map(int, c)) for c in fallback],
                               requires=list(caps), note=note))

    def room(self, rid, name, function, box, floor_y, building, story=None, light=None):
        x0, z0, x1, z1 = box
        self.rooms.append(dict(id=rid, name=name, function=function, rect=[x0, z0, x1, z1], floor_y=floor_y,
                               building=building, story=story, lighting=light))
        return rid


# ---------------------------------------------------------------- primitives
def line(w, a, b, st):
    """Fill the straight (axis-aligned) segment a..b inclusive."""
    w.fill(a[0], a[1], a[2], b[0], b[1], b[2], st)


def ring(w, cx, cy, cz, r_out, r_in, st, axis="y", only_air=False):
    """Annulus (disc when r_in < 0) of blocks in the plane normal to axis."""
    R = int(np.ceil(r_out))
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            d2 = a * a + b * b
            if r_in * r_in < d2 <= r_out * r_out or (r_in < 0 and d2 <= r_out * r_out):
                if axis == "y":
                    p = (cx + a, cy, cz + b)
                elif axis == "x":
                    p = (cx, cy + a, cz + b)
                else:
                    p = (cx + a, cy + b, cz)
                if not only_air or w.get(*p) == "minecraft:air":
                    w.set(*p, st)


def hazard(w, cells, a="yellow_concrete", b="black_concrete", period=2):
    """Paint hazard stripes along a list of cells (in order)."""
    for i, c in enumerate(cells):
        w.set(*c, a if (i // period) % 2 == 0 else b)


def lamp(w, x, y_ceiling, z, drop=2, head="waxed_copper_bulb[lit=false]", chain=True):
    """Hanging fixture under a ceiling block at y_ceiling. Returns head cell."""
    for y in range(y_ceiling - 1, y_ceiling - drop, -1):
        if chain:
            w.set(x, y, z, "chain[axis=y]")
    hy = y_ceiling - drop
    w.set(x, hy, z, head)
    return (x, hy, z)


def sign(w, x, y, z, facing, lines, wood="dark_oak", glow=False, color="black"):
    """Wall sign in cell (x,y,z) attached to the block behind it (opposite of facing)."""
    from .nbt import Byte, TList
    msgs = [f'{{"text":"{t}"}}' for t in (list(lines) + ["", "", "", ""])[:4]]
    w.set_be(x, y, z, f"{wood}_wall_sign[facing={facing}]", {
        "id": "minecraft:sign", "is_waxed": Byte(1),
        "front_text": {"messages": TList(8, msgs), "color": color, "has_glowing_text": Byte(1 if glow else 0)},
        "back_text": {"messages": TList(8, ['{"text":""}'] * 4), "color": "black", "has_glowing_text": Byte(0)}})


def container(w, P, cid, pos, block="barrel[facing=up,open=false]", tier=1, room=None, tags=(), loot=None, asset=None):
    """Searchable container: vanilla container block + metadata record."""
    from .nbt import TList
    bid = block.split("[")[0]
    be = {"id": "minecraft:" + ("chest" if bid in ("chest", "trapped_chest") else bid)}
    if bid in ("barrel", "chest", "trapped_chest"):
        be["Items"] = TList(10)
    w.set_be(*pos, block, be)
    P.anchors.setdefault("containers", []).append(
        dict(id=cid, pos=list(pos), block="minecraft:" + bid, tier=tier, room=room, tags=list(tags), asset=asset))


# ------------------------------------------------------------- furniture
def chair(w, P, x, y, z, facing, room=None, asset="chair_wood_a", mat="spruce"):
    """Chair: a stair whose seat faces `facing` (the sitter looks toward facing)."""
    w.set(x, y, z, f"{mat}_stairs[facing={OPP[facing]},half=bottom]")
    P.add(asset, (x + .5, y, z + .5), YAW[facing], room=room, fallback=[(x, y, z)])


def desk(w, P, x, y, z, facing, length=2, room=None, asset="desk_office_a", top="spruce_slab[type=top]",
         pedestal="spruce_planks", clutter=None):
    """Desk running along LEFT/RIGHT of `facing` (the user sits on the facing side looking back)."""
    run = RIGHT[facing]
    cells = []
    for i in range(length):
        cx, cz = step(x, z, run, i)
        w.set(cx, y, cz, pedestal if i == 0 and pedestal else top)
        cells.append((cx, y, cz))
    ex, ez = step(x, z, run, (length - 1) / 2)
    P.add(asset, (ex + .5, y, ez + .5), YAW[facing], room=room, fallback=cells)
    if clutter:
        P.add(clutter, (ex + .5, y + 0.75, ez + .5), YAW[facing], room=room, mount="on_surface")
    return cells


def table(w, P, x, y, z, length=2, along="east", room=None, asset="table_canteen_a", top="birch_slab[type=top]"):
    cells = []
    for i in range(length):
        cx, cz = step(x, z, along, i)
        w.set(cx, y, cz, top)
        cells.append((cx, y, cz))
    ex, ez = step(x, z, along, (length - 1) / 2)
    P.add(asset, (ex + .5, y, ez + .5), 0 if along in ("east", "west") else 90, room=room, fallback=cells)


def cabinet_column(w, P, x, y, z, facing, h=2, body="green_terracotta", room=None, asset="relay_cabinet_a",
                   rng=None, knobs=True, door="iron_trapdoor"):
    """Cabinet against a wall: body blocks + panel door + knobs. Front faces `facing`."""
    fx, fz = step(x, z, facing)
    cells = []
    for k in range(h):
        w.set(x, y + k, z, body)
        cells.append((x, y + k, z))
    # door panel: open trapdoor in the cell in front, hugging the cabinet face
    w.set(fx, y, fz, f"{door}[facing={facing},half=bottom,open=true]")
    cells.append((fx, y, fz))
    if knobs and h >= 2:
        r = rng.random() if rng is not None else 0.5
        top = ("lever[face=wall,facing=%s,powered=%s]" % (facing, "true" if r < 0.3 else "false") if r < 0.55 else
               "polished_blackstone_button[face=wall,facing=%s,powered=false]" % facing)
        w.set(fx, y + 1, fz, top)
        cells.append((fx, y + 1, fz))
    P.add(asset, (x + .5 + 0.5 * DIRS[facing][0] * 0, y, z + .5), YAW[facing], room=room, fallback=cells)
    return cells


def locker_row(w, P, x, y, z, facing, n, room=None, rng=None, ajar=()):
    """Lockers against a wall: 2-high bodies with door panels; ajar indices get an open door."""
    run = RIGHT[facing]
    for i in range(n):
        cx, cz = step(x, z, run, i)
        fx, fz = step(cx, cz, facing)
        w.fill(cx, y, cz, cx, y + 1, cz, "light_gray_concrete" if i % 2 else "light_gray_terracotta")
        if i in ajar:
            w.set(fx, y, fz, f"iron_trapdoor[facing={run},half=bottom,open=true]")
        else:
            for k in (0, 1):
                w.set(fx, y + k, fz, f"iron_trapdoor[facing={facing},half=bottom,open=true]")
        if i % 2 == 0:
            P.add("steel_locker_double", (cx + .5 + 0.5 * DIRS[run][0], y, cz + .5 + 0.5 * DIRS[run][1]), YAW[facing],
                  room=room, fallback=[(cx, y, cz), (cx, y + 1, cz), (fx, y, fz), (fx, y + 1, fz)])


def shelf_rack(w, P, x, y, z, along, length, levels=3, room=None, rng=None, loaded=True,
               shelf="spruce_slab[type=top]", stock=None):
    """Free-standing steel shelving: thin posts at the ends, slab shelves, curated stock."""
    stock = stock or ["composter", "barrel[facing=up,open=false]", "bookshelf", "decorated_pot[facing=north]",
                      "flower_pot", "chiseled_bookshelf[facing=north]"]
    cells = []
    for i in range(length):
        cx, cz = step(x, z, along, i)
        end = i in (0, length - 1)
        for k in range(levels):
            yy = y + k
            if end and k == 0:
                w.set(cx, yy, cz, shelf)
            else:
                w.set(cx, yy, cz, shelf)
            cells.append((cx, yy, cz))
        if loaded and rng is not None:
            for k in range(levels - 1):
                if rng.random() < 0.45:
                    pass  # slabs are 'top' so items sit visually on the shelf above; keep shelves sparse
    P.add("shelving_steel_a_loaded" if loaded else "shelving_steel_a",
          (step(x, z, along, (length - 1) / 2)[0] + .5, y, step(x, z, along, (length - 1) / 2)[1] + .5),
          0 if along in ("east", "west") else 90, room=room, fallback=cells, note=f"{length} m run, {levels} shelves")
    return cells


def workbench(w, P, x, y, z, facing, length=2, room=None, vise=True):
    run = RIGHT[facing]
    cells = []
    for i in range(length):
        cx, cz = step(x, z, run, i)
        w.set(cx, y, cz, "spruce_slab[type=top]" if i else "stripped_spruce_wood[axis=y]")
        cells.append((cx, y, cz))
    if vise:
        cx, cz = step(x, z, run, length - 1)
        w.set(cx, y + 1, cz, f"grindstone[face=floor,facing={facing}]")
        cells.append((cx, y + 1, cz))
    bx, bz = step(x, z, OPP[facing])
    for i in range(length):     # pegboard on the wall behind
        cx, cz = step(bx, bz, run, i)
        if w.get(cx, y + 1, cz).startswith("minecraft:air"):
            w.set(cx, y + 1, cz, f"spruce_trapdoor[facing={facing},half=bottom,open=true]")
    ex, ez = step(x, z, run, (length - 1) / 2)
    P.add("workbench_steel_a", (ex + .5, y, ez + .5), YAW[facing], room=room, fallback=cells)


def bed(w, P, x, y, z, facing, color="brown", room=None, asset=None):
    """Bed: foot at (x,z), head one block toward facing."""
    hx, hz = step(x, z, facing)
    w.set_be(x, y, z, f"{color}_bed[facing={facing},part=foot,occupied=false]", {"id": "minecraft:bed"})
    w.set_be(hx, y, hz, f"{color}_bed[facing={facing},part=head,occupied=false]", {"id": "minecraft:bed"})
    if asset:
        P.add(asset, ((x + hx) / 2 + .5, y, (z + hz) / 2 + .5), YAW[facing], room=room, fallback=[(x, y, z), (hx, y, hz)])


def drums(w, P, cells, room=None, layer_a="cauldron"):
    for (x, y, z) in cells:
        w.set(x, y, z, layer_a)
        P.add("oil_drum_200l", (x + .5, y, z + .5), (x * 37 + z * 11) % 360, room=room, fallback=[(x, y, z)])


def door(w, x, y, z, facing, kind="iron_door", hinge="left", open_=False):
    w.set(x, y, z, f"{kind}[facing={facing},half=lower,hinge={hinge},open={str(open_).lower()},powered=false]")
    w.set(x, y + 1, z, f"{kind}[facing={facing},half=upper,hinge={hinge},open={str(open_).lower()},powered=false]")
