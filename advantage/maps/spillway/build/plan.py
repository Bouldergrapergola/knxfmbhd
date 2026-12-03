"""SPILLWAY (WORLD-001) spatial master data. Single source of truth.

Conventions
  1 block = 1 m.  X east, Y up, Z south (north = -Z).  Origin = NW map corner.
  Map covers x 0..895, z 0..511, y 32..223  (56 x 32 chunks, regions r.0.0 + r.1.0).
  The river flows west -> east.  "Upstream" = west = drained reservoir.
  Rect fields are inclusive block coordinates (x0, z0, x1, z1).
Everything here is exported to data/masterplan.json by build.py.
"""

MAP = dict(id="world001_spillway", name="SPILLWAY", size_x=896, size_z=512, y_min=32, y_max=223,
           mc_version="1.21.1", data_version=3955, biome="minecraft:taiga", seed=1969)

LEVELS = dict(reservoir_full=122, reservoir_now=76, dam_crest=126, spill_sill=114,
              tailwater=63, town_terrace=(67, 77), works_pad=68, quarry_floor=104)

# --- valley skeleton: parameters at stations along X ---------------------
RIVER = dict(
    x=[0, 110, 200, 236, 262, 345, 440, 540, 680, 800, 895],
    zc=[300, 280, 258, 256, 256, 256, 270, 300, 330, 322, 338],
    bed=[82, 78, 72, 68, 66, 64, 63, 62, 61, 60, 59],
    cw=[9, 10, 16, 36, 52, 52, 13, 11, 11, 11, 10])
SIDE_X = [0, 120, 230, 262, 345, 400, 480, 600, 760, 850, 895]
# a = river bank (height, width), b = terrace (width, rise), c_s = hillside start slope, rim = plateau Y
NORTH = dict(a_h=[6, 6, 4, 2, 2, 3, 5, 5, 5, 4, 3], a_w=[14, 14, 10, 6, 6, 8, 10, 10, 10, 8, 6],
             b_w=[110, 120, 60, 6, 10, 30, 120, 165, 170, 60, 26], b_h=[14, 16, 10, 2, 2, 4, 8, 10, 10, 6, 3],
             c_s=[.9, .9, 1.0, 1.15, 1.15, 1.0, .8, .75, .8, 1.1, 1.3],
             rim=[176, 172, 176, 180, 180, 172, 165, 162, 165, 170, 172])
SOUTH = dict(a_h=[6, 6, 4, 2, 2, 3, 5, 5, 5, 4, 3], a_w=[12, 12, 10, 6, 6, 8, 10, 10, 10, 8, 6],
             b_w=[50, 55, 30, 6, 8, 30, 70, 80, 75, 40, 30], b_h=[10, 10, 6, 2, 2, 3, 6, 6, 6, 4, 3],
             c_s=[1.1, 1.1, 1.15, 1.15, 1.15, 1.1, 1.0, 1.0, 1.0, 1.2, 1.3],
             rim=[180, 178, 180, 182, 182, 176, 170, 168, 170, 172, 174])

DAM = dict(x_up=262, crest_w=10, crest_y=126, slope=0.72, lift=3,
           spill_piers=[262, 272, 282, 292, 302], pier_w=2, bay_w=8, jammed_bay=2,
           units_z=[212, 223, 234, 245], shaft=(263, 258, 264, 259),
           basin=(318, 264, 346, 301), basin_floor=60,
           gallery_low=dict(x=267, y=69, z0=150, z1=372), gallery_high=dict(x=266, y=100, z0=132, z1=384))

PADS = [  # flattened ground: id, rect, y, blend distance
    dict(id="pad_powerhouse", rect=(316, 202, 352, 260), y=65, blend=3),
    dict(id="pad_yard", rect=(314, 176, 358, 203), y=65, blend=2),
    dict(id="pad_switchyard", rect=(430, 186, 494, 236), y=72, blend=10),
    dict(id="pad_works", rect=(500, 372, 724, 426), y=68, blend=10),
    dict(id="pad_square", rect=(594, 156, 642, 206), y=75, blend=8),
    dict(id="pad_basin_south", rect=(316, 304, 346, 312), y=66, blend=3),
    dict(id="pad_hoist", rect=(258, 384, 276, 404), y=126, blend=8),
    dict(id="pad_crest_north", rect=(256, 100, 280, 124), y=126, blend=8),
]
QUARRY = dict(cx=500, cz=64, benches=[(26, 104), (42, 116), (56, 128)])

# --- circulation ----------------------------------------------------------
# pts are (x, z, y); y None = follow (smoothed) terrain. kind: asphalt|dirt|rail
ROADS = [
    dict(id="R1", name="Valley Road", kind="asphalt", w=7, pts=[(895, 306, None), (862, 292, None), (820, 264, None), (700, 262, None), (520, 262, None)]),
    dict(id="R2", name="Powerhouse Road", kind="asphalt", w=6, pts=[(520, 262, None), (470, 250, None), (420, 232, None), (392, 210, None), (372, 192, 66), (358, 182, 65)]),
    dict(id="R3", name="Upper Road", kind="asphalt", w=6, contour=dict(x_from=790, x_to=272, y_from=77, y_to=126, side="N"),
         tail=[(268, 112, 126), (267, 124, 126)], head=[(800, 206, None), (800, 176, None)]),
    dict(id="R4", name="Founders' Prospect", kind="asphalt", w=7, pts=[(618, 262, None), (618, 206, None)]),
    dict(id="R5", name="Garden Street", kind="asphalt", w=6, pts=[(560, 206, None), (800, 206, None)]),
    dict(id="R6", name="Bridge Approach", kind="asphalt", w=6, pts=[(650, 262, None), (650, 290, 70), (650, 352, 70), (650, 374, 68)]),
    dict(id="R7", name="Works Road", kind="asphalt", w=6, pts=[(700, 376, 68), (520, 376, 68)]),
    dict(id="R8", name="South Bank Track", kind="dirt", w=4, pts=[(520, 376, 68), (470, 344, None), (410, 300, None), (358, 312, 66)]),
    dict(id="R9", name="Drowned Road", kind="dirt", w=4, pts=[(66, 228, None), (120, 216, None), (176, 226, None), (214, 242, None)]),
    dict(id="R10", name="Shoreline Trail", kind="dirt", w=3, pts=[(258, 112, 126), (228, 124, 116), (198, 140, 106), (172, 154, 99), (150, 176, 94)]),
    dict(id="RL1", name="Works rail spur", kind="rail", w=3, pts=[(842, 396, 68), (544, 396, 68)]),
    dict(id="RL2", name="Works siding", kind="rail", w=3, pts=[(700, 404, 68), (560, 404, 68)]),
]
BRIDGES = [dict(id="B1", name="Town Bridge", axis="z", x=650, z0=294, z1=350, y=70, w=7)]
TUNNELS = [
    dict(id="TN1", name="Diversion Tunnel", w=5, h=5, pts=[(214, 78, 312), (240, 77, 330), (330, 68, 330), (354, 66, 316)]),
    dict(id="TN2", name="East Rail Tunnel", w=5, h=6, pts=[(836, 69, 396), (866, 69, 408), (895, 69, 412)]),
]

# --- districts (polygons x,z) --------------------------------------------
DISTRICTS = [
    dict(id="D01", name="Varda Dam", poly=[(250, 110), (320, 110), (320, 400), (250, 400)], role="signature landmark, vertical crossing, galleries"),
    dict(id="D02", name="Powerhouse & Tailrace", poly=[(316, 196), (420, 196), (420, 320), (316, 320)], role="high-value industrial interior"),
    dict(id="D03", name="Switchyard", poly=[(424, 180), (500, 180), (500, 244), (424, 244)], role="open lattice maze, mid-tier technical loot"),
    dict(id="D04", name="The Drawdown", poly=[(40, 130), (250, 130), (250, 400), (40, 400)], role="exposed reservoir bed, drowned village, long sightlines"),
    dict(id="D05", name="Novaya Varda (company town)", poly=[(510, 136), (812, 136), (812, 298), (510, 298)], role="dense civilian interiors, most spawns' first contact"),
    dict(id="D06", name="Rail Works", poly=[(498, 366), (840, 366), (840, 430), (498, 430)], role="warehouses, vehicles, fuel; rail extract"),
    dict(id="D07", name="North Quarry", poly=[(436, 4), (566, 4), (566, 110), (436, 110)], role="terraced bowl, sniper-exposed, explosives store"),
    dict(id="D08", name="The Slide", poly=[(0, 120), (60, 120), (60, 430), (0, 430)], role="landslide dam, hard western boundary, hidden cache"),
    dict(id="D09", name="East Narrows", poly=[(812, 240), (895, 240), (895, 410), (812, 410)], role="cordon checkpoint, two extracts"),
    dict(id="D10", name="North Slope", poly=[(566, 4), (895, 4), (895, 136), (566, 136)], role="forest flank, relay mast, upper road"),
    dict(id="D11", name="South Slope", poly=[(320, 430), (895, 430), (895, 508), (320, 508)], role="forest flank, stash trail"),
]

# --- buildings ------------------------------------------------------------
# rect = footprint; front = side with main entrance (N/S/E/W); status tracks production maturity
def _b(id, name, style, rect, floors, front, district, fh=4, **kw):
    return dict(id=id, name=name, style=style, rect=rect, floors=floors, fh=fh, front=front,
                district=district, status="blockout", **kw)


BUILDINGS = [
    _b("P01", "Powerhouse (turbine hall)", "powerhouse", (318, 204, 342, 258), 1, "E", "D02", fh=18),
    _b("P02", "Switchyard relay house", "concrete_admin", (474, 190, 490, 200), 2, "S", "D03"),
    _b("P03", "Crest gatehouse", "concrete_admin", (258, 102, 266, 109), 1, "E", "D01"),
    _b("P04", "Spillway hoist house", "brick_industrial", (260, 388, 272, 398), 1, "N", "D01", fh=6),
    _b("T01", "House of Culture 'Energetik'", "culture_house", (598, 158, 638, 180), 2, "S", "D05", fh=6),
    _b("T02", "Varda Hydro administration", "concrete_admin", (560, 224, 590, 238), 4, "S", "D05"),
    _b("T03", "Apartment block 3", "panel_apartment", (650, 224, 696, 235), 5, "S", "D05", accent="cyan_terracotta"),
    _b("T04", "Apartment block 4", "panel_apartment", (710, 224, 756, 235), 5, "S", "D05", accent="yellow_terracotta"),
    _b("T05", "Apartment block 5", "panel_apartment", (650, 176, 696, 187), 5, "S", "D05", accent="light_blue_terracotta"),
    _b("T06", "Apartment block 6", "panel_apartment", (710, 176, 756, 187), 5, "S", "D05", accent="white_terracotta"),
    _b("T07", "Apartment block 7", "panel_apartment", (770, 180, 781, 226), 5, "W", "D05", accent="orange_terracotta"),
    _b("T08", "Point block 'Svecha'", "panel_apartment", (566, 178, 581, 193), 9, "S", "D05", accent="red_terracotta"),
    _b("T09", "School No. 2", "brick_public", (700, 276, 746, 290), 2, "N", "D05"),
    _b("T10", "Bus station & garage", "brick_industrial", (540, 274, 570, 288), 1, "N", "D05", fh=6),
    _b("T11", "Univermag store & canteen", "concrete_admin", (604, 226, 636, 242), 2, "N", "D05", fh=5),
    _b("T12", "Polyclinic", "brick_public", (762, 276, 788, 289), 2, "N", "D05"),
    _b("T13", "District boiler house", "brick_industrial", (776, 236, 792, 250), 1, "N", "D05", fh=9, chimney=(798, 243, 34)),
    _b("T14", "Fire station", "brick_industrial", (588, 274, 610, 287), 1, "N", "D05", fh=6),
    _b("W01", "Concrete batching plant", "batching_plant", (520, 384, 531, 395), 5, "E", "D06"),
    _b("W02", "Rail goods shed", "brick_industrial", (566, 408, 624, 422), 1, "N", "D06", fh=8),
    _b("W03", "Motor pool", "brick_industrial", (640, 408, 676, 422), 1, "N", "D06", fh=7),
    _b("W05", "Weighbridge office", "concrete_admin", (548, 380, 557, 387), 1, "S", "D06"),
    _b("Q01", "Crusher house", "brick_industrial", (488, 70, 500, 80), 2, "S", "D07", fh=6),
    _b("Q03", "Quarry office", "timber_house", (512, 84, 519, 90), 1, "S", "D07"),
    _b("C01", "Cordon checkpoint post", "concrete_admin", (842, 262, 849, 268), 1, "S", "D09"),
] + [
    _b(f"H{i + 1:02d}", f"Old settlement house {i + 1}", "timber_house", (x, 146, x + 8, 153), 1, "S", "D05")
    for i, x in enumerate([652, 668, 684, 704, 722, 740])
]
TANKS = [dict(id=f"W04{c}", name="Fuel tank", cx=x, cz=388, r=5, h=9, district="D06") for c, x in zip("abc", (694, 706, 718))]
RUINS = [  # drowned village 'Stara Varda' on the reservoir bench: (id, rect, wall height)
    ("V01", (96, 204, 103, 210), 2), ("V02", (112, 196, 119, 203), 3), ("V03", (126, 206, 134, 212), 2),
    ("V04", (110, 222, 117, 229), 1), ("V05", (130, 224, 137, 230), 2), ("V06", (160, 208, 168, 215), 3),
    ("V07", (172, 222, 179, 228), 2), ("V08", (146, 216, 153, 222), 1), ("V09", (84, 216, 90, 222), 2),
    ("V10", (186, 206, 193, 212), 1),
]
CHURCH = dict(id="V11", name="St. Varda church ruin", nave=(140, 182, 150, 202), tower=(142, 174, 148, 180), tower_h=26)
LANDMARKS = [
    dict(id="L01", name="Relay mast", x=610, z=34, h=44, kind="lattice_mast"),
    dict(id="L02", name="Boiler chimney", x=798, z=243, h=34, kind="chimney"),
    dict(id="L03", name="Spillway gantry crane", x=266, z=288, h=12, kind="gantry"),
    dict(id="L04", name="Drowned church tower", x=145, z=177, h=26, kind="tower"),
    dict(id="L05", name="Point block 'Svecha'", x=573, z=185, h=38, kind="tower"),
    dict(id="L06", name="Batching plant tower", x=525, z=389, h=22, kind="industrial"),
]
PYLONS = [(462, 176), (500, 150), (560, 120), (640, 96), (730, 84), (830, 78)]
