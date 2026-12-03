"""SPILLWAY structures: bridge, rail, buildings (blockout shells with real floor
plans), powerhouse first pass, switchyard, drowned village, landmarks, vegetation."""
import numpy as np

import plan as P
from terrain import X, Z, SX, SZ

OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}


class Frame:
    """Local building coordinates: u along the front facade, v from front (0) to back."""

    def __init__(s, rect, front):
        s.x0, s.z0, s.x1, s.z1 = rect
        s.front = front
        if front in "NS":
            s.L, s.D = s.x1 - s.x0 + 1, s.z1 - s.z0 + 1
            s.dir_u, s.dir_v = "east", ("north" if front == "S" else "south")
            s.conn_u, s.conn_v = "east=true,west=true", "north=true,south=true"
        else:
            s.L, s.D = s.z1 - s.z0 + 1, s.x1 - s.x0 + 1
            s.dir_u, s.dir_v = "south", ("west" if front == "E" else "east")
            s.conn_u, s.conn_v = "north=true,south=true", "east=true,west=true"

    def xz(s, u, v):
        if s.front == "S":
            return s.x0 + u, s.z1 - v
        if s.front == "N":
            return s.x0 + u, s.z0 + v
        if s.front == "E":
            return s.x1 - v, s.z0 + u
        return s.x0 + v, s.z0 + u

    def put(s, w, u, y, v, st):
        x, z = s.xz(u, v)
        w.set(x, y, z, st)

    def fill(s, w, u0, y0, v0, u1, y1, v1, st):
        xa, za = s.xz(u0, v0)
        xb, zb = s.xz(u1, v1)
        w.fill(xa, y0, za, xb, y1, zb, st)


def _apt(i, n, ry, fh):
    return i % 4 in (1, 2) and 1 <= ry <= 2


STY = {
    "panel_apartment": dict(base="polished_andesite", floor="spruce_planks", slab="smooth_stone", roof_slab="gray_concrete",
                            band="smooth_stone", plinth="polished_andesite",
                            wall=[("light_gray_concrete", .86), ("stone", .07), ("andesite", .07)], win=_apt, spandrel=True,
                            roof="flat", interior="apartment", part="white_terracotta"),
    "concrete_admin": dict(base="stone_bricks", floor="smooth_stone", slab="smooth_stone", roof_slab="gray_concrete",
                           band="polished_andesite", plinth="stone_bricks", wall=[("smooth_stone", .8), ("light_gray_concrete", .2)],
                           win=lambda i, n, ry, fh: i % 4 != 0 and 1 <= ry <= fh - 2, roof="flat", interior="corridor",
                           part="smooth_sandstone"),
    "brick_public": dict(base="stone_bricks", floor="spruce_planks", slab="smooth_stone", roof_slab="smooth_stone",
                         band="smooth_sandstone", plinth="stone_bricks", wall=[("bricks", .9), ("granite", .1)],
                         win=lambda i, n, ry, fh: i % 3 != 0 and 1 <= ry <= 2, roof="gable", roof_mat="deepslate_tile_slab",
                         interior="corridor", part="smooth_sandstone"),
    "brick_industrial": dict(base="stone_bricks", floor="smooth_stone", slab="smooth_stone", roof_slab="smooth_stone",
                             band="bricks", plinth="stone_bricks", wall=[("bricks", .85), ("granite", .1), ("terracotta", .05)],
                             win=lambda i, n, ry, fh: i % 6 in (2, 3) and 2 <= ry <= fh - 3, roof="gable",
                             roof_mat="smooth_stone_slab", interior="hall", part="bricks"),
    "culture_house": dict(base="cut_sandstone", floor="spruce_planks", slab="smooth_stone", roof_slab="smooth_stone",
                          band="cut_sandstone", plinth="cut_sandstone", wall=[("smooth_sandstone", .92), ("sandstone", .08)],
                          win=lambda i, n, ry, fh: i % 5 in (2, 3) and 1 <= ry <= fh - 2, roof="gable",
                          roof_mat="waxed_oxidized_cut_copper_slab", interior="culture", part="smooth_sandstone"),
    "timber_house": dict(base="cobblestone", floor="spruce_planks", slab="spruce_planks", roof_slab="spruce_planks",
                         band="spruce_planks", plinth="cobblestone", wall=[("spruce_planks", .9), ("dark_oak_planks", .1)],
                         win=lambda i, n, ry, fh: i % 4 == 2 and ry == 1, roof="steep", roof_mat="deepslate_tile",
                         interior="house", part="spruce_planks"),
}


def _pick(rng, choices):
    r, acc = rng.random(), 0.0
    for n, p in choices:
        acc += p
        if r < acc:
            return n
    return choices[0][0]


def stairs(w, f, u, v0, gy, floors, fh, mat="stone_brick_stairs", slab="smooth_stone"):
    """Half-landing switchback. Lanes u (up, away from front) and u+1 (up, back to front).
    Front landing is v0 on every floor; needs v0+1 .. v0+ceil(fh/2)+1 free."""
    n1 = -(-fh // 2)
    n2 = fh - n1
    for k in range(floors - 1):
        F = gy + k * fh
        f.fill(w, u, F + fh, v0 + 2, u, F + fh, v0 + n1, "air")
        f.fill(w, u, F + fh, v0 + n1 + 1, u + 1, F + fh, v0 + n1 + 1, "air")
        f.fill(w, u + 1, F + fh, v0 + n1 - n2 + 1, u + 1, F + fh, v0 + n1, "air")
        f.fill(w, u, F + 1, v0 + 1, u + 1, F + fh - 1, v0 + n1 + 1, "air")
        for i in range(n1):
            f.put(w, u, F + 1 + i, v0 + 1 + i, f"{mat}[facing={f.dir_v},half=bottom]")
        f.fill(w, u, F + n1, v0 + n1 + 1, u + 1, F + n1, v0 + n1 + 1, slab)
        for i in range(n2):
            f.put(w, u + 1, F + n1 + 1 + i, v0 + n1 - i, f"{mat}[facing={OPP[f.dir_v]},half=bottom]")


def roof(w, f, top, st):
    L, D = f.L, f.D
    along_u = L >= D
    A, C = (L, D) if along_u else (D, L)
    up = f.dir_v if along_u else f.dir_u
    wallm = st["wall"][0][0]

    def put(a, y, c, s):
        f.put(w, a, y, c, s) if along_u else f.put(w, c, y, a, s)
    for c in range(-1, C + 1):
        e = min(c, C - 1 - c) + 1
        for a in range(-1, A + 1):
            if st["roof"] == "gable":
                y = top + 1 + e // 2
                put(a, y, c, st["roof_mat"] + ("[type=bottom]" if e % 2 == 0 else "[type=top]"))
            else:
                y = top + 1 + e
                if C % 2 == 1 and c == C // 2:
                    put(a, y, c, st["roof_mat"] + "_slab[type=bottom]")
                else:
                    put(a, y, c, f"{st['roof_mat']}_stairs[facing={up if c < C / 2 else OPP[up]},half=bottom]")
            if 0 <= a < A and 0 <= c < C and (a in (0, A - 1) or c in (0, C - 1)):
                for yy in range(top + 1, y):
                    put(a, yy, c, wallm)


def shell(w, b, ctx):
    """Exterior envelope + floor plates + roof for a rectangular building. Returns floor Y."""
    st, rng = STY[b["style"]], ctx["rng"]
    f = Frame(b["rect"], b["front"])
    fl, fh = b["floors"], b["fh"]
    x0, z0, x1, z1 = b["rect"]
    gy = int(np.percentile(ctx["Hi"][x0:x1 + 1, z0:z1 + 1], 60))
    v = w.box(x0, gy - 8, z0, x1, gy, z1)
    v[v == 0] = w.bid(st["base"])
    w.fill(x0, gy + 1, z0, x1, gy + fl * fh + 14, z1, "air")
    w.fill(x0, gy, z0, x1, gy, z1, st["floor"])
    top = gy + fl * fh
    for k in range(1, fl + 1):
        w.fill(x0, gy + k * fh, z0, x1, gy + k * fh, z1, st["slab"] if k < fl else st["roof_slab"])
        if k < fl and st["floor"] != st["slab"]:
            w.fill(x0 + 1, gy + k * fh, z0 + 1, x1 - 1, gy + k * fh, z1 - 1, st["floor"])
    accent = b.get("accent")
    for side in ("front", "back", "left", "right"):
        n = f.L if side in ("front", "back") else f.D
        conn = f.conn_u if side in ("front", "back") else f.conn_v
        for i in range(n):
            u, vv = {"front": (i, 0), "back": (i, f.D - 1), "left": (0, i), "right": (f.L - 1, i)}[side]
            edge = i in (0, n - 1)
            for y in range(gy + 1, top + 1):
                ry = (y - gy - 1) % fh
                is_win = (not edge) and st["win"](i, n, ry, fh) and y < top
                if ry == fh - 1:
                    m = st["band"]
                elif is_win:
                    m = "air" if rng.random() < 0.07 else f"glass_pane[{conn}]"
                elif y == gy + 1:
                    m = st["plinth"]
                elif accent and st.get("spandrel") and ry == 0 and st["win"](i, n, 1, fh) and not edge:
                    m = accent
                else:
                    m = _pick(rng, st["wall"])
                f.put(w, u, y, vv, m)
    if st["roof"] == "flat":
        for u in range(f.L):
            for vv in (0, f.D - 1):
                f.put(w, u, top + 1, vv, "smooth_stone_slab[type=bottom]")
        for vv in range(f.D):
            for u in (0, f.L - 1):
                f.put(w, u, top + 1, vv, "smooth_stone_slab[type=bottom]")
        for _ in range(max(1, f.L // 12)):   # roof plant: vent stacks, lift overrun
            u, vv = int(rng.integers(2, f.L - 3)), int(rng.integers(2, max(3, f.D - 3)))
            f.fill(w, u, top + 1, vv, u + 1, top + int(rng.integers(1, 3)), vv + 1, "smooth_stone")
    else:
        roof(w, f, top, st)
    return f, gy, top, st


def apartment_interior(w, f, gy, b, st, rng):
    L, D, fl, fh = f.L, f.D, b["floors"], b["fh"]
    part = st["part"]
    n = max(1, round((L - 1) / 11.5))
    bounds = [round(i * (L - 1) / n) for i in range(n + 1)]
    flats = 0
    for k in range(fl):
        F = gy + k * fh
        for a in bounds[1:-1]:
            f.fill(w, a, F + 1, 1, a, F + fh - 1, D - 2, part)
        for a, bn in zip(bounds, bounds[1:]):
            c = (a + bn) // 2
            f.fill(w, a + 1, F + 1, D // 2, bn - 1, F + fh - 1, D // 2, part)       # front/back room divider
            f.fill(w, c - 1, F + 1, 1, c - 1, F + fh - 1, D // 2, part)             # stair core walls
            f.fill(w, c + 2, F + 1, 1, c + 2, F + fh - 1, D // 2, part)
            f.fill(w, c, F + 1, 1, c + 1, F + fh - 1, D // 2 - 1, "air")
            for uu in (c - 1, c + 2):                                               # flat entrance doors
                f.fill(w, uu, F + 1, 1, uu, F + 2, 1, "air")
            for ua, ub in ((a + 1, c - 2), (c + 3, bn - 1)):                        # door front room -> back room
                if ub > ua:
                    ud = int(rng.integers(ua, ub + 1))
                    f.fill(w, ud, F + 1, D // 2, ud, F + 2, D // 2, "air")
                    flats += 1
    for a, bn in zip(bounds, bounds[1:]):
        c = (a + bn) // 2
        f.fill(w, c, gy + 1, 0, c + 1, gy + 2, 0, "air")                            # entrance per stair section
        f.fill(w, c - 1, gy + 3, -1, c + 2, gy + 3, -1, "smooth_stone_slab[type=bottom]")  # canopy
        stairs(w, f, c, 1, gy, fl, fh)
        if b.get("accent"):
            for y in range(gy + 1, gy + fl * fh):
                if (y - gy - 1) % fh != fh - 1 and y > gy + 3:
                    for uu in (c, c + 1):
                        f.put(w, uu, y, 0, f"glass_pane[{f.conn_u}]" if (y - gy) % fh in (2, 3) else b["accent"])
    for k in range(1, fl):                                                          # balconies on the front
        F = gy + k * fh
        for u in range(1, L - 2, 8):
            f.fill(w, u, F, -1, u + 1, F, -1, "smooth_stone_slab[type=top]")
            f.fill(w, u, F + 1, -1, u + 1, F + 1, -1, f"iron_bars[{f.conn_u}]")
    return {"sections": n, "flats": flats}


def corridor_interior(w, f, gy, b, st, rng):
    L, D, fl, fh = f.L, f.D, b["floors"], b["fh"]
    part, vc = st["part"], f.D // 2 - 1
    rooms = 0
    for k in range(fl):
        F = gy + k * fh
        f.fill(w, 1, F + 1, vc - 1, L - 2, F + fh - 1, vc - 1, part)
        f.fill(w, 1, F + 1, vc + 2, L - 2, F + fh - 1, vc + 2, part)
        for u in range(6, L - 3, 6):
            f.fill(w, u, F + 1, 1, u, F + fh - 1, vc - 2, part)
            f.fill(w, u, F + 1, vc + 3, u, F + fh - 1, D - 2, part)
        for u0 in range(1, L - 3, 6):
            for vv in (vc - 1, vc + 2):
                f.fill(w, u0 + 2, F + 1, vv, u0 + 2, F + 2, vv, "air")
                rooms += 1
        f.fill(w, 1, F + 1, vc + 2, 2, F + fh - 1, vc + 2, "air")                   # stair landing opening
        f.fill(w, 3, F + 1, vc + 3, 3, F + fh - 1, D - 2, part)
    c = L // 2
    f.fill(w, c, gy + 1, 0, c + 1, gy + 2, 0, "air")
    f.fill(w, c - 2, gy + 1, 1, c + 3, gy + fh - 1, vc - 1, "air")                  # lobby
    if fl > 1:
        stairs(w, f, 1, vc + 2, gy, fl, fh)
    return {"rooms": rooms}


def hall_interior(w, f, gy, b, st, rng):
    L, D, fh = f.L, f.D, b["fh"]
    top = gy + b["floors"] * fh
    if b["floors"] > 1:
        for k in range(1, b["floors"]):
            f.fill(w, 1, gy + k * fh, D // 2, L - 2, gy + k * fh, D - 2, "air")     # mezzanine only at the front half
    for u in range(5, L - 2, 6):                                                    # roof trusses
        f.fill(w, u, top - 1, 1, u, top - 1, D - 2, "polished_deepslate")
    bays = range(3, L - 5, 7) if b["id"] in ("T10", "T14", "W03") else [L // 2 - 2]
    for u in bays:                                                                  # vehicle doors
        f.fill(w, u, gy + 1, 0, u + 3, gy + min(4, fh - 2), 0, "air")
    f.fill(w, L - 7, gy + 1, D - 7, L - 2, gy + 3, D - 7, st["part"])               # foreman's office
    f.fill(w, L - 7, gy + 1, D - 7, L - 7, gy + 3, D - 2, st["part"])
    f.fill(w, L - 7, gy + 4, D - 7, L - 2, gy + 4, D - 2, "smooth_stone_slab[type=bottom]")
    f.fill(w, L - 7, gy + 1, D - 4, L - 7, gy + 2, D - 4, "air")
    return {"vehicle_doors": len(list(bays))}


def culture_interior(w, f, gy, b, st, rng):
    L, D, fh = f.L, f.D, b["fh"]
    top, lob = gy + 2 * fh, 6
    f.fill(w, 1, gy + 1, lob, L - 2, top - 1, lob, st["part"])
    f.fill(w, L // 2 - 1, gy + 1, lob, L // 2, gy + 3, lob, "air")
    f.fill(w, 1, gy + fh, lob + 1, L - 2, gy + fh, D - 2, "air")                    # double-height auditorium
    f.fill(w, 3, gy + 1, D - 6, L - 4, gy + 1, D - 2, "spruce_planks")              # stage
    f.fill(w, 3, gy + 2, D - 2, L - 4, gy + 7, D - 2, "red_wool")                   # backdrop curtain
    for vv in range(lob + 3, D - 8, 2):
        f.fill(w, 4, gy + 1, vv, L - 5, gy + 1, vv, f"spruce_stairs[facing={OPP[f.dir_v]},half=bottom]")
        f.fill(w, L // 2 - 1, gy + 1, vv, L // 2, gy + 1, vv, "air")
    f.fill(w, L // 2 - 2, gy + 1, 0, L // 2 + 1, gy + 3, 0, "air")                  # triple entrance
    xa, za = f.xz(2, -4)
    xb, zb = f.xz(L - 3, -1)
    v = w.box(xa, gy - 6, za, xb, gy, zb)
    v[v == 0] = w.bid("cut_sandstone")
    f.fill(w, 2, gy, -4, L - 3, gy, -1, "cut_sandstone")
    f.fill(w, 2, gy + 1, -4, L - 3, top + 2, -1, "air")
    for u in range(4, L - 3, 4):
        f.fill(w, u, gy + 1, -3, u, top - 1, -3, "quartz_pillar[axis=y]")
    f.fill(w, 2, top, -4, L - 3, top, -1, "smooth_sandstone")
    stairs(w, f, 1, 1, gy, 2, fh)
    return {"auditorium_seat_rows": len(range(lob + 3, D - 8, 2))}


def house_interior(w, f, gy, b, st, rng):
    L, D = f.L, f.D
    f.fill(w, L // 2, gy + 1, 1, L // 2, gy + 3, D - 2, st["part"])
    f.fill(w, L // 2, gy + 1, 2, L // 2, gy + 2, 2, "air")
    f.fill(w, 2, gy + 1, 0, 2, gy + 2, 0, "air")
    f.fill(w, L - 2, gy + 1, D - 2, L - 2, gy + b["fh"] + 5, D - 2, "bricks")       # stove flue
    return {}


INTERIOR = dict(apartment=apartment_interior, corridor=corridor_interior, hall=hall_interior,
                culture=culture_interior, house=house_interior)


# ---------------------------------------------------------------------------
def powerhouse(w, b, ctx):
    """P01 turbine hall, first detailed pass (structure, machines, mezzanine control gallery)."""
    rng = ctx["rng"]
    x0, z0, x1, z1 = b["rect"]
    gy, C = 65, "light_gray_concrete"
    eave = gy + b["fh"]
    w.fill(x0, gy - 5, z0, x1, gy, z1, C)
    w.fill(x0, gy + 1, z0, x1, eave + 8, z1, "air")
    w.fill(x0, gy, z0, x1, gy, z1, "smooth_stone")
    for z in range(z0 + 3, z1, 6):
        w.fill(x0 + 1, gy, z, x1 - 1, gy, z, "polished_andesite")
    for y in range(gy + 1, eave + 1):
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                m = C if (y <= gy + 5 or x == x0 or z in (z0, z1)) else "smooth_stone"
                if x == x1 and (z - z0) % 5 in (2, 3) and gy + 6 <= y <= eave - 2 and z0 < z < z1:
                    m = "air" if rng.random() < 0.12 else "glass_pane[north=true,south=true]"
                w.set(x, y, z, m if rng.random() > 0.06 else ("stone" if m == C else m))
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                m = C if y <= gy + 7 else "smooth_stone"
                if (x - x0) % 5 in (2, 3) and gy + 8 <= y <= eave - 2 and x0 < x < x1:
                    m = "glass_pane[east=true,west=true]"
                w.set(x, y, z, m)
    w.fill(x0, eave + 1, z0, x1, eave + 1, z1, "smooth_stone")
    w.fill(x0 + 11, eave + 1, z0 + 3, x0 + 13, eave + 1, z1 - 3, "glass")           # roof light strip
    for _ in range(14):
        w.set(int(rng.integers(x0 + 11, x0 + 14)), eave + 1, int(rng.integers(z0 + 3, z1 - 2)), "air")
    for z in range(z0 + 3, z1, 6):
        w.fill(x0 + 1, eave, z, x1 - 1, eave, z, "polished_deepslate")
    for x in (x0 + 1, x1 - 1):                                                       # crane runway beams
        w.fill(x, eave - 4, z0 + 1, x, eave - 4, z1 - 1, "polished_deepslate")
    for z in (238, 240):
        w.fill(x0 + 6, eave - 3, z, x1 - 1, eave - 2, z, "yellow_terracotta")
    w.fill(331, eave - 3, 238, 333, eave - 2, 240, "cyan_terracotta")
    w.fill(332, eave - 9, 239, 332, eave - 4, 239, "chain[axis=y]")
    w.set(332, eave - 10, 239, "polished_deepslate")
    cx = 331
    for i, zu in enumerate(P.DAM["units_z"]):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                r2 = dx * dx + dz * dz
                if i == 2:                       # unit 3: stator pit open, overhaul never finished
                    if r2 <= 12:
                        w.fill(cx + dx, gy - 4, zu + dz, cx + dx, gy, zu + dz, "air")
                    elif r2 <= 20:
                        w.set(cx + dx, gy + 1, zu + dz, "iron_bars")
                    continue
                if r2 <= 18:
                    w.fill(cx + dx, gy + 1, zu + dz, cx + dx, gy + 3, zu + dz, "cyan_terracotta" if r2 > 10 else C)
                if r2 <= 10:
                    w.set(cx + dx, gy + 4, zu + dz, "light_gray_concrete")
                if r2 <= 2:
                    w.fill(cx + dx, gy + 5, zu + dz, cx + dx, gy + 6, zu + dz, "yellow_terracotta")
        if i != 2:
            w.set(cx, gy + 7, zu, "polished_deepslate")
    for dx in range(-3, 4):                      # rotor of unit 3 parked on the erection bay
        for dz in range(-3, 4):
            if dx * dx + dz * dz <= 10:
                w.fill(cx + 2 + dx, gy + 1, 253 + dz, cx + 2 + dx, gy + 2, 253 + dz, "waxed_exposed_copper")
    w.fill(cx + 2, gy + 3, 253, cx + 2, gy + 5, 253, "polished_deepslate")
    # mezzanine control gallery along the dam-side wall
    my = gy + 7
    w.fill(x0 + 1, my, z0 + 1, x0 + 5, my, z1 - 1, "smooth_stone")
    w.fill(x0 + 1, my + 5, z0 + 1, x0 + 5, my + 5, z1 - 1, "smooth_stone")
    w.fill(x0 + 5, my + 1, z0 + 1, x0 + 5, my + 4, z1 - 1, "smooth_stone")
    w.fill(x0 + 5, my + 2, z0 + 2, x0 + 5, my + 3, 249, "glass_pane[north=true,south=true]")
    for z in range(z0 + 6, z1, 6):
        w.fill(x0 + 5, gy + 1, z, x0 + 5, my + 4, z, C)
    for z in (214, 238):
        w.fill(x0 + 1, my + 1, z, x0 + 4, my + 4, z, "smooth_sandstone")
        w.fill(x0 + 3, my + 1, z, x0 + 3, my + 2, z, "air")
    w.fill(x0 + 2, my, 251, x0 + 3, my, z1 - 1, "air")                               # stair up from the erection bay
    for i in range(7):
        w.fill(x0 + 2, gy + 1 + i, z1 - 1 - i, x0 + 3, gy + 1 + i, z1 - 1 - i, "stone_brick_stairs[facing=north,half=bottom]")
    w.fill(x0 + 5, my + 1, 251, x0 + 5, my + 4, z1 - 1, "air")
    w.fill(x0 + 5, my + 1, 251, x0 + 5, my + 1, z1 - 1, "iron_bars[north=true,south=true]")
    props, cont = ctx["props"], ctx["containers"]
    for z in range(217, 236, 5):                 # control desks facing the glazing
        w.fill(x0 + 4, my + 1, z, x0 + 4, my + 1, z + 2, "smooth_stone_slab[type=top]")
        props.append(dict(asset="control_desk_a", pos=[x0 + 4, my + 1, z + 1], yaw=90, room="P01-control"))
    for z in range(216, 237, 2):                 # relay cabinets on the back wall
        w.fill(x0 + 1, my + 1, z, x0 + 1, my + 3, z, "light_gray_terracotta" if z % 4 else "cyan_terracotta")
        props.append(dict(asset="relay_cabinet_a", pos=[x0 + 1, my + 1, z], yaw=90, room="P01-control"))
    for z in range(240, 249, 2):
        w.fill(x0 + 1, my + 1, z, x0 + 1, my + 2, z, "iron_block")
        props.append(dict(asset="steel_locker_double", pos=[x0 + 1, my + 1, z], yaw=90, room="P01-staff"))
    for z in range(z0 + 2, 248, 3):              # switchgear line under the gallery
        w.fill(x0 + 1, gy + 1, z, x0 + 1, gy + 3, z + 1, "cyan_terracotta")
    for pos, tier in (((x0 + 3, my + 1, 236), "high"), ((x0 + 2, my + 1, 247), "mid"), ((x1 - 2, gy + 1, z0 + 2), "mid"),
                      ((x1 - 2, gy + 1, z1 - 2), "low"), ((cx, gy - 4, 234), "high")):
        w.set_be(*pos, "barrel[facing=up]", {"id": "minecraft:barrel"})
        cont.append(dict(id=f"CN_P01_{len(cont):02d}", pos=list(pos), block="minecraft:barrel", tier=tier, building="P01"))
    w.fill(x1, gy + 1, 251, x1, gy + 5, 256, "air")                                  # erection bay vehicle door
    w.fill(x1, gy + 1, 224, x1, gy + 2, 224, "air")                                  # personnel door, river side
    w.fill(x0, gy + 1, 249, x0, gy + 3, 251, "air")                                  # door to the dam gallery adit
    w.fill(x0, eave - 1, 211, x0, eave - 1, 246, "cyan_terracotta")
    for z in range(z0 + 4, z1, 9):
        if rng.random() < 0.6:
            w.set(x0 + 9, eave - 1, z, "lantern[hanging=true]")
    for z in (252, 255):                         # improvised barricade at the vehicle door
        w.fill(x1 - 1, gy + 1, z, x1 - 1, gy + 1, z + 1, "mud_bricks")
    return dict(floor_y=gy, top_y=eave + 1, units=4, unit_dismantled=3)


def batching_plant(w, b, ctx):
    x0, z0, x1, z1 = b["rect"]
    gy = int(np.percentile(ctx["Hi"][x0:x1 + 1, z0:z1 + 1], 60))
    w.fill(x0, gy, z0, x1, gy, z1, "smooth_stone")
    for x in (x0, x1):
        for z in (z0, z1):
            w.fill(x, gy + 1, z, x, gy + 9, z, "polished_deepslate")
    w.fill(x0, gy + 10, z0, x1, gy + 10, z1, "smooth_stone")
    for y in range(gy + 11, gy + 21):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    w.set(x, y, z, "light_gray_concrete" if (y - gy) % 5 else "smooth_stone")
    w.fill(x0, gy + 21, z0, x1, gy + 21, z1, "smooth_stone")
    w.fill(x0 + 4, gy + 5, z0 + 4, x1 - 4, gy + 9, z1 - 4, "cyan_terracotta")       # mixer hopper
    for k in range(3):                                                               # cement silos
        cxs, czs = x1 + 5, z0 + 1 + k * 5
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if dx * dx + dz * dz <= 5:
                    w.fill(cxs + dx, gy + 4, czs + dz, cxs + dx, gy + 17, czs + dz, "white_concrete" if (dx + dz) % 3 else "light_gray_concrete")
        w.fill(cxs, gy + 1, czs, cxs, gy + 3, czs, "polished_deepslate")
    for i in range(22):                                                              # inclined aggregate conveyor
        w.fill(x0 - 2 - i, gy + 11 - i // 2, z0 + 5, x0 - 2 - i, gy + 11 - i // 2, z0 + 6, "polished_deepslate")
    return dict(floor_y=gy, top_y=gy + 21)


def bridge(w, b, rng):
    x, y, hw = b["x"], b["y"], b["w"] // 2
    wid = w.bid("water[level=0]")
    for z in range(b["z0"], b["z1"] + 1):
        for xx in range(x - hw, x + hw + 1):
            w.set(xx, y, z, ("gray_concrete", "smooth_basalt", "polished_deepslate")[int(rng.integers(0, 3))])
            w.set(xx, y - 1, z, "smooth_stone" if abs(xx - x) != hw else "polished_deepslate")
        for xx in (x - hw, x + hw):
            w.set(xx, y + 1, z, "stone_brick_wall[north=low,south=low,up=true]")
    for z in range(b["z0"] + 4, b["z1"], 12):
        for xx in range(x - hw + 1, x + hw):
            for zz in (z, z + 1):
                yy = y - 2
                while yy > w.y0 and w.b[xx, zz, yy - w.y0] in (0, wid):
                    w.set(xx, yy, zz, "light_gray_concrete")
                    yy -= 1


def tank(w, t, ctx):
    cx, cz, r, h = t["cx"], t["cz"], t["r"], t["h"]
    gy = int(ctx["Hi"][cx, cz])
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d2 = dx * dx + dz * dz
            if d2 <= r * r + 2:
                edge = d2 > (r - 1) ** 2
                for y in range(gy + 1, gy + h + 1):
                    if edge or y == gy + h:
                        w.set(cx + dx, y, cz + dz, "white_concrete" if (y - gy) not in (1, 5) else "terracotta")
            elif d2 <= (r + 3) ** 2 and d2 > (r + 2) ** 2:
                w.set(cx + dx, gy + 1, cz + dz, "stone_bricks")
    w.fill(cx + r + 1, gy + 1, cz, cx + r + 1, gy + h, cz, "ladder[facing=east]")


def lattice(w, x, z, gy, h, arms=()):
    """Tapering lattice tower from wall posts and bars (pylon / relay mast)."""
    for y in range(gy + 1, gy + h + 1):
        t = (y - gy) / h
        s = 2 if t < 0.35 else (1 if t < 0.75 else 0)
        for dx in {-s, s}:
            for dz in {-s, s}:
                w.set(x + dx, y, z + dz, "andesite_wall[up=true]")
        if s and (y - gy) % 4 == 0:
            for d in range(-s + 1, s):
                w.set(x + d, y, z - s, "iron_bars[east=true,west=true]")
                w.set(x + d, y, z + s, "iron_bars[east=true,west=true]")
                w.set(x - s, y, z + d, "iron_bars[north=true,south=true]")
                w.set(x + s, y, z + d, "iron_bars[north=true,south=true]")
    for ay, half in arms:
        for d in range(-half, half + 1):
            if d:
                w.set(x, gy + ay, z + d, "iron_bars[north=true,south=true]")
        for d in (-half, half):
            w.fill(x, gy + ay - 2, z + d, x, gy + ay - 1, z + d, "chain[axis=y]")


def switchyard(w, ctx):
    rng = ctx["rng"]
    x0, z0, x1, z1 = next(p for p in P.PADS if p["id"] == "pad_switchyard")["rect"]
    gy = 72
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.set(x, gy, z, _pick(rng, [("gravel", .6), ("cobblestone", .2), ("coarse_dirt", .2)]))
            if x in (x0, x1) or z in (z0, z1):
                conn = "east=true,west=true" if z in (z0, z1) and x not in (x0, x1) else "north=true,south=true"
                if not (z == z1 and 458 <= x <= 462) and rng.random() > 0.04:
                    w.fill(x, gy + 1, z, x, gy + 2, z, f"iron_bars[{conn}]")
    for zrow in (198, 210, 222):                                                    # busbar gantries
        for x in range(x0 + 6, x1 - 16, 12):
            w.fill(x, gy + 1, zrow, x, gy + 8, zrow, "andesite_wall[up=true]")
        w.fill(x0 + 6, gy + 9, zrow, x1 - 22, gy + 9, zrow, "iron_bars[east=true,west=true]")
        for x in range(x0 + 9, x1 - 22, 6):
            w.fill(x, gy + 7, zrow, x, gy + 8, zrow, "chain[axis=y]")
            w.fill(x, gy + 1, zrow + 3, x, gy + 3, zrow + 3, "andesite_wall[up=true]")   # disconnector posts
            w.set(x, gy + 4, zrow + 3, "light_gray_concrete")
    burnt = 1
    for i, x in enumerate((x0 + 8, x0 + 22, x0 + 36)):                              # main transformers T1-T3
        body = "cyan_terracotta" if i != burnt else "black_concrete"
        w.fill(x, gy + 1, 228, x + 5, gy + 4, 231, body)
        w.fill(x + 1, gy + 5, 229, x + 4, gy + 5, 230, "polished_deepslate")
        for xx in (x + 1, x + 3, x + 5):
            w.fill(xx, gy + 5, 229, xx, gy + 7, 229, "andesite_wall[up=true]")
        w.fill(x, gy + 1, 232, x + 5, gy + 3, 232, "iron_bars[east=true,west=true]")   # radiator bank
        w.fill(x - 3, gy + 1, 226, x - 3, gy + 5, 233, "light_gray_concrete")       # blast wall
        if i == burnt:
            for _ in range(40):
                xx, zz = int(rng.integers(x - 3, x + 9)), int(rng.integers(224, 236))
                if w.get(xx, gy + 1, zz) == "minecraft:air":
                    w.set(xx, gy, zz, "coal_block" if rng.random() < 0.5 else "black_concrete")
    return dict(transformers=3, burnt_transformer="T2", gantry_rows=3)


def ruins(w, ctx):
    rng = ctx["rng"]
    mats = [("cobblestone", .4), ("mossy_cobblestone", .25), ("stone_bricks", .15), ("mud", .2)]
    for rid, (x0, z0, x1, z1), hmax in P.RUINS:
        gy = int(np.percentile(ctx["Hi"][x0:x1 + 1, z0:z1 + 1], 40))
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    h = int(rng.integers(0, hmax + 1)) if rng.random() < 0.85 else 0
                    if h:
                        v = w.box(x, gy - 2, z, x, gy + h, z)
                        v[...] = [w.bid(_pick(rng, mats)) for _ in range(v.shape[2])]
                elif rng.random() < 0.5:
                    w.set(x, gy + 1, z, "mud" if rng.random() < 0.7 else "packed_mud")
        if rng.random() < 0.6:
            w.fill(x0 + 1, gy + 1, z0 + 2, x1 - 1, gy + 1, z0 + 2, "stripped_spruce_log[axis=x]")
    c = P.CHURCH
    x0, z0, x1, z1 = c["nave"]
    gy = int(np.percentile(ctx["Hi"][x0:x1 + 1, z0:z1 + 1], 40))
    sb = [("stone_bricks", .5), ("cracked_stone_bricks", .2), ("mossy_stone_bricks", .2), ("cobblestone", .1)]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                h = 8 - int(rng.integers(0, 4))
                for y in range(gy - 2, gy + h + 1):
                    arch = x in (x0, x1) and (z - z0) % 5 in (2, 3) and gy + 3 <= y <= gy + 6
                    if not arch:
                        w.set(x, y, z, _pick(rng, sb))
            else:
                w.set(x, gy, z, _pick(rng, [("mud", .5), ("stone_bricks", .3), ("packed_mud", .2)]))
    tx0, tz0, tx1, tz1 = c["tower"]
    th = c["tower_h"]
    for y in range(gy - 2, gy + th + 1):
        for x in range(tx0, tx1 + 1):
            for z in range(tz0, tz1 + 1):
                if x in (tx0, tx1) or z in (tz0, tz1):
                    belfry = gy + th - 7 <= y <= gy + th - 4 and (tx0 + 1 < x < tx1 - 1 or tz0 + 1 < z < tz1 - 1)
                    low = y - gy < 12 and rng.random() < 0.3
                    if not belfry:
                        w.set(x, y, z, "mossy_stone_bricks" if low else _pick(rng, sb))
        if (y - gy) % 6 == 0 and y > gy:
            w.fill(tx0 + 1, y, tz0 + 1, tx1 - 1, y, tz1 - 1, "spruce_planks")
            w.set(tx0 + 1, y, tz0 + 1, "air")
    w.fill(tx0 + 1, gy + 1, tz0 + 1, tx0 + 1, gy + th - 6, tz0 + 1, "ladder[facing=east]")
    w.fill(tx0 + 3, gy + 1, tz1, tx0 + 3, gy + 2, tz1, "air")
    for i in range(3):                                                               # broken spire stump
        w.fill(tx0 + 1 + i, gy + th + 1 + i, tz0 + 1 + i, tx1 - 1 - i, gy + th + 1 + i, tz1 - 1 - i, "deepslate_tiles")
    w.fill(tx0 + 3, gy + th + 2, tz0 + 3, tx1, gy + th + 4, tz1, "air")
    w.set((tx0 + tx1) // 2, gy + th - 5, (tz0 + tz1) // 2, "bell[attachment=ceiling,facing=north]")
    w.set((tx0 + tx1) // 2, gy + th - 4, (tz0 + tz1) // 2, "spruce_planks")
    return dict(houses=len(P.RUINS), church_floor_y=gy)


def spruce(w, x, y, z, rng):
    T = int(rng.integers(6, 12))
    if not (3 <= x < w.sx - 3 and 3 <= z < w.sz - 3 and y + T + 2 < w.y0 + w.sy):
        return
    leaf, y0 = w.bid("spruce_leaves[persistent=true]"), w.y0
    rad = [0, 1, 1, 2, 1, 2, 2, 3, 2, 3, 3]
    for t in range(T - 2):
        r = rad[min(t, len(rad) - 1)]
        v = w.b[x - r:x + r + 1, z - r:z + r + 1, y + T - t - y0]
        dx, dz = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1), indexing="ij")
        v[(np.abs(dx) + np.abs(dz) <= r + (r >= 2)) & (v == 0)] = leaf
    w.b[x, z, y - y0:y + T - y0] = w.bid("spruce_log[axis=y]")


def birch(w, x, y, z, rng):
    T = int(rng.integers(5, 8))
    if not (3 <= x < w.sx - 3 and 3 <= z < w.sz - 3):
        return
    leaf, y0 = w.bid("birch_leaves[persistent=true]"), w.y0
    for dy, r in ((-2, 2), (-1, 2), (0, 1), (1, 1)):
        v = w.b[x - r:x + r + 1, z - r:z + r + 1, y + T + dy - y0]
        dx, dz = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1), indexing="ij")
        v[(dx * dx + dz * dz <= r * r + 1) & (v == 0)] = leaf
    w.b[x, z, y - y0:y + T - 1 - y0] = w.bid("birch_log[axis=y]")


def vegetation(w, ctx, occupied):
    rng, F = ctx["rng"], ctx["F"]
    y0 = w.y0
    top = w.surface()
    ids = np.take_along_axis(w.b, (top - y0)[:, :, None], 2)[:, :, 0]
    soil = np.isin(ids, [w.bid(n) for n in ("grass_block", "podzol", "coarse_dirt", "moss_block")])
    draw = (X < P.DAM["x_up"]) & (top <= P.LEVELS["reservoir_full"] + 1)
    ok = soil & (ctx["kind"] == 0) & (ctx["slope"] < 1.2) & ~occupied & ~draw & ~F["slide"]
    cand = ok & (rng.random((SX, SZ)) < np.where(F["hill"] > 0.5, 0.030, 0.0035))
    xs, zs = np.nonzero(cand)
    taken = np.zeros((SX, SZ), bool)
    n = {"spruce": 0, "birch": 0, "dead": 0, "stumps": 0}
    for i in rng.permutation(len(xs)):
        x, z = int(xs[i]), int(zs[i])
        if taken[max(x - 2, 0):x + 3, max(z - 2, 0):z + 3].any():
            continue
        taken[x, z] = True
        r, y = rng.random(), int(top[x, z]) + 1
        if r < 0.80:
            spruce(w, x, y, z, rng)
            n["spruce"] += 1
        elif r < 0.94:
            birch(w, x, y, z, rng)
            n["birch"] += 1
        else:
            w.b[x, z, y - y0:y + int(rng.integers(3, 7)) - y0] = w.bid("spruce_log[axis=y]")
            n["dead"] += 1
    # the Drawdown: stumps of the forest felled before flooding, dead brush
    bench = draw & (ctx["slope"] < 0.6) & (top > P.LEVELS["reservoir_now"] + 3) & (ctx["kind"] == 0) & ~occupied
    sx_, sz_ = np.nonzero(bench & (rng.random((SX, SZ)) < 0.006))
    for x, z in zip(sx_, sz_):
        if w.b[x, z, top[x, z] + 1 - y0] == 0:
            w.b[x, z, top[x, z] + 1 - y0:top[x, z] + 1 + int(rng.integers(1, 3)) - y0] = w.bid("stripped_spruce_log[axis=y]")
            n["stumps"] += 1
    top2 = w.surface()
    ids2 = np.take_along_axis(w.b, (top2 - y0)[:, :, None], 2)[:, :, 0]
    grassy = np.isin(ids2, [w.bid(k) for k in ("grass_block", "podzol", "moss_block")]) & (ctx["kind"] == 0) & ~occupied
    gx, gz = np.nonzero(grassy & (rng.random((SX, SZ)) < 0.10) & (top2 < w.y0 + w.sy - 2))
    kinds = np.where(rng.random(len(gx)) < 0.7, w.bid("short_grass"), w.bid("fern"))
    w.b[gx, gz, top2[gx, gz] + 1 - y0] = kinds
    n["ground_cover"] = int(len(gx))
    return n


def build_all(w, ctx):
    rng = ctx["rng"]
    ctx["props"], ctx["containers"] = [], []
    rep = {}
    # hard-standing on yards: the works pad is ballast and concrete, the square is paved
    soil = [w.bid(n) for n in ("grass_block", "podzol", "coarse_dirt", "moss_block", "dirt")]
    for pid, mats in (("pad_works", [("gravel", .45), ("cobblestone", .2), ("coarse_dirt", .2), ("smooth_stone", .15)]),
                      ("pad_square", [("smooth_stone", .7), ("polished_andesite", .2), ("cobblestone", .1)])):
        x0, z0, x1, z1 = next(p for p in P.PADS if p["id"] == pid)["rect"]
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                y = int(ctx["Hi"][x, z])
                if ctx["kind"][x, z] == 0 and w.b[x, z, y - w.y0] in soil:
                    w.set(x, y, z, _pick(rng, mats))
    for b in P.BRIDGES:
        bridge(w, b, rng)
    # rail tracks, buffer stop, stranded wagons
    for r in P.ROADS:
        if r["kind"] == "rail":
            (xa, z, y), (xb, _, _) = r["pts"][0], r["pts"][-1]
            for x in range(min(xa, xb), max(xa, xb) + 1):
                if w.get(x, y + 1, z) == "minecraft:air":
                    w.set(x, y + 1, z, "rail[shape=east_west]")
            w.fill(min(xa, xb) - 1, y + 1, z - 1, min(xa, xb) - 1, y + 2, z + 1, "polished_deepslate")
    for x, col in ((600, "brown_terracotta"), (613, "brown_terracotta"), (640, "green_terracotta"), (760, "gray_terracotta")):
        zz = 404 if x < 700 else 396
        w.fill(x, 70, zz - 1, x + 10, 72, zz + 1, col)
        w.fill(x + 1, 70, zz, x + 9, 71, zz, "air")
        w.fill(x + 4, 70, zz - 1, x + 5, 71, zz - 1, "air")
        w.fill(x, 69, zz, x + 10, 69, zz, "polished_deepslate")
    resolved, occupied = [], np.zeros((SX, SZ), bool)
    for p in P.PADS:
        if p["id"] in ("pad_switchyard", "pad_works", "pad_square", "pad_powerhouse"):
            x0, z0, x1, z1 = p["rect"]
            occupied[x0:x1 + 1, z0:z1 + 1] = True
    occupied |= ctx["qmask"]
    for b in P.BUILDINGS:
        x0, z0, x1, z1 = b["rect"]
        occupied[x0 - 3:x1 + 4, z0 - 5:z1 + 6] = True
        if b["style"] == "powerhouse":
            import slice_powerhouse as SP
            ctx["rep_slice"] = SP.build(w, ctx)
            ctx["containers"].extend(ctx["placements"].anchors.get("containers", []))
            sx0, sz0, sx1, sz1 = SP.SLICE_BOX
            occupied[sx0:sx1 + 1, sz0:sz1 + 1] = True
            info = dict(floor_y=SP.FL, top_y=SP.EAVE + 5, slice="M4 vertical slice")
        elif b["style"] == "batching_plant":
            info = batching_plant(w, b, ctx)
        else:
            f, gy, top, st = shell(w, b, ctx)
            info = dict(floor_y=gy, top_y=top)
            info.update(INTERIOR[st["interior"]](w, f, gy, b, st, rng))
        resolved.append(dict(id=b["id"], name=b["name"], style=b["style"], rect=list(b["rect"]), front=b["front"],
                             floors=b["floors"], storey_height=b["fh"], district=b["district"],
                             status="vertical slice (M4)" if b["id"] == "P01" else b["status"], **info))
        if "chimney" in b:
            cx, cz, h = b["chimney"]
            gy = int(ctx["Hi"][cx, cz])
            for y in range(gy + 1, gy + h + 1):
                band = "bricks" if y < gy + h - 12 else ("red_terracotta" if ((gy + h - y) // 3) % 2 else "white_concrete")
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        if dx or dz:
                            w.set(cx + dx, y, cz + dz, band)
    for t in P.TANKS:
        tank(w, t, ctx)
        occupied[t["cx"] - 8:t["cx"] + 9, t["cz"] - 8:t["cz"] + 9] = True
    rep["switchyard"] = switchyard(w, ctx)
    rep["ruins"] = ruins(w, ctx)
    ctx["church_gy"] = rep["ruins"]["church_floor_y"]
    for (x, z) in P.PYLONS:
        lattice(w, x, z, int(ctx["Hi"][x, z]), 26, arms=((20, 5), (25, 4)))
        occupied[x - 4:x + 5, z - 6:z + 7] = True
    m = P.LANDMARKS[0]
    lattice(w, m["x"], m["z"], int(ctx["Hi"][m["x"], m["z"]]), m["h"])
    occupied[m["x"] - 4:m["x"] + 5, m["z"] - 4:m["z"] + 5] = True
    # cordon chicane on the Valley Road
    for i, (x, z) in enumerate(((838, 277), (832, 271), (826, 269))):
        gy = int(ctx["Hi"][x, z])
        w.fill(x, gy + 1, z - 3, x, gy + 1, z + 1, "light_gray_concrete")
        w.set(x, gy + 2, z - 1, "yellow_concrete")
    rep["vegetation"] = vegetation(w, ctx, occupied)
    rep["buildings"] = len(resolved)
    rep["props_placed"] = len(ctx["props"])
    rep["containers_placed"] = len(ctx["containers"])
    ctx["buildings_resolved"] = resolved
    rep["slice"] = ctx.get("rep_slice")
    import gameplay as G
    ctx["gameplay"] = G.build(w, ctx)
    rep["gameplay_validation"] = ctx["gameplay"]["validation"]
    return rep
