"""WORLD-001 vertical slice: Varda HPP powerhouse, service annex, tailrace deck,
dam toe and service yard. Hand-authored with the zworld kit; deterministic.

Story told here (no text needed):
 - The surge flooded the ground floors to 1.5 m: silt, tide line at y 67, a
   flooded turbine gallery, driftwood against the tailrace deck.
 - Unit 3 was mid-overhaul: stator pit open, rotor on the erection bay, crane
   frozen above the pit with its lifting beam, runner dropped into the pit.
 - The control room was left mid-shift: logbook open, chair pushed back, two
   emergency lights still glowing from the battery room.
 - Holdouts barricaded the erection bay door: sandbags, cots, a campfire.

Levels: hall floor block y 65 (walk 66). Aux bay slabs y 69 / 73. Annex slabs
y 69 / 73 / roof 77. Turbine gallery floor y 58 (flooded part: floor 57, water 58).
"""
import math

import numpy as np

import plan as P
from zworld import kit as K
from zworld.kit import Placements, OPP
from zworld import wear, flora
from zworld.font import paint_text

HX0, HX1, HZ0, HZ1 = 318, 342, 204, 258          # machine hall walls
FL = 65                                           # hall floor block
EAVE = 84
AUX_X1 = 325                                      # aux bay east wall
AZ0 = 191                                         # annex north wall
UNITS = P.DAM["units_z"]                          # 212, 223, 234, 245
UX = 333                                          # unit axis
C = "light_gray_concrete"
SLICE_BOX = (296, 170, 362, 310)                  # x0, z0, x1, z1 handled here (vegetation etc.)


def _r(rng, a, b):
    return int(rng.integers(a, b + 1))


def _pick(rng, opts):
    return opts[int(rng.integers(0, len(opts)))]


# =================================================================== shell
def substructure(w):
    """Foundation mass under hall, annex and deck; clears the build volume."""
    w.fill(316, 50, 190, 352, 64, 262, C)
    w.fill(316, FL + 1, 190, 352, 100, 260, "air")
    w.fill(HX0, FL, AZ0, HX1, FL, HZ1, "polished_andesite")


def hall_walls(w, rng):
    for y in range(FL + 1, EAVE + 1):
        for z in range(HZ0, HZ1 + 1):
            for x in (HX0, HX1):
                w.set(x, y, z, C)
        for x in range(HX0, HX1 + 1):
            w.set(x, y, HZ1, C)
            if y > 77:
                w.set(x, y, HZ0, C)          # north gable above the annex roof
    # east facade: 6 m bays, pilaster + pier + 3-wide glazed strip, plinth, cornice
    for z in range(HZ0, HZ1 + 1):
        b = (z - HZ0) % 6
        if b == 0:
            w.fill(HX1 + 1, FL + 1, z, HX1 + 1, EAVE, z, C)                      # pilaster
            w.set(HX1 + 1, EAVE + 1, z, "smooth_stone_slab[type=bottom]")
        elif b in (2, 3, 4) and z < 250:
            for y in range(FL + 4, EAVE - 2):
                if (y - FL) % 4 == 0:
                    w.set(HX1, y, z, "polished_andesite")                       # steel transom band
                else:
                    w.set(HX1, y, z, "light_gray_stained_glass_pane" if rng.random() < 0.55 else "glass_pane")
        w.set(HX1 + 1, FL + 3, z, "polished_andesite_slab[type=top]") if b else None   # plinth cap
    w.fill(HX1 + 1, EAVE - 1, HZ0, HX1 + 1, EAVE, HZ1, "smooth_stone")                  # cornice
    # south gable: clerestory and fan opening above the erection bay
    for x in range(HX0 + 2, HX1 - 1):
        if (x - HX0) % 4 in (1, 2):
            w.fill(x, 76, HZ1, x, 81, HZ1, "light_gray_stained_glass_pane")
    w.fill(331, 70, HZ1, 334, 72, HZ1, "air")
    # pilasters on the west wall exterior (visible from the dam toe) and inner corbels for the crane runway
    for z in range(HZ0, HZ1 + 1, 6):
        w.fill(HX0 - 1, 78, z, HX0 - 1, EAVE, z, C)
        for x, f in ((HX0 + 1, "west"), (HX1 - 1, "east")):
            if x == HX1 - 1 and (249 <= z <= 257 or z in (HZ0, HZ1)):
                continue
            w.set(x, 76, z, f"stone_brick_stairs[facing={f},half=top]")
            w.fill(x, 66 if x > HX0 + 1 else 74, z, x, 75, z, C)                  # engaged column
    # erection bay vehicle door (east) with half-lowered roller shutter
    w.fill(HX1, FL + 1, 250, HX1 + 1, FL + 6, 256, "air")
    w.fill(HX1, FL + 7, 249, HX1 + 1, FL + 7, 257, "polished_deepslate")
    for z in range(250, 257):
        for y in (FL + 5, FL + 6):
            w.set(HX1, y, z, "iron_trapdoor[facing=east,half=top,open=true]")
        if z in (252, 253):
            w.set(HX1, FL + 4, z, "iron_trapdoor[facing=east,half=top,open=true]")   # bent slats hanging lower
    # personnel door east, door to the dam adit west (iron door in a concrete frame)
    K.door(w, HX1, FL + 1, 225, "east", "iron_door", "left", False)
    w.fill(HX0, FL + 1, 249, HX0, FL + 3, 251, C)
    K.door(w, HX0, FL + 1, 250, "east", "iron_door", "right", True)


def roof(w, rng):
    top = EAVE + 1
    # trusses every 6 m (with the columns): bottom chord, posts and diagonals
    for z in range(HZ0 + 6, HZ1, 6):
        w.fill(HX0 + 1, 82, z, HX1 - 1, 82, z, "polished_deepslate")
        for x in range(HX0 + 1, HX1):
            k = (x - HX0) % 4
            if k == 0:
                w.fill(x, 83, z, x, 84, z, "polished_deepslate_wall")
            elif k == 2:
                w.set(x, 83, z, "chain[axis=y]")
        for z2 in range(z - 5, z):                    # purlins between trusses
            for x in (HX0 + 5, HX0 + 12, HX1 - 5):
                w.set(x, 84, z2, "polished_deepslate_slab[type=top]")
    roofm = [("gray_concrete", .55), ("smooth_basalt", .25), ("cobbled_deepslate", .1), ("gray_terracotta", .1)]
    for x in range(HX0, HX1 + 2):
        for z in range(HZ0, HZ1 + 1):
            r, acc, m = rng.random(), 0, roofm[0][0]
            for n, p in roofm:
                acc += p
                if r < acc:
                    m = n
                    break
            w.set(x, top, z, m)
    for x in range(HX0, HX1 + 2):                     # parapet
        w.set(x, top + 1, HZ0, "smooth_stone_slab[type=bottom]")
        w.set(x, top + 1, HZ1, "smooth_stone_slab[type=bottom]")
    for z in range(HZ0, HZ1 + 1):
        w.set(HX0, top + 1, z, "smooth_stone_slab[type=bottom]")
        w.set(HX1 + 1, top + 1, z, "smooth_stone_slab[type=bottom]")
    # roof monitor (clerestory lantern) along the ridge
    mx0, mx1 = 327, 336
    w.fill(mx0 + 1, top, HZ0 + 2, mx1 - 1, top, HZ1 - 2, "air")
    for z in range(HZ0 + 2, HZ1 - 1):
        for x in (mx0, mx1):
            w.set(x, top + 1, z, "polished_andesite")
            w.fill(x, top + 2, z, x, top + 3, z, "light_gray_stained_glass_pane" if z % 3 else "polished_deepslate")
        w.fill(mx0, top + 4, z, mx1, top + 4, z, "smooth_stone_slab[type=bottom]" if z % 4 else "smooth_stone")
    w.fill(mx0, top + 1, HZ0 + 2, mx1, top + 3, HZ0 + 2, "polished_andesite")
    w.fill(mx0, top + 1, HZ1 - 2, mx1, top + 3, HZ1 - 2, "polished_andesite")
    # storm damage over unit 3: a monitor roof bay gone, sheet edge hanging, debris below
    w.fill(mx0 + 2, top + 4, 231, mx1 - 3, top + 4, 236, "air")
    w.fill(mx1, top + 2, 230, mx1, top + 3, 237, "air")
    w.set(mx0 + 3, top + 3, 236, "polished_deepslate_slab[type=top]")
    # roof plant: vents, a hatch, a stub mast
    for (x, z) in ((321, 210), (321, 222), (339, 240), (339, 214)):
        w.set(x, top + 1, z, "waxed_copper_grate")
        w.set(x, top + 2, z, "polished_deepslate_slab[type=bottom]")
    w.set(340, top, 251, "iron_trapdoor[facing=north,half=top,open=false]")


def crane(w, P):
    """Bridge crane frozen over unit 3 with its lifting beam lowered into the pit."""
    for x in (HX0 + 1, HX1 - 1):
        w.fill(x, 77, HZ0 + 1, x, 77, HZ1 - 1, "polished_deepslate")
        w.fill(x, 78, HZ0 + 1, x, 78, HZ1 - 1, "rail[shape=north_south]")
    for z in (232, 236):
        w.fill(HX0 + 1, 79, z, HX1 - 1, 79, z, "yellow_terracotta")
        w.fill(HX0 + 2, 78, z, HX1 - 2, 78, z, "yellow_terracotta")
    for x in (HX0 + 1, HX1 - 1):
        w.fill(x, 79, 232, x, 79, 236, "yellow_terracotta")
    w.fill(331, 80, 233, 335, 80, 235, "cyan_terracotta")             # trolley
    w.fill(332, 81, 233, 334, 81, 235, "cyan_terracotta")
    w.fill(HX1 - 3, 75, 232, HX1 - 2, 77, 233, "cyan_terracotta")      # operator cab
    w.fill(HX1 - 3, 76, 231, HX1 - 2, 76, 231, "light_gray_stained_glass_pane")
    w.fill(333, 64, 234, 333, 79, 234, "chain[axis=y]")                # hoist rope into the pit
    w.set(333, 63, 234, "heavy_core")
    w.fill(330, 62, 234, 336, 62, 234, "polished_deepslate")           # lifting beam
    for x in (330, 336):
        w.set(x, 61, 234, "chain[axis=y]")
    K.hazard(w, [(x, 79, 232) for x in range(HX0 + 2, HX1 - 1)], "yellow_terracotta", "black_terracotta", 2)


# ============================================================== machinery
def generator(w, P, z, rng, n):
    """Generator housing with exciter, handrail, ladder, governor cabinet."""
    for y, r_out, st in ((66, 5.2, "polished_andesite"), (67, 4.4, "green_terracotta"), (68, 4.4, "green_terracotta"),
                         (69, 4.4, "green_terracotta")):
        K.ring(w, UX, y, z, r_out, -1, st)
    K.ring(w, UX, 66, z, 4.6, -1, "gray_concrete")
    K.ring(w, UX, 70, z, 4.4, -1, "white_terracotta")
    K.ring(w, UX, 71, z, 4.4, 3.4, "iron_bars")
    K.ring(w, UX, 71, z, 1.7, -1, "green_terracotta")
    K.ring(w, UX, 72, z, 1.7, -1, "green_terracotta")
    K.ring(w, UX, 73, z, 1.2, -1, "polished_deepslate")
    w.set(UX, 74, z, "lightning_rod[facing=up]")
    for zz in (z - 1, z + 1):                                          # inspection windows in the barrel
        w.set(UX - 4, 68, zz, "tinted_glass")
    w.set(UX - 4, 71, z, "air")
    w.fill(UX - 5, 66, z, UX - 5, 70, z, "ladder[facing=west]")
    K.hazard(w, [(UX - 5, 65, z + d) for d in (-3, -2, -1, 0, 1, 2, 3)])
    # governor cabinet + oil pipe to the unit (west walkway side)
    gx, gz = 327, z - 3
    w.fill(gx, 66, gz, gx, 67, gz, "green_terracotta")
    w.set(gx, 68, gz, "white_terracotta")
    w.set(gx + 1, 66, gz, "iron_trapdoor[facing=east,half=bottom,open=true]")
    w.set(gx + 1, 67, gz, "lever[face=wall,facing=east,powered=false]")
    P.add("governor_cabinet_a", (gx + .5, 66, gz + .5), 270, room=f"P01-hall-G{n}", fallback=[(gx, 66, gz), (gx, 67, gz), (gx, 68, gz)])
    for x in range(gx, UX - 3):
        w.set(x, 65, gz + 1, "iron_trapdoor[facing=north,half=top,open=false]")   # pipe trench cover
    P.add("sign_unit_g%d" % n, (HX0 + 0.5 + 0.5, 75.5, z + .5), 270, room="P01-hall", mount="wall", fallback=[])


def g3_dismantled(w, P, rng):
    z = 234
    K.ring(w, UX, FL, z, 4.2, -1, "air")                               # open stator pit
    K.ring(w, UX, 66, z, 5.6, 4.6, "iron_bars")
    for d in (-5, 5):
        w.set(UX + d, 66, z, "yellow_concrete")
        w.set(UX, 66, z + d, "black_concrete")
    w.set(UX - 5, 66, z, "air")                                        # gap where the ladder goes down
    w.fill(UX - 4, 59, z, UX - 4, 64, z, "ladder[facing=east]")
    w.fill(UX - 5, 59, z, UX - 5, 64, z, C)
    # stator segments stacked on timber by the west walkway
    for i, zz in enumerate((226, 229)):
        w.fill(327, 66, zz, 328, 66, zz + 1, "stripped_spruce_log[axis=z]")
        w.fill(327, 67, zz, 328, 67 + (i == 0), zz + 1, "waxed_weathered_cut_copper")
        w.set(327, 68, zz, "green_terracotta_slab" if False else "green_terracotta")
    K.sign(w, UX - 6, 67, z + 1, "west", ["UNIT 3", "OUT OF", "SERVICE", "do not start"], wood="spruce")
    P.add("sign_unit_g3", (HX0 + 1.0, 75.5, z + .5), 270, room="P01-hall", mount="wall")
    P.add("sign_hv_danger", (UX - 5.5, 67.5, z + 1.5), 90, room="P01-hall", mount="wall")


def erection_bay(w, P, rng):
    """Unit 3 rotor on cribbing, crates, the holdouts' barricade and camp."""
    cx, cz = 333, 253
    w.fill(cx - 3, 66, cz - 1, cx + 3, 66, cz + 1, "stripped_oak_log[axis=x]")
    for dy, r in ((67, 3.2), (68, 3.2)):
        K.ring(w, cx, dy, cz, r, -1, "waxed_exposed_copper")
    K.ring(w, cx, 69, cz, 1.6, -1, "polished_deepslate")
    for d in range(-3, 4):
        w.set(cx + d, 69, cz, "polished_deepslate")
        w.set(cx, 69, cz + d, "polished_deepslate")
    # barricade inside the vehicle door: sandbags, crates, a cut-down drum
    for z in range(250, 257):
        w.set(HX1 - 1, 66, z, "mud_brick_slab[type=double]" if z not in (253,) else "air")
        if z in (250, 251, 255, 256):
            w.set(HX1 - 1, 67, z, "mud_brick_slab[type=bottom]")
    for (x, z) in ((339, 250), (339, 251), (340, 256)):
        w.set(x, 66, z, "composter")
        P.add("crate_wooden_a", (x + .5, 66, z + .5), 90 * (x % 2), room="P01-erection-bay", fallback=[(x, 66, z)])
    P.add("crate_wooden_a_open", (338.5, 66, 256.5), 180, room="P01-erection-bay", fallback=[])
    # camp: cots, fire in a drum, supplies
    K.bed(w, P, 327, 66, 255, "west", "brown", room="P01-erection-bay")
    K.bed(w, P, 327, 66, 253, "west", "gray", room="P01-erection-bay")
    w.set_be(329, 66, 251, "campfire[facing=north,lit=true,signal_fire=false]", {"id": "minecraft:campfire"})
    w.set(330, 66, 251, "cauldron")
    K.chair(w, P, 330, 66, 250, "west", room="P01-erection-bay")
    w.set(328, 66, 250, "barrel[facing=up,open=true]")
    K.container(w, P, "CN_P01_CAMP", (327, 66, 257), "chest[facing=north,type=single]", tier=3, room="P01-erection-bay",
                tags=["provisions", "ammo"])
    K.sign(w, HX1 - 1, 67, 253, "west", ["KEEP OUT", "", "we are", "armed"], wood="spruce")
    P.add("cable_reel_wood_a", (319.5, 66, 257.0), 0, room="P01-erection-bay", fallback=[(319, 66, 257)])
    w.set(319, 66, 257, "stripped_spruce_log[axis=x]")
    P.add("oil_purifier_cart_a", (330.5, 66, 257.5), 30, room="P01-erection-bay", fallback=[(330, 66, 257)])
    w.set(330, 66, 257, "blast_furnace[facing=east,lit=false]")
    K.drums(w, P, [(341, 66, 249), (340, 66, 249), (341, 67, 249)], room="P01-erection-bay")
    P.add("pallet_cement_sacks_a", (336.5, 66, 257.0), 0, room="P01-erection-bay", fallback=[(336, 66, 257)])
    w.set(336, 66, 257, "packed_mud")
    P.add("gas_cylinder_group_a", (341.0, 66, 251.5), 270, room="P01-erection-bay", mount="wall", fallback=[])
    P.anchors["boss_camp"] = [329, 66, 252]


def turbine_level(w, P, rng):
    """Gallery under the generator floor: casings, shafts, penstock ends; north half flooded."""
    w.fill(HX0 + 1, 57, HZ0 + 1, HX1 - 1, 64, HZ1 - 1, C)
    gx0, gx1 = 338, 340                                              # gallery corridor
    w.fill(gx0, 59, 206, gx1, 64, 256, "air")
    w.fill(gx0, 58, 206, gx1, 58, 256, "smooth_stone")
    for i, z in enumerate(UNITS):
        K.ring(w, UX, 59, z, 3.2, -1, "air")
        for y in range(59, 65):
            K.ring(w, UX, y, z, 3.2, -1, "air")
        for y in (59, 60, 61, 62):
            K.ring(w, UX, y, z, 4.6, 3.2, "cyan_terracotta")         # spiral casing
        K.ring(w, UX, 58, z, 3.2, -1, "smooth_stone")
        if i != 2:
            w.fill(UX, 59, z, UX, 64, z, "polished_basalt[axis=y]")  # shaft
            K.ring(w, UX, 59, z, 1.8, 0.5, "iron_block")              # head cover
            for dx in (-2, 2):
                w.set(UX + dx, 61, z, "green_terracotta")             # servomotors
                w.set(UX + dx, 62, z, "lightning_rod[facing=up]")
        else:
            for (dx, dz) in ((0, 0), (1, 0), (0, 1), (-1, 1), (1, -1)):
                w.set(UX + dx, 59, z + dz, "waxed_weathered_cut_copper")   # dropped runner
            w.set(UX + 1, 60, z, "waxed_weathered_cut_copper_slab[type=bottom]")
        # inspection ladder from the gallery over the casing
        w.fill(gx0, 59, z, gx0, 62, z, "ladder[facing=east]")
        w.set(gx0 - 1, 63, z, "air")
        w.set(gx0 - 1, 64, z, "air")
        w.fill(gx0 - 1, 59, z, gx0 - 1, 62, z, "cyan_terracotta")
        # penstock end entering the casing from the west
        for x in range(HX0 + 1, UX - 4):
            for dz in range(-2, 3):
                for dy in range(-2, 3):
                    if dz * dz + dy * dy <= 5:
                        w.set(x, 61 + dy, z + dz, "cyan_terracotta" if (x - HX0) % 3 else "polished_deepslate")
        w.set(gx1, 64, z - 3, "waxed_oxidized_copper_bulb[lit=false]")
    # lowered flooded zone in the north: floor 57, water 58
    for x in range(gx0, gx1 + 1):
        for z in range(206, 230):
            w.set(x, 57, z, "mud" if rng.random() < 0.5 else "smooth_stone")
            w.set(x, 58, z, "water[level=0]")
    for z in UNITS[:2]:
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz <= 10 and w.get(UX + dx, 59, z + dz) == "minecraft:air":
                    w.set(UX + dx, 57, z + dz, "mud")
                    w.set(UX + dx, 58, z + dz, "water[level=0]")
    # cross passage under the erection bay and stair up at its west end
    w.fill(322, 59, 256, gx1, 64, 257, "air")
    w.fill(322, 58, 256, gx1, 58, 257, "smooth_stone")
    for i, z in enumerate(range(251, 257)):
        w.fill(322, 59, z, 323, 64, z, "air")
        w.fill(322, 64 - i, z, 323, 64 - i, z, "polished_andesite_stairs[facing=north,half=bottom]")
        if 63 - i >= 58:
            w.fill(322, 58, z, 323, 63 - i, z, C)
    # gallery details: cable tray at the ceiling, pipe on the east wall, drainage grates
    for z in range(206, 249, 1):
        w.set(gx1, 64, z, "iron_trapdoor[facing=north,half=top,open=false]")
        if z % 2 == 0:
            P.add("cable_tray_straight_2m", (gx1 + .5, 64.8, z), 180, room="P01-turbine-gallery", mount="linear",
                  fallback=[(gx1, 64, z), (gx1, 64, z + 1)])
    for z in range(206, 256):
        w.set(gx1, 63, z, "andesite_wall")
    for z in range(232, 249, 4):
        w.set(gx0 + 1, 58, z, "iron_trapdoor[facing=north,half=top,open=false]")
    P.room("P01-turbine-gallery", "Turbine gallery", "inspection gallery under the generator floor",
           (gx0, 206, gx1, 256), 58, "P01", story="north half flooded; unit 3 runner dropped into its pit", light="none")
    P.anchors["turbine_gallery"] = [339, 59, 240]
    P.anchors["g3_pit_bottom"] = [331, 59, 234]


# ================================================================ aux bay
def aux_bay(w, P, rng):
    x0, x1 = HX0 + 1, AUX_X1
    w.fill(x1, 66, 205, x1, 72, 248, C)                               # aux east wall
    w.fill(x0, 69, 205, x1, 69, 248, "smooth_stone")
    w.fill(x0, 73, 205, x1, 73, 248, "smooth_stone")
    w.fill(x0 + 1, 69, 206, x1 - 1, 69, 247, "polished_andesite")
    # --- ground level rooms ----------------------------------------------
    for z in (216, 229, 241):
        w.fill(x0, 66, z, x1 - 1, 68, z, C)
    # switchgear room z 205-215
    P.room("P01-switchgear", "6 kV switchgear room", "station service switchgear", (x0, 205, x1 - 1, 215), FL, "P01",
           story="breaker 6 racked out and left on the floor", light="none")
    for z in range(206, 215):
        K.cabinet_column(w, P, x0, 66, z, "east", h=3, body="green_terracotta", room="P01-switchgear",
                         asset="switchgear_panel_a", rng=rng)
    for z in range(206, 215):
        w.set(x0 + 2, FL, z, "iron_trapdoor[facing=north,half=top,open=false]")         # cable trench
    w.set(x0 + 3, 66, 210, "iron_block")                                               # racked-out breaker truck
    w.set(x0 + 3, 67, 210, "heavy_weighted_pressure_plate")
    w.fill(x1, 66, 213, x1, 67, 213, "air")
    K.door(w, x1, 66, 213, "east", "iron_door", "left", True)
    K.sign(w, x1 + 1, 68, 213, "east", ["DANGER", "6 kV", "authorised", "staff only"], wood="dark_oak")
    P.add("sign_no_entry_authorised", (x1 + 1.0, 67.6, 213.5), 270, room="P01-hall", mount="wall")
    P.add("fire_extinguisher_wall_a", (x0 + 5.0, 66, 205.5 + 0.5), 0, room="P01-switchgear", mount="wall")
    # workshop z 217-228, open to the hall through wide openings
    P.room("P01-workshop", "Maintenance workshop", "turbine maintenance workshop", (x0, 217, x1 - 1, 228), FL, "P01",
           story="bearing shells from unit 3 laid out on the bench", light="window")
    w.fill(x1, 66, 219, x1, 68, 226, "air")
    w.fill(x1, 68, 218, x1, 68, 227, "polished_deepslate")
    K.workbench(w, P, x0, 66, 218, "east", length=3, room="P01-workshop")
    K.workbench(w, P, x0, 66, 223, "east", length=3, room="P01-workshop")
    w.set(x0 + 2, 66, 227, "stonecutter[facing=east]")                                 # lathe
    w.set(x0 + 3, 66, 227, "chipped_anvil[facing=north]")
    w.set(x0 + 1, 66, 227, "polished_deepslate")
    P.add("tool_cabinet_a", (x0 + 0.5, 66, 221.5), 270, room="P01-workshop", fallback=[(x0, 66, 221), (x0, 67, 221)])
    w.fill(x0, 66, 221, x0, 67, 221, "dark_oak_planks")
    K.container(w, P, "CN_P01_WORKSHOP", (x0, 66, 228), "barrel[facing=east,open=false]", tier=2, room="P01-workshop",
                tags=["tools", "industrial"])
    P.add("gas_cylinder_group_a", (x0 + 4.0, 66, 228.0 + 1.0), 0, room="P01-workshop", mount="wall")
    P.add("crate_wooden_a", (x0 + 4.5, 66, 218.5), 90, room="P01-workshop", fallback=[(x0 + 4, 66, 218)])
    w.set(x0 + 4, 66, 218, "composter")
    # stores z 230-240
    P.room("P01-stores", "Spares store", "spare parts store", (x0, 230, x1 - 1, 240), FL, "P01",
           story="shelves half emptied; a ledger of what was taken", light="none")
    for xr in (x0, x0 + 3):
        K.shelf_rack(w, P, xr, 66, 231, "south", 4, levels=3, room="P01-stores", rng=rng, loaded=True)
        K.shelf_rack(w, P, xr, 66, 236, "south", 4, levels=3, room="P01-stores", rng=rng, loaded=xr == x0)
    w.fill(x1, 66, 235, x1, 67, 235, "air")
    K.container(w, P, "CN_P01_STORES", (x0 + 5, 66, 240), "barrel[facing=up,open=false]", tier=2, room="P01-stores",
                tags=["industrial", "electronics"])
    # stair core z 242-248, door from the hall
    w.fill(x1, 66, 243, x1, 67, 244, "air")
    # --- mezzanine rooms ---------------------------------------------------
    for z in (210, 229, 235, 241):
        w.fill(x0, 70, z, x1 - 1, 72, z, C)
        w.fill(x1 - 2, 70, z, x1 - 2, 71, z, "air")                                   # enfilade doors
    # relay room 205-209
    P.room("P01-relay", "Relay room", "protection relays", (x0, 205, x1 - 1, 209), 69, "P01", light="none")
    for z in range(205, 210):
        K.cabinet_column(w, P, x0, 70, z, "east", h=3, body="green_terracotta", room="P01-relay", asset="relay_cabinet_a",
                         rng=rng)
    for z in (206, 208):
        K.cabinet_column(w, P, x1 - 1, 70, z, "west", h=2, body="green_terracotta", room="P01-relay",
                         asset="relay_cabinet_a", rng=rng)
    # control room 211-228, glazed toward the hall
    P.room("P01-control", "Unit control room", "unit control and dispatch", (x0, 211, x1 - 1, 228), 69, "P01",
           story="left mid-shift: logbook open, chair pushed back, emergency lights still on", light="emergency")
    for z in range(211, 229):
        w.set(x1, 70, z, "polished_andesite")
        w.fill(x1, 71, z, x1, 72, z, "glass_pane" if z % 5 else "polished_andesite")
    # mimic board on the west wall
    for z in range(212, 228):
        w.set(x0, 72, z, "white_terracotta")
        w.set(x0, 71, z, "green_terracotta")
        w.set(x0, 70, z, "green_terracotta")
    for i, z in enumerate((213, 217, 221, 225)):          # one generator symbol per unit, unit 3 red
        w.set(x0, 71, z, "red_concrete" if i == 2 else "lime_terracotta")
        w.set(x0, 70, z, "yellow_terracotta")
        w.set(x0 + 1, 71, z, "polished_blackstone_button[face=wall,facing=east,powered=false]")
    for z in range(212, 228, 3):
        w.set(x0 + 1, 72, z, "stone_button[face=wall,facing=east,powered=false]")
    # operator desks facing the glazing
    for z in (213, 217, 221, 225):
        w.set(x1 - 1, 70, z, "smooth_sandstone_stairs[facing=east,half=bottom]")
        w.set(x1 - 1, 70, z + 1, "smooth_sandstone_stairs[facing=east,half=bottom]")
        P.add("control_desk_a", (x1 - 0.5, 70, z + 1.0), 90, room="P01-control",
              fallback=[(x1 - 1, 70, z), (x1 - 1, 70, z + 1)])
    K.chair(w, P, x1 - 2, 70, 214, "east", room="P01-control", asset="chair_office_a", mat="dark_oak")
    K.chair(w, P, x1 - 3, 70, 219, "south", room="P01-control", asset="chair_office_a", mat="dark_oak")  # pushed back
    # shift supervisor's desk: the logbook scene
    K.desk(w, P, x0 + 2, 70, 226, "north", length=2, room="P01-control", clutter="desk_clutter_set_a")
    K.chair(w, P, x0 + 2, 70, 225, "south", room="P01-control", asset="chair_office_a", mat="dark_oak")
    K.container(w, P, "CN_P01_SHIFTDESK", (x0 + 4, 70, 227), "chest[facing=north,type=single]", tier=4, room="P01-control",
                tags=["documents", "keys"])
    K.sign(w, x0 + 1, 71, 228, "north", ["SHIFT LOG", "do not", "remove from", "control room"], wood="dark_oak")
    P.anchors["logbook"] = [x0 + 2, 71, 226]
    for z in (215, 224):
        w.set(x0 + 3, 72, z, "waxed_oxidized_copper_bulb[lit=true]")                    # emergency lights
        P.add("lamp_bulkhead_wall_a", (x0 + 3.5, 73.0, z + .5), 0, room="P01-control", mount="ceiling",
              caps=("static_mesh", "pbr_orm", "emissive"), fallback=[(x0 + 3, 72, z)])
    P.add("sign_control_room", (x1 + 1.0, 72.4, 220.0), 270, room="P01-hall", mount="wall")
    # shift engineer's office 230-234
    P.room("P01-office", "Shift engineer's office", "office", (x0, 230, x1 - 1, 234), 69, "P01", light="none")
    K.desk(w, P, x0 + 1, 70, 232, "east", length=2, room="P01-office")
    K.chair(w, P, x0 + 2, 70, 232, "west", room="P01-office", asset="chair_office_a", mat="dark_oak")
    for z in (230, 231):
        w.fill(x1 - 1, 70, z, x1 - 1, 71, z, "light_gray_terracotta")
        P.add("filing_cabinet_a", (x1 - 0.5, 70, z + .5), 90, room="P01-office", fallback=[(x1 - 1, 70, z), (x1 - 1, 71, z)])
    K.container(w, P, "CN_P01_SAFE", (x0, 70, 234), "barrel[facing=east,open=false]", tier=5, room="P01-office",
                tags=["valuables", "safe"])
    w.set(x0, 71, 234, "iron_block")
    # staff room 236-240
    P.room("P01-staff", "Staff room", "mess / rest room", (x0, 236, x1 - 1, 240), 69, "P01",
           story="kettle on the table, a coat still on the hook", light="window")
    K.table(w, P, x0 + 2, 70, 238, 2, "east", room="P01-staff")
    for (cx, cz, f) in ((x0 + 2, 237, "south"), (x0 + 3, 239, "north"), (x0 + 1, 238, "east")):
        K.chair(w, P, cx, 70, cz, f, room="P01-staff")
    w.set(x0 + 3, 71, 238, "decorated_pot[facing=north]")
    K.locker_row(w, P, x0, 70, 236, "east", 1, room="P01-staff", rng=rng)
    for z in range(236, 241):
        w.fill(x1, 71, z, x1, 71, z, "glass_pane")
    P.add("bench_wood_a", (x1 - 1.0, 70, 238.5), 90, room="P01-staff", fallback=[])
    # aux roof walkway with railing over the hall
    for z in range(205, 249):
        w.set(x1, 74, z, "iron_bars")
    w.fill(x0, 66, 249, x1, 72, 249, C)
    w.fill(x0 + 2, 66, 249, x0 + 3, 67, 249, "air")
    w.fill(x0 + 1, 71, 249, x0 + 4, 71, 249, "glass_pane")
    # cable tray along the hall face of the aux bay at y 68
    for z in range(205, 249):
        if w.get(x1 + 1, 68, z) == "minecraft:air":
            w.set(x1 + 1, 68, z, "iron_trapdoor[facing=north,half=bottom,open=false]")
        if z % 2 == 1 and z < 247:
            P.add("cable_tray_straight_2m", (x1 + 1.5, 68.2, z), 180, room="P01-hall", mount="linear",
                  fallback=[(x1 + 1, 68, z), (x1 + 1, 68, z + 1)])


def aux_stairs(w):
    from structures import Frame, stairs
    f = Frame((HX0 + 1, 242, AUX_X1 - 1, 248), "E")
    stairs(w, f, 1, 0, FL, 3, 4)


# ================================================================ annex
def annex(w, P, rng):
    from structures import Frame, stairs
    x0, x1, z0, z1 = HX0, HX1, AZ0, HZ0
    brick = [("bricks", .82), ("granite", .1), ("terracotta", .08)]

    def bm():
        r, a = rng.random(), 0
        for n, p in brick:
            a += p
            if r < a:
                return n
        return "bricks"
    for y in range(FL + 1, 78):
        for x in range(x0, x1 + 1):
            for z in (z0,):
                w.set(x, y, z, bm())
        for z in range(z0, z1):
            for x in (x0, x1):
                w.set(x, y, z, bm())
    for y in (69, 73, 77):
        w.fill(x0, y, z0, x1, y, z1 - 1, "smooth_stone")
        w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, "polished_andesite" if y < 77 else "gray_concrete")
    for x in range(x0, x1 + 1):                                         # parapet + floor bands outside
        w.set(x, 78, z0, "smooth_stone_slab[type=bottom]")
    for z in range(z0, z1 + 1):
        w.set(x0, 78, z, "smooth_stone_slab[type=bottom]")
        w.set(x1, 78, z, "smooth_stone_slab[type=bottom]")
    w.fill(x0, 66, z0, x1, 66, z0, "stone_bricks")
    for z in range(z0, z1):
        w.set(x0, 66, z, "stone_bricks")
        w.set(x1, 66, z, "stone_bricks")
    # windows: ribbon bands per floor on north and east
    for base in (66, 70, 74):
        for x in range(x0 + 1, x1):
            if (x - x0) % 4 in (1, 2) and not (329 <= x <= 332 and base == 66):
                w.fill(x, base + 1, z0, x, base + 2, z0, "glass_pane")
        for z in range(z0 + 1, z1):
            if (z - z0) % 4 in (1, 2):
                w.fill(x1, base + 1, z, x1, base + 2, z, "glass_pane")
                w.fill(x0, base + 1, z, x0, base + 1, z, "glass_pane")
    # entrance with canopy and double door
    w.fill(330, 66, z0, 331, 67, z0, "air")
    K.door(w, 330, 66, z0, "north", "spruce_door", "left", False)
    K.door(w, 331, 66, z0, "north", "spruce_door", "right", True)
    w.fill(327, 69, z0 - 3, 334, 69, z0 - 1, "smooth_stone_slab[type=bottom]")
    for x in (327, 334):
        w.fill(x, 66, z0 - 3, x, 68, z0 - 3, "andesite_wall")
    K.sign(w, 332, 68, z0 - 1, "north", ["VARDA HPP", "service block", "", "visitors report"], wood="dark_oak")
    P.add("sign_hall_name", (331.0, 70.3, z0 - 0.0), 180, room="P01-yard", mount="wall")
    # interior partitions (all floors): north rooms z192-195 | wall 196 | corridor 197-198 | wall 199 | south 200-203
    for F in (65, 69, 73):
        y0, y1 = F + 1, F + 3
        w.fill(x0 + 1, y0, 196, x1 - 1, y1, 196, C)
        w.fill(x0 + 1, y0, 199, 335, y1, 199, C)
    # --- ground floor
    for x in (327, 334):
        w.fill(x + (1 if x == 327 else 0), 66, 192, x + (1 if x == 327 else 0), 68, 195, C)
    w.fill(328, 66, 192, 328, 68, 195, C)
    w.fill(335, 66, 192, 335, 68, 195, C)
    w.fill(329, 66, 196, 332, 67, 196, "air")                                          # lobby opens to corridor
    w.fill(325, 66, 200, 325, 68, 203, C)
    w.fill(328, 66, 200, 328, 68, 203, C)
    w.fill(326, 66, 199, 327, 67, 199, "air")                                          # passage to the hall
    w.fill(326, 66, HZ0, 327, 67, HZ0, "air")
    K.door(w, 326, 66, HZ0, "south", "iron_door", "left", True)
    K.door(w, 327, 66, HZ0, "south", "iron_door", "right", False)
    for (dx, dz) in ((323, 196), (338, 196), (321, 199), (331, 199)):
        w.fill(dx, 66, dz, dx, 67, dz, "air")
    # locker room + washroom (x319-327, z192-195)
    P.room("A01-lockers", "Locker room", "changing room and washroom", (319, 192, 327, 195), FL, "A01",
           story="one locker forced open, overalls on the floor", light="window")
    K.locker_row(w, P, 319, 66, 192, "south", 6, room="A01-lockers", rng=rng, ajar=(3,))
    w.fill(320, 66, 195, 324, 66, 195, "spruce_slab[type=bottom]")
    P.add("bench_wood_a", (322.0, 66, 195.0), 0, room="A01-lockers", fallback=[(x, 66, 195) for x in range(320, 325)])
    for x in (325, 326, 327):
        w.set(x, 66, 192, "cauldron")
        w.fill(x, 67, 192, x, 68, 192, "white_concrete")
    K.container(w, P, "CN_A01_LOCKER", (319, 67, 195), "barrel[facing=east,open=false]", tier=2, room="A01-lockers",
                tags=["clothing", "keys"])
    # lobby + guard room
    P.room("A01-lobby", "Entrance lobby", "entrance, time clock, guard window", (329, 192, 334, 195), FL, "A01",
           light="window")
    w.fill(329, 66, 194, 329, 66, 195, "iron_bars")                                     # turnstile line
    w.fill(334, 66, 193, 334, 66, 195, "iron_bars")
    w.set(334, 67, 194, "glass_pane")
    P.room("A01-guard", "Guard room", "gatehouse guard room", (336, 192, 341, 195), FL, "A01", light="window")
    K.desk(w, P, 337, 66, 194, "west", length=2, room="A01-guard")
    K.chair(w, P, 338, 66, 194, "west", room="A01-guard", asset="chair_wood_a")
    K.container(w, P, "CN_A01_KEYS", (341, 67, 192), "barrel[facing=west,open=false]", tier=3, room="A01-guard",
                tags=["keys"])
    w.set(341, 66, 192, "dark_oak_planks")
    w.fill(335, 66, 194, 335, 67, 194, "air")
    # electrical lab / tool store (south)
    P.room("A01-lab", "Electrical lab", "meter and relay test bench", (319, 200, 324, 203), FL, "A01", light="none")
    K.workbench(w, P, 320, 66, 203, "north", length=3, room="A01-lab", vise=False)
    P.add("junction_box_wall_a", (319.0, 67.0, 201.5), 270, room="A01-lab", mount="wall")
    P.room("A01-toolstore", "Tool store", "tool issue counter", (329, 200, 335, 203), FL, "A01", light="none")
    K.shelf_rack(w, P, 330, 66, 202, "east", 5, room="A01-toolstore", rng=rng)
    K.container(w, P, "CN_A01_TOOLS", (335, 66, 200), "barrel[facing=up,open=false]", tier=2, room="A01-toolstore",
                tags=["tools"])
    # --- first floor
    P.room("A01-maint", "Maintenance office", "planning office", (319, 192, 326, 195), 69, "A01", light="window")
    w.fill(327, 70, 192, 327, 72, 195, C)
    w.fill(334, 70, 192, 334, 72, 195, C)
    for (dx, dz) in ((323, 196), (330, 196), (338, 196), (322, 199), (331, 199)):
        w.fill(dx, 70, dz, dx, 71, dz, "air")
    K.desk(w, P, 320, 70, 193, "south", 2, room="A01-maint", clutter="desk_clutter_set_a")
    K.desk(w, P, 323, 70, 193, "south", 2, room="A01-maint")
    K.chair(w, P, 320, 70, 194, "north", room="A01-maint", asset="chair_office_a", mat="dark_oak")
    for x in (325, 326):
        w.fill(x, 70, 192, x, 71, 192, "light_gray_terracotta")
        P.add("filing_cabinet_a", (x + .5, 70, 192.5), 0, room="A01-maint", fallback=[(x, 70, 192), (x, 71, 192)])
    P.room("A01-drawing", "Drawing office", "drawings and archive", (328, 192, 333, 195), 69, "A01", light="window")
    for x in range(328, 334):
        w.fill(x, 70, 192, x, 71, 192, "bookshelf")
    w.fill(329, 70, 194, 332, 70, 194, "spruce_slab[type=top]")
    P.room("A01-canteen", "Canteen", "staff canteen", (335, 192, 341, 195), 69, "A01",
           story="plates still stacked; the radio was taken", light="window")
    K.table(w, P, 336, 70, 194, 2, "east", room="A01-canteen")
    K.table(w, P, 339, 70, 194, 2, "east", room="A01-canteen")
    for (cx, cz, f) in ((336, 193, "south"), (337, 195, "north"), (340, 193, "south")):
        K.chair(w, P, cx, 70, cz, f, room="A01-canteen")
    w.fill(341, 70, 192, 341, 70, 195, "smooth_quartz_slab[type=top]")
    P.room("A01-comms", "Telephone exchange", "communications room", (319, 200, 325, 203), 69, "A01", light="none")
    w.fill(319, 70, 203, 324, 71, 203, "green_terracotta")
    w.fill(321, 70, HZ0, 321, 71, HZ0, "air")                                          # through to the relay room
    P.room("A01-chief", "Chief engineer's office", "office", (326, 200, 335, 203), 69, "A01", light="window")
    K.desk(w, P, 330, 70, 202, "north", 2, room="A01-chief", clutter="desk_clutter_set_a")
    K.chair(w, P, 330, 70, 201, "south", room="A01-chief", asset="chair_office_a", mat="dark_oak")
    K.container(w, P, "CN_A01_CHIEF", (326, 70, 203), "chest[facing=east,type=single]", tier=4, room="A01-chief",
                tags=["documents", "valuables"])
    # --- second floor
    P.room("A01-battery", "Battery room", "station battery (emergency DC)", (319, 192, 328, 195), 73, "A01",
           story="still feeding the control room emergency lights", light="none")
    w.fill(329, 74, 192, 329, 76, 195, C)
    w.fill(324, 74, 196, 324, 75, 196, "air")
    w.fill(334, 74, 196, 334, 75, 196, "air")
    for x0b in (320, 324):
        w.fill(x0b, 74, 193, x0b + 3, 74, 193, "white_terracotta")
        w.fill(x0b, 75, 193, x0b + 3, 75, 193, "waxed_copper_grate")
        P.add("battery_rack_a", (x0b + 2.0, 74, 193.5), 0, room="A01-battery",
              fallback=[(x, y, 193) for x in range(x0b, x0b + 4) for y in (74, 75)])
    w.fill(319, 73, 192, 328, 73, 195, "white_terracotta")
    P.room("A01-vent", "Ventilation plant", "supply air plant", (330, 192, 341, 195), 73, "A01", light="none")
    w.fill(333, 74, 192, 336, 76, 194, "light_gray_terracotta")
    w.fill(334, 77, 193, 335, 79, 193, "smooth_stone")                                 # duct to the roof
    P.add("vent_fan_wall_a", (334.5, 74, 195.0), 0, room="A01-vent", fallback=[(x, y, z) for x in range(333, 337)
                                                                               for y in range(74, 77) for z in range(192, 195)])
    P.room("A01-archive", "Archive", "records archive", (319, 200, 335, 203), 73, "A01", light="none")
    w.fill(319, 74, 199, 335, 76, 199, C)
    w.fill(327, 74, 199, 327, 75, 199, "air")
    for x in range(320, 335, 3):
        K.shelf_rack(w, P, x, 74, 201, "south", 3, room="A01-archive", rng=rng, loaded=True)
    # stair core east (x336-341, z199-203), up to the roof stair house
    f = Frame((336, 199, 341, 203), "N")
    stairs(w, f, 1, 0, FL, 4, 4)
    w.fill(336, 78, 199, 341, 80, 203, C)
    w.fill(337, 78, 200, 340, 80, 202, "air")
    w.fill(336, 81, 199, 341, 81, 203, "smooth_stone")
    w.fill(339, 78, 199, 339, 79, 199, "air")
    # roof plant: water tank and an antenna mast
    K.ring(w, 324, 78, 197, 2.2, -1, "polished_deepslate")
    for y in range(79, 83):
        K.ring(w, 324, y, 197, 2.2, 1.2, "waxed_oxidized_cut_copper")
    K.ring(w, 324, 83, 197, 2.2, -1, "waxed_oxidized_cut_copper_slab[type=bottom]")
    w.fill(330, 78, 194, 330, 88, 194, "polished_deepslate_wall")
    w.set(330, 89, 194, "lightning_rod[facing=up]")
    for y in (84, 87):
        w.fill(329, y, 194, 331, y, 194, "iron_bars")
    P.add("distribution_transformer_a", (346.5, 66, 196.5), 90, room="P01-yard",
          fallback=[(346, 66, 196), (346, 67, 196), (347, 66, 196), (347, 67, 196)])
    w.fill(346, 66, 196, 347, 67, 196, "cyan_terracotta")


# ============================================================ tailrace deck
def deck(w, P, rng):
    dx0, dx1 = HX1 + 1, 351
    w.fill(dx0, 50, HZ0, dx1, 64, HZ1, C)
    outlets = [(z - 3, z + 3) for z in UNITS]
    for (za, zb) in outlets:
        w.fill(dx0, 56, za, dx1 + 2, 64, zb, "air")
        w.fill(dx0, 55, za, dx1 + 2, 55, zb, "smooth_stone")
        w.fill(dx0, 56, za, dx1 + 2, 63, zb, "water[level=0]")
        w.fill(HX1, 57, za + 1, HX1, 62, zb - 1, "water[level=0]")                    # draft tube mouth
        w.fill(HX1 - 1, 57, za + 1, HX1 - 1, 62, zb - 1, "polished_deepslate")         # stoplog in the slot
        for z in (za, zb):                                                              # stoplog grooves
            w.fill(dx0, 56, z, dx0, 64, z, "polished_deepslate")
    w.fill(dx0, FL, HZ0, dx1, FL, HZ1, "gray_concrete")
    for x in range(dx0, dx1 + 1):
        for z in range(HZ0, HZ1 + 1):
            if rng.random() < 0.25:
                w.set(x, FL, z, _pick(rng, ["smooth_stone", "polished_andesite", "cobblestone", "smooth_basalt"]))
    for (za, zb) in outlets:
        for z in range(za + 1, zb):
            w.set(dx0, FL, z, "iron_trapdoor[facing=north,half=top,open=false]")      # stoplog hatches
    for z in range(HZ0, HZ1 + 1):                                                      # railing
        w.set(dx1, 66, z, "iron_bars")
    # unit transformers behind fire walls; T3 disconnected
    for i, z in enumerate(UNITS):
        w.fill(346, 66, z - 2, 349, 69, z + 2, "cyan_terracotta" if i != 2 else "gray_terracotta")
        w.fill(350, 66, z - 2, 350, 68, z + 2, "iron_bars")
        w.fill(346, 70, z - 1, 349, 70, z + 1, "polished_deepslate")
        for zz in (z - 1, z, z + 1):
            w.set(347, 71, zz, "lightning_rod[facing=up]" if i != 2 else "air")
        for zf in (z - 5, z + 5):                                                       # fire walls
            if zf < 249:
                w.fill(345, 66, zf, 350, 71, zf, C)
        w.set(346, 66, z + 3, "gravel")
        K.sign(w, 345, 67, z, "west", [f"T-G{i + 1}", "10.5/110 kV", "", "DANGER" if i != 2 else "isolated"], wood="dark_oak")
        P.add("sign_hv_danger", (345.0, 67.5, z + 2.5), 270, room="P01-deck", mount="wall")
    # driftwood and debris pinned against the deck by the surge
    for (x, z, ax) in ((353, 216, "z"), (353, 217, "z"), (352, 229, "z"), (353, 238, "x"), (354, 238, "x")):
        w.set(x, 64, z, f"stripped_spruce_log[axis={ax}]") if w.get(x, 63, z).startswith("minecraft:water") else None
    P.room("P01-deck", "Tailrace deck", "unit transformers and draft tube gates", (dx0, HZ0, dx1, HZ1), FL, "P01",
           light="daylight")


def penstocks(w, P, rng):
    """Exposed steel penstocks on the dam face, anchor blocks, entry below the toe."""
    from dam import face_x
    rings, cnt = 0, 0
    for z in UNITS:
        ya, yb = 104, 70
        xa, xb = face_x(ya) + 3, face_x(yb) + 3
        L = math.hypot(xb - xa, yb - ya)
        dxl, dyl = (xb - xa) / L, (yb - ya) / L
        for x in range(min(xa, xb) - 3, max(xa, xb) + 4):
            for y in range(yb - 3, ya + 4):
                t = (x - xa) * dxl + (y - ya) * dyl
                if t < 0 or t > L:
                    continue
                px, py = xa + t * dxl, ya + t * dyl
                for dz in range(-3, 4):
                    d2 = (x - px) ** 2 + (y - py) ** 2 + dz * dz
                    if d2 <= 2.6 ** 2:
                        ring_pos = (t % 3.0) < 0.75
                        st = "polished_deepslate" if ring_pos and d2 > 1.6 ** 2 else (
                            "brown_terracotta" if (py - y) > 1.2 and rng.random() < 0.18 else "cyan_terracotta")
                        w.set(x, y, z + dz, st)
                        cnt += 1
        for t in np.arange(4, L - 2, 7):                                    # concrete saddles to the face
            px, py = xa + t * dxl, ya + t * dyl
            for y in range(int(py) - 4, int(py) - 1):
                for x in range(int(px) - 4, int(px) + 1):
                    if w.get(x, y, z) == "minecraft:air":
                        w.fill(x, y, z - 1, x, y, z + 1, C)
        # anchor blocks top and bottom
        w.fill(xb - 3, 64, z - 4, xb + 2, 72, z + 4, C)
        w.fill(xb - 3, 73, z - 4, xb + 2, 73, z + 4, "smooth_stone_slab[type=bottom]")
        w.fill(xa - 3, ya - 3, z - 4, xa - 1, ya + 3, z + 4, C)
        rings += 1
    return {"penstocks": rings, "blocks": cnt}


def dam_toe_stair(w, P):
    """Maintenance stair up the downstream face to the upper-gallery balcony (standing y 100).

    The face is built in 3 m lifts: band tops at y = 66, 69, ..., 99; F(T) = face_x(T)
    is the outer column of the band whose top is T. The ledge on top of band T spans
    x in (F(T+3), F(T)] at standing level T+1. Each flight of 3 stair blocks stands on
    the inner column of ledge T, alongside the face of band T+3, and runs along z; at
    its top the climber steps west onto band T+3. Flights alternate direction inside
    z0..z0+2, so the whole stair is a 3 m wide switchback strip on the face."""
    from dam import face_x
    z0 = 184
    walk, rails = set(), 0
    # step from the yard (standing 66) onto the ledge of band 66 (standing 67)
    x_start = face_x(66) + 1
    w.set(x_start, 66, z0, "polished_andesite_stairs[facing=west,half=bottom]")
    walk.add((x_start, 66, z0))
    T, d, zs, flights = 66, 1, z0, 0
    while T < 99:
        xs = face_x(T + 3) + 1                       # inner column of ledge T
        cells = [zs + d * i for i in range(3)]
        for i, zz in enumerate(cells):
            y = T + 1 + i
            w.fill(xs, y + 1, zz, xs, y + 3, zz, "air")
            w.set(xs, y, zz, f"polished_andesite_stairs[facing={'south' if d > 0 else 'north'},half=bottom]")
            walk.add((xs, y, zz))
        zl = cells[-1]
        xl = face_x(T + 3)                           # landing on top of band T+3
        w.fill(xl, T + 4, zl, xl, T + 6, zl, "air")
        walk.add((xl, T + 4, zl))
        if face_x(T + 6) + 1 < xl:                   # 3-wide ledge: one more walking cell
            walk.add((xl - 1, T + 4, zl))
        T += 3
        zs, d = zl, -d
        flights += 1
    # along the ledge of band 99 to the balcony (z 178-182), standing 100
    xb = face_x(102) + 1
    lo, hi = min(178, zs), max(182, zs)
    w.fill(xb, 100, lo, face_x(99), 102, hi, "air")
    for z in range(lo, z0):
        if w.get(face_x(99) + 1, 100, z) == "minecraft:air":
            w.set(face_x(99) + 1, 100, z, "iron_bars")
    # guard rails on outer ledge cells that are not part of the walking line
    T = 66
    while T < 99:
        xo = face_x(T)
        for z in range(z0 - 1, z0 + 4):
            if (xo, T + 1, z) not in walk and w.get(xo, T + 1, z) == "minecraft:air" and w.get(xo, T, z) != "minecraft:air":
                w.set(xo, T + 1, z, "iron_bars")
                rails += 1
        T += 3
    P.anchors["toe_stair_bottom"] = [x_start + 1, 66, z0]
    return {"flights": flights, "top_standing_y": T + 1, "rails": rails}


# ================================================================ exterior
def yard(w, P, rng, Hi):
    """North service yard: worn asphalt, kerbs, fence, gate, booth, wreck, lighting."""
    x0, z0, x1, z1 = 316, 176, 356, AZ0 - 1
    asp = ["gray_concrete", "gray_concrete", "smooth_basalt", "polished_deepslate", "gray_concrete_powder"]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if w.get(x, 65, z) in ("minecraft:air",):
                continue
            r = rng.random()
            st = _pick(rng, asp[:4])
            if r < 0.07:
                st = "cobblestone"
            elif r < 0.10:
                st = "gravel"
            w.set(x, 65, z, st if st != "gray_concrete_powder" else "gray_concrete")
    # moss and grass invading the cracks along the edges and the fence line
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = min(z - z0, x - x0, x1 - x) < 3 or (z1 - z) < 2
            if edge and rng.random() < 0.3:
                w.set(x, 65, z, _pick(rng, ["moss_block", "grass_block", "coarse_dirt"]))
                if rng.random() < 0.5 and w.get(x, 66, z) == "minecraft:air":
                    w.set(x, 66, z, _pick(rng, ["short_grass", "fern", "moss_carpet"]))
    # painted parking lines
    for x in range(330, 346, 4):
        for z in range(184, 189):
            w.set(x, 65, z, "white_terracotta" if rng.random() < 0.7 else w.get(x, 65, z))
    # north edge: retaining wall against the cut hillside, railing on top
    for x in range(x0 - 2, x1 + 1):
        h = int(Hi[x, z0 - 3]) if 0 <= z0 - 3 < Hi.shape[1] else 66
        h = max(min(h, 80), 67)
        w.fill(x, 66, z0 - 1, x, h, z0 - 1, "light_gray_concrete" if (x - x0) % 8 else "stone_bricks")
        w.set(x, h + 1, z0 - 1, "smooth_stone_slab[type=bottom]")
        if (x - x0) % 6 == 3:
            w.set(x, 67, z0 - 1, "iron_bars")                                   # weep hole
            w.set(x, 66, z0, "moss_carpet") if w.get(x, 66, z0) == "minecraft:air" else None
        w.fill(x, 66, z0 - 2, x, h, z0 - 2, "stone")                                 # mass behind the wall
    # east edge: fence on a plinth with the gate where the Powerhouse Road arrives
    gx = x1 + 1
    for z in range(z0 - 1, z1 + 1):
        if 179 <= z <= 185:
            continue
        w.set(gx, 66, z, "stone_brick_wall")
        if (z * 7) % 9 != 0:
            w.fill(gx, 67, z, gx, 68, z, "iron_bars" if z % 5 else "andesite_wall")
    w.fill(gx, 66, 178, gx, 69, 178, "polished_deepslate_wall")
    w.fill(gx, 66, 186, gx, 69, 186, "polished_deepslate_wall")
    w.fill(gx - 2, 66, 180, gx - 2, 66, 184, "iron_trapdoor[facing=west,half=bottom,open=false]")   # gate leaf down
    for z in range(179, 186):                                                           # barrier arm, raised stub
        if z < 181:
            w.set(gx + 1, 67, z, "stripped_birch_log[axis=z]" if z % 2 else "red_terracotta")
    w.set(gx + 1, 66, 178, "polished_deepslate_wall")
    # guard booth beside the gate
    bx, bz = 352, 186
    w.fill(bx, 66, bz, bx + 2, 68, bz + 2, C)
    w.fill(bx + 1, 66, bz + 1, bx + 1, 68, bz + 1, "air")
    w.set(bx + 1, 67, bz, "glass_pane")
    w.set(bx + 2, 67, bz + 1, "glass_pane")
    w.set(bx + 1, 66, bz, "air")
    w.set(bx + 1, 67, bz, "air")
    w.fill(bx - 1, 69, bz - 1, bx + 3, 69, bz + 3, "smooth_stone_slab[type=bottom]")
    K.container(w, P, "CN_YARD_BOOTH", (bx + 1, 66, bz + 2), "barrel[facing=north,open=false]", tier=2, room="P01-yard",
                tags=["keys", "documents"])
    P.room("P01-yard", "Service yard", "yard, parking, gate", (x0, z0, x1, z1), 65, "P01", light="daylight")
    # truck wreck: cab, bed, wheels
    tx, tz = 334, 181
    w.fill(tx, 67, tz, tx + 7, 67, tz + 2, "polished_deepslate")
    for (ox, oz) in ((1, 0), (1, 2), (6, 0), (6, 2)):
        w.set(tx + ox, 66, tz + oz, "coal_block")
    w.fill(tx + 6, 68, tz, tx + 7, 70, tz + 2, "green_terracotta")
    w.fill(tx + 7, 69, tz, tx + 7, 69, tz + 2, "light_gray_stained_glass_pane")
    w.fill(tx + 6, 69, tz, tx + 6, 69, tz, "air")
    w.fill(tx, 67, tz, tx + 5, 67, tz + 2, "spruce_planks")
    for x in range(tx, tx + 6):
        w.set(x, 68, tz, "spruce_trapdoor[facing=south,half=bottom,open=true]")
        w.set(x, 68, tz + 2, "spruce_trapdoor[facing=north,half=bottom,open=true]")
    w.set(tx + 2, 68, tz + 1, "composter")
    w.set(tx - 1, 66, tz + 1, "composter")                                             # crate used as a step
    K.container(w, P, "CN_YARD_TRUCK", (tx + 3, 68, tz + 1), "barrel[facing=up,open=false]", tier=2, room="P01-yard",
                tags=["industrial", "fuel"])
    # sandbag position facing the gate (holdouts)
    for (x, z) in ((340, 188), (341, 188), (342, 188), (343, 189), (339, 188)):
        w.set(x, 66, z, "mud_brick_slab[type=double]")
        w.set(x, 67, z, "mud_brick_slab[type=bottom]")
    # drums, pallets, cable drum along the annex wall
    K.drums(w, P, [(319, 66, 189), (320, 66, 189), (319, 67, 189), (321, 66, 188)], room="P01-yard")
    P.add("pallet_cement_sacks_a", (324.5, 66, 188.5), 15, room="P01-yard", fallback=[(324, 66, 188)])
    w.set(324, 66, 188, "packed_mud")
    P.add("cable_reel_wood_a", (316.5, 66, 186.0), 70, room="P01-yard", fallback=[(316, 66, 186)])
    w.set(316, 66, 186, "stripped_spruce_log[axis=z]")
    P.add("gate_valve_dn300", (326.0, 66, 187.5), 0, room="P01-yard", fallback=[(325, 66, 187), (326, 66, 187)])
    w.fill(325, 66, 187, 326, 66, 187, "andesite_wall")
    # yard lighting: two dead lamp standards, one hanging lamp over the annex door
    for (x, z) in ((322, 180), (346, 186)):
        w.fill(x, 66, z, x, 71, z, "andesite_wall")
        w.set(x, 72, z, "polished_deepslate_slab[type=bottom]")
        w.set(x + 1, 72, z, "polished_deepslate_slab[type=bottom]")
        w.set(x + 1, 71, z, "waxed_copper_bulb[lit=false]")
    w.set(330, 68, AZ0 - 2, "waxed_exposed_copper_bulb[lit=false]")


def basin_edges(w, P, rng):
    bx0, bz0, bx1, bz1 = P_DAM_BASIN
    for x in range(bx0 - 3, bx1 + 2):
        for z in (bz0 - 2, bz1 + 2):
            if w.get(x, 67, z) == "minecraft:air" and w.get(x, 66, z) != "minecraft:air":
                w.set(x, 67, z, "iron_bars")
    w.fill(bx1 - 3, 61, bz1, bx1 - 3, 63, bz1, "ladder[facing=north,waterlogged=true]")
    w.fill(bx1 - 3, 64, bz1, bx1 - 3, 66, bz1, "ladder[facing=north]")
    w.set(bx1 - 3, 67, bz1 + 2, "air")
    for (x, z) in ((330, 280), (331, 280), (332, 281), (325, 291)):
        if w.get(x, 63, z).startswith("minecraft:water"):
            w.set(x, 63, z, "stripped_spruce_log[axis=x]")


P_DAM_BASIN = P.DAM["basin"]


def riverbank(w, rng, box):
    """Riprap, gravel bars, mud margins and stranded driftwood along the tailrace."""
    x0, z0, x1, z1 = box
    wid = w.bid("water[level=0]")
    n = 0
    top = w.surface()
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            y = int(top[x, z])
            if w.b[x, z, y - w.y0] == wid or y < 60:
                continue
            near = 0
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if 0 <= x + dx < w.sx and 0 <= z + dz < w.sz and w.b[x + dx, z + dz, 63 - w.y0] == wid:
                        near = max(near, 3 - max(abs(dx), abs(dz)))
            if not near or y > 68:
                continue
            if near >= 2:
                w.set(x, y, z, _pick(rng, ["cobblestone", "andesite", "mossy_cobblestone", "stone", "tuff", "gravel"]))
                if rng.random() < 0.22 and w.get(x, y + 1, z) == "minecraft:air":
                    w.set(x, y + 1, z, _pick(rng, ["cobblestone", "andesite", "mossy_cobblestone", "tuff"]))
            else:
                w.set(x, y, z, _pick(rng, ["mud", "coarse_dirt", "gravel", "packed_mud"]))
                if rng.random() < 0.05 and w.get(x, y + 1, z) == "minecraft:air":
                    w.set(x, y + 1, z, f"stripped_spruce_log[axis={'x' if rng.random() < 0.5 else 'z'}]")
            n += 1
    return n


def slice_vegetation(w, rng, Hi):
    """Deliberate planting: riparian alder/birch clumps, pioneer birches in the yard margins,
    shrubs at the dam toe, ground cover by zone."""
    x0, z0, x1, z1 = SLICE_BOX
    top = w.surface()
    soil = {w.bid(n) for n in flora.SOIL}
    wid = w.bid("water[level=0]")
    trees = {"alder": 0, "birch": 0, "spruce": 0, "shrub": 0, "log": 0}
    cover = []
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if HX0 - 4 <= x <= 356 and AZ0 - 16 <= z <= HZ1 + 4:
                continue                                     # built area
            y = int(top[x, z])
            b = w.b[x, z, y - w.y0]
            if b not in soil or w.b[x, z, y + 1 - w.y0] != 0:
                continue
            nearw = any(w.b[min(max(x + dx, 0), w.sx - 1), min(max(z + dz, 0), w.sz - 1), 63 - w.y0] == wid
                        for dx in (-5, 0, 5) for dz in (-5, 0, 5))
            r = rng.random()
            if nearw and r < 0.012:
                flora.alder(w, x, y + 1, z, rng)
                trees["alder"] += 1
            elif nearw and r < 0.02:
                flora.birch(w, x, y + 1, z, rng)
                trees["birch"] += 1
            elif not nearw and y > 70 and r < 0.02:
                flora.spruce(w, x, y + 1, z, rng)
                trees["spruce"] += 1
            elif r < 0.03:
                flora.shrub(w, x, y + 1, z, rng)
                trees["shrub"] += 1
            elif r < 0.034:
                flora.fallen_log(w, x, y + 1, z, rng, "birch" if nearw else "spruce")
                trees["log"] += 1
            elif rng.random() < 0.22:
                cover.append(((x, y + 1, z), "riparian" if nearw else "meadow"))
    for mix in ("riparian", "meadow"):
        flora.ground_cover(w, [c for c, m in cover if m == mix], rng, mix)
    # pioneers: young birches rooted in the yard margins and against the annex
    for (x, z) in ((317, 177), (355, 189), (314, 196), (341, 177)):
        y = int(top[x, z])
        w.set(x, y, z, "coarse_dirt")
        flora.birch(w, x, y + 1, z, rng, stems=1)
        trees["birch"] += 1
    # ivy on the annex west wall and the hall north gable corner
    for y in range(66, 76):
        for z in range(192, 203):
            if w.get(HX0 - 1, y, z) == "minecraft:air" and rng.random() < 0.55 - 0.04 * (y - 66):
                w.set(HX0 - 1, y, z, "vine[east=true]")
    return trees


# ================================================================ lighting
def hall_lights(w, P, rng):
    n_lit = 0
    for z in range(HZ0 + 6, HZ1, 6):
        for x in (329, 337):
            lit = (z, x) in ((246, 337),)
            K.lamp(w, x, 82, z, drop=4, head="waxed_weathered_copper_bulb[lit=true]" if lit else "waxed_copper_bulb[lit=false]")
            n_lit += lit
            P.add("lamp_industrial_pendant_a", (x + .5, 82.0, z + .5), 0, room="P01-hall", mount="ceiling",
                  caps=("static_mesh", "pbr_orm", "emissive"), fallback=[(x, y, z) for y in range(78, 82)])
    for (x, z) in ((340, 206), (320, 249), (338, 248)):
        P.add("lamp_bulkhead_wall_a", (x + .5, 68.5, z), 0, room="P01-hall", mount="wall",
              caps=("static_mesh", "pbr_orm", "emissive"))
    return n_lit


def hall_dressing(w, P, rng):
    """Floor finish, walkway lines, trench, pipes and signage in the machine hall."""
    for x in range(AUX_X1 + 1, HX1):
        for z in range(HZ0 + 1, HZ1):
            if w.get(x, FL, z) == "minecraft:polished_andesite" and rng.random() < 0.18:
                w.set(x, FL, z, _pick(rng, ["smooth_stone", "andesite", "polished_diorite"]))
    for z in range(HZ0 + 1, HZ1):
        for x in (AUX_X1 + 3, HX1 - 4):
            if w.get(x, FL, z) in ("minecraft:polished_andesite", "minecraft:smooth_stone", "minecraft:andesite",
                                    "minecraft:polished_diorite") and w.get(x, FL + 1, z) == "minecraft:air":
                w.set(x, FL, z, "yellow_terracotta")
    for z in range(HZ0 + 1, 248):                                                    # drainage trench along the east wall
        w.set(HX1 - 1, FL, z, "iron_trapdoor[facing=north,half=top,open=false]")
    # cooling-water pipe along the east wall at 3 m, with valves at each unit
    for z in range(HZ0 + 1, 249):
        if w.get(HX1 - 1, 69, z) == "minecraft:air":
            w.set(HX1 - 1, 69, z, "light_blue_terracotta" if z % 6 else "polished_deepslate")
        if z % 2 == 1 and z < 247:
            P.add("pipe_dn150_straight_2m", (HX1 - 0.5, 69.5, z), 180, room="P01-hall", mount="linear",
                  fallback=[(HX1 - 1, 69, z), (HX1 - 1, 69, z + 1)])
    for zu in UNITS:
        P.add("gate_valve_dn300", (HX1 - 1.5, 66, zu + 3.5), 90, room="P01-hall", fallback=[])
    # big painted unit numbers high on the west wall (G3 faded)
    for i, zu in enumerate(UNITS):
        paint_text(w, f"G{i + 1}", (HX0, zu - 3), "south", 80, "gray_concrete", fade=0.35 if i == 2 else None,
                   rng=rng)
    # "VARDA" on the north gable above the annex
    paint_text(w, "VARDA", (321, HZ0), "east", 84, "cyan_terracotta")
    P.add("sign_flood_level", (HX0 + 1.0, 67.0, 246.5), 270, room="P01-hall", mount="wall")
    P.add("sign_exit_arrow", (HX1 - 1.0, 68.0, 228.5), 90, room="P01-hall", mount="wall")
    P.add("sign_hard_hat", (327.5, 68.0, HZ0 + 1.0), 0, room="P01-hall", mount="wall")
    P.add("sign_fire_assembly", (350.0, 67.5, HZ0 - 2.0), 0, room="P01-yard", mount="wall")
    for z in (209, 230, 241):
        P.add("fire_extinguisher_wall_a", (AUX_X1 + 1.0, 66, z + .5), 270, room="P01-hall", mount="wall")
    P.add("debris_concrete_a", (331.5, 66, 236.5), 40, room="P01-hall", fallback=[])
    for (x, z) in ((330, 235), (331, 237), (332, 233)):
        if w.get(x, 66, z) == "minecraft:air" and w.get(x, 65, z) != "minecraft:air":
            w.set(x, 66, z, _pick(rng, ["cobblestone_slab[type=bottom]", "andesite_slab[type=bottom]"]))
    P.room("P01-hall", "Machine hall", "generator floor (units G1-G4) and erection bay", (AUX_X1 + 1, HZ0 + 1, HX1 - 1, HZ1 - 1),
           FL, "P01", story="unit 3 dismantled, crane frozen mid-lift, roof monitor torn open over the pit",
           light="daylight (east glazing, roof monitor)")
    P.room("P01-erection-bay", "Erection bay", "assembly floor; holdout camp", (AUX_X1 + 1, 249, HX1 - 1, HZ1 - 1), FL,
           "P01", story="rotor of unit 3 on cribbing; holdouts barricaded the door", light="campfire")


# ==================================================================== main
def build(w, ctx):
    rng = np.random.default_rng([P.MAP["seed"], 4401])
    Pl = Placements()
    rep = {}
    substructure(w)
    turbine_level(w, Pl, rng)
    w.fill(HX0, FL, AZ0, HX1, FL, HZ1, "polished_andesite")
    # re-open the turbine-level stair and the G3 pit after the floor pass
    hall_walls(w, rng)
    roof(w, rng)
    aux_bay(w, Pl, rng)
    aux_stairs(w)
    for i, z in enumerate(UNITS):
        if i == 2:
            g3_dismantled(w, Pl, rng)
        else:
            generator(w, Pl, z, rng, i + 1)
    w.fill(322, 65, 251, 323, 65, 256, "air")                        # stair well to the turbine level
    for z in range(251, 257):
        w.set(321, 66, z, "iron_bars")
        w.set(324, 66, z, "iron_bars")
    w.fill(322, 66, 257, 323, 66, 257, "iron_bars")
    crane(w, Pl)
    erection_bay(w, Pl, rng)
    hall_dressing(w, Pl, rng)
    annex(w, Pl, rng)
    deck(w, Pl, rng)
    rep["penstocks"] = penstocks(w, Pl, rng)
    rep["toe_stair"] = dam_toe_stair(w, Pl)
    yard(w, Pl, rng, ctx["Hi"])
    basin_edges(w, Pl, rng)
    rep["lit_fixtures"] = hall_lights(w, Pl, rng)
    # wear: flood silt + tide line on all ground floors, streaks and moss outside, broken glazing
    wr = np.random.default_rng([P.MAP["seed"], 4402])
    rep["silt"] = [wear.flood_silt(w, (AUX_X1 + 1, HZ0 + 1, HX1 - 1, HZ1 - 1), FL, wr, tide_y=67, coverage=0.22),
                   wear.flood_silt(w, (HX0 + 1, 205, AUX_X1 - 1, 248), FL, wr, tide_y=67, coverage=0.3),
                   wear.flood_silt(w, (HX0 + 1, AZ0 + 1, HX1 - 1, HZ0 - 1), FL, wr, tide_y=67, coverage=0.28)]
    rep["streaks"] = wear.streaks(w, (HX0 - 1, 66, AZ0 - 1, HX1 + 1, EAVE + 1, HZ1 + 1), wr,
                                  src=("light_gray_concrete", "smooth_stone"), dark=("stone", "andesite", "tuff"),
                                  density=0.35)
    rep["moss"] = wear.moss(w, (HX0 - 2, 65, AZ0 - 2, HX1 + 10, 70, HZ1 + 2), wr, faces=("north", "west"), height=2,
                            density=0.3)
    rep["broken_panes"] = wear.break_glass(w, (HX1, 66, HZ0, HX1, EAVE, HZ1), wr, frac=0.14) + \
        wear.break_glass(w, (HX0, 66, AZ0, HX1, 77, AZ0), wr, frac=0.25)
    rep["riverbank_cells"] = riverbank(w, wr, (352, 196, 420, 306))
    rep["vegetation"] = slice_vegetation(w, np.random.default_rng([P.MAP["seed"], 4403]), ctx["Hi"])
    # anchors used by gameplay metadata
    Pl.anchors.update(dict(control_room=[322, 70, 220], hall_floor=[336, 66, 230], adit_door=[HX0, 66, 250],
                           relay_room=[321, 70, 207], annex_entrance=[330, 66, AZ0 - 1], yard=[336, 66, 184],
                           deck=[344, 66, 230], toe_stair_top=[289, 100, 180]))
    ctx["placements"] = Pl
    rep["placements"] = len(Pl.items)
    rep["rooms"] = len(Pl.rooms)
    rep["containers"] = len(Pl.anchors.get("containers", []))
    return rep
