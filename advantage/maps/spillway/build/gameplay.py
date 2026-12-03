"""Abstract gameplay metadata for SPILLWAY (schema 0.1).

Engine-agnostic on purpose: ids, positions (block coords x,y,z), volumes and tags
only. Archetypes, tiers and conditions are hints for the gameplay programmer, not
bindings to any ZODIAC runtime system. Outdoor Y values are resolved from the
built terrain; interior positions are explicit.
"""
import numpy as np

import plan as P


def build(w, ctx):
    Hi = ctx["Hi"]
    A = ctx["placements"].anchors if ctx.get("placements") else {}

    def g(x, z):
        return [int(x), int(Hi[x, z]) + 1, int(z)]

    fy = {b["id"]: b["floor_y"] for b in ctx["buildings_resolved"]}

    def fb(bid, x, z):
        return [int(x), fy[bid] + 1, int(z)]
    bell = [144, ctx["church_gy"] + 19, 177]

    def rect_region(i, name, rect, **kw):
        x0, z0, x1, z1 = rect
        return dict(id=i, name=name, rect=list(rect), y_ref=int(np.median(Hi[x0:x1 + 1, z0:z1 + 1])) + 1, **kw)
    spawns = [
        rect_region("PS_SLIDE", "Foot of the Slide", (66, 236, 92, 262), group="WEST"),
        rect_region("PS_OLDSHORE", "Shoreline trail", (176, 128, 206, 148), group="WEST"),
        rect_region("PS_SOUTHBENCH", "South drawdown bench", (150, 318, 190, 340), group="WEST"),
        rect_region("PS_QUARRYROAD", "Upper Road below the quarry", (522, 92, 548, 104), group="NORTH"),
        rect_region("PS_NSLOPE", "Upper Road above the old settlement", (680, 100, 712, 118), group="NORTH"),
        rect_region("PS_EASTGATE", "East narrows, north bank", (856, 286, 880, 302), group="EAST"),
        rect_region("PS_RAILEAST", "Rail spur, east end", (790, 388, 826, 400), group="EAST"),
        rect_region("PS_SOUTHTRACK", "South bank track", (440, 318, 470, 340), group="SOUTH"),
        rect_region("PS_WORKSWEST", "Works yard, west gate", (504, 378, 518, 400), group="SOUTH"),
    ]
    extracts = [
        dict(id="EX_CORDON", name="East Cordon", pos=g(886, 304), radius=6, kind="always", groups=["WEST", "NORTH", "SOUTH"]),
        dict(id="EX_RAILTUNNEL", name="Rail Tunnel", pos=[886, 69, 412], radius=4, kind="always", groups=["WEST", "NORTH"]),
        dict(id="EX_NWBARRIER", name="Upper Road Barrier", pos=g(252, 106), radius=6, kind="always", groups=["EAST", "SOUTH"]),
        dict(id="EX_SLIDE", name="Over the Slide", pos=g(56, 300), radius=5, kind="conditional",
             condition="carry item tagged climbing_gear", groups=["EAST", "SOUTH", "NORTH"]),
        dict(id="EX_QUARRY", name="Quarry Haul Road", pos=g(500, 24), radius=5, kind="paid_single_use", groups=["ALL"]),
        dict(id="EX_DIVERSION", name="Diversion Tunnel Hatch", pos=[290, 72, 330], radius=3, kind="conditional",
             condition="IO_RELAY_BREAKER switched on this raid", groups=["ALL"]),
        dict(id="EX_SKIFF", name="Reservoir Skiff", pos=[226, 77, 286], radius=4, kind="cooperative",
             condition="two players from different squads, or item tagged fuel_can", groups=["EAST", "SOUTH"]),
    ]
    npcs = [
        rect_region("NPC_TOWN_SQUARE", "Square and House of Culture", (590, 150, 646, 210), archetype="scavenger", count=[3, 6]),
        rect_region("NPC_APARTMENTS", "Microdistrict courtyards", (646, 170, 786, 240), archetype="scavenger", count=[4, 8]),
        rect_region("NPC_RIVERSIDE", "School, clinic, bus station", (536, 268, 792, 294), archetype="scavenger", count=[2, 5]),
        rect_region("NPC_WORKS", "Rail works yard", (504, 376, 722, 424), archetype="scavenger", count=[3, 6]),
        rect_region("NPC_VILLAGE", "Drowned village", (84, 170, 196, 232), archetype="scavenger", count=[2, 4]),
        rect_region("NPC_SWITCHYARD", "Switchyard", (430, 186, 494, 236), archetype="guard", count=[2, 3]),
        rect_region("NPC_QUARRY", "Quarry benches", (452, 20, 548, 96), archetype="sniper", count=[1, 2]),
        rect_region("NPC_CORDON", "East cordon checkpoint", (820, 258, 856, 290), archetype="elite_guard", count=[3, 4]),
        dict(id="NPC_CREST_PATROL", name="Dam crest patrol", archetype="guard", count=[2, 3],
             path=[[267, 127, 124], [267, 127, 258], [267, 127, 388]]),
        dict(id="NPC_BOSS_POWERHOUSE", name="Powerhouse holdout ('the Shift Engineer')", archetype="boss", count=[1, 1],
             escort=[3, 4], spawn_chance=0.3, anchors=[A["control_room"], A["boss_camp"], A["turbine_gallery"]]),
    ]
    L = lambda i, name, bld, tier, tags, **kw: dict(id=i, name=name, building=bld, tier=tier, tags=tags, **kw)  # noqa: E731
    loot = [
        L("LZ_P01_CONTROL", "Unit control room and relay room", "P01", 5, ["electronics", "documents", "keys"],
          locked="KEY_CONTROL_GALLERY", rooms=["P01-control", "P01-relay", "P01-office"]),
        L("LZ_P01_HALL", "Generator floor, erection bay and unit 3 pit", "P01", 3, ["tools", "industrial", "copper"],
          rooms=["P01-hall", "P01-erection-bay"]),
        L("LZ_P01_SERVICE", "Workshop, spares store and switchgear room", "P01", 3, ["tools", "electronics", "industrial"],
          rooms=["P01-workshop", "P01-stores", "P01-switchgear"]),
        L("LZ_P01_TURBINE", "Turbine gallery (partly flooded)", "P01", 4, ["stash", "copper"], rooms=["P01-turbine-gallery"]),
        L("LZ_A01_OFFICES", "Service block offices and archive", "A01", 3, ["documents", "valuables", "keys"],
          rooms=["A01-chief", "A01-maint", "A01-drawing", "A01-archive", "A01-guard"]),
        L("LZ_A01_SERVICES", "Service block lockers, canteen, battery room", "A01", 2, ["clothing", "provisions", "electronics"],
          rooms=["A01-lockers", "A01-canteen", "A01-battery", "A01-comms"]),
        L("LZ_DAM_HIGH_ADIT", "Upper gallery north dead end", "D01", 4, ["stash", "military"]),
        L("LZ_DAM_LOW", "Lower gallery", "D01", 2, ["tools", "industrial"]),
        L("LZ_P04_HOIST", "Spillway hoist house", "P04", 3, ["tools", "keys"]),
        L("LZ_P02_RELAY", "Relay house", "P02", 4, ["electronics"], locked="KEY_RELAY_HOUSE"),
        L("LZ_T02_ADMIN", "Hydro administration offices and safe room", "T02", 4, ["documents", "valuables", "safe"]),
        L("LZ_T11_STORE", "Univermag and canteen", "T11", 2, ["provisions", "consumer"]),
        L("LZ_T12_CLINIC", "Polyclinic", "T12", 3, ["medical"]),
        L("LZ_T09_SCHOOL", "School", "T09", 1, ["household", "books"]),
        L("LZ_T01_CULTURE", "House of Culture, projection booth", "T01", 3, ["valuables", "electronics"], locked="KEY_PROJECTION"),
        L("LZ_T08_ROOF", "Point block top floors", "T08", 3, ["valuables", "overwatch"]),
        L("LZ_APARTMENTS", "Apartment blocks 3-7", "T03,T04,T05,T06,T07", 2, ["household", "valuables"], locked_fraction=0.15),
        L("LZ_T13_BOILER", "Boiler house", "T13", 2, ["tools", "fuel"]),
        L("LZ_T14_FIRE", "Fire station", "T14", 3, ["medical", "tools"]),
        L("LZ_W02_SHED", "Rail goods shed", "W02", 3, ["industrial", "weapon_parts", "crates"]),
        L("LZ_W03_MOTORPOOL", "Motor pool", "W03", 3, ["vehicle_parts", "fuel", "tools"]),
        L("LZ_W04_TANKS", "Fuel depot", "W04a,W04b,W04c", 2, ["fuel"]),
        L("LZ_WAGONS", "Stranded wagons", "D06", 3, ["crates", "provisions"]),
        L("LZ_Q01_CRUSHER", "Crusher house", "Q01", 2, ["tools"]),
        L("LZ_Q_MAGAZINE", "Explosives magazine (planned)", "D07", 4, ["explosives"], locked="KEY_MAGAZINE"),
        L("LZ_V11_BELFRY", "Church belfry", "V11", 3, ["valuables", "relic", "overwatch"]),
        L("LZ_VILLAGE", "Silted cellars", "D04", 1, ["relic", "household"]),
        L("LZ_C01_CORDON", "Cordon post", "C01", 4, ["military"], guarded_by="NPC_CORDON"),
        L("LZ_TN1_CACHE", "Diversion tunnel smugglers' cache", "TN1", 3, ["stash"]),
    ]
    pois = [dict(id=d["id"], name=d["name"], kind="district", role=d["role"],
                 centroid=[int(np.mean([p[0] for p in d["poly"]])), int(np.mean([p[1] for p in d["poly"]]))])
            for d in P.DISTRICTS]
    pois += [dict(id=m["id"], name=m["name"], kind="landmark", pos=g(m["x"], m["z"]), height=m["h"]) for m in P.LANDMARKS]
    quests = [
        dict(id="QL_GATE3", name="Jammed gate No. 3", pos=[266, 127, 288], tags=["inspect", "photograph"]),
        dict(id="QL_LOGBOOK", name="Shift logbook, control room", pos=A["logbook"], tags=["retrieve", "documents"]),
        dict(id="QL_UNIT3", name="Unit 3 turbine pit", pos=A["g3_pit_bottom"], tags=["plant_item", "inspect"]),
        dict(id="QL_BELFRY", name="Drowned church bell", pos=bell, tags=["interact", "signal"]),
        dict(id="QL_ADMIN_SAFE", name="Payroll safe", pos=fb("T02", 575, 232), tags=["retrieve", "valuables"]),
        dict(id="QL_T2", name="Burnt transformer T2", pos=g(455, 226), tags=["inspect", "sample"]),
        dict(id="QL_BOILER", name="Boiler house main valve", pos=fb("T13", 784, 243), tags=["interact"]),
        dict(id="QL_SLIDE_SCAR", name="Survey marker on the Slide", pos=g(40, 250), tags=["mark", "survey"]),
        dict(id="QL_CLINIC", name="Clinic dispensary", pos=fb("T12", 775, 282), tags=["retrieve", "medical"]),
        dict(id="QL_WAGON", name="Sealed wagon", pos=[605, 70, 404], tags=["unlock", "retrieve"]),
    ]
    inter = [
        dict(id="IO_RELAY_BREAKER", name="110 kV breaker control", pos=fb("P02", 482, 195), effect="EV_POWER_RESTORE"),
        dict(id="IO_BOTTOM_OUTLET", name="Bottom outlet hoist", pos=fb("P04", 263, 391), effect="EV_OUTLET_SURGE"),
        dict(id="IO_CREST_BARRIER", name="Crest road barrier", pos=[267, 127, 122], effect="toggle_passage"),
        dict(id="IO_ADIT_DOOR", name="Gallery adit door", pos=A["adit_door"], effect="door", locked="KEY_GALLERY"),
        dict(id="IO_TOE_STAIR", name="Dam face maintenance stair (bottom)", pos=A["toe_stair_bottom"], effect="route"),
        dict(id="IO_DIVERSION_HATCH", name="Diversion tunnel hatch", pos=[290, 72, 330], effect="EX_DIVERSION"),
        dict(id="IO_CHURCH_BELL", name="Church bell", pos=bell, effect="EV_BELL"),
        dict(id="IO_FIRE_SIREN", name="Fire station siren", pos=fb("T14", 599, 280), effect="EV_SIREN"),
    ]
    restricted = [
        dict(id="RR_EAST_MINES", name="Cordon minefield", rect=[889, 240, 895, 420], rule="lethal_outside_extract"),
        dict(id="RR_CHUTE", name="Spillway chute", rect=[272, 264, 316, 301], rule="fall_hazard"),
        dict(id="RR_BASIN", name="Stilling basin", rect=[317, 264, 346, 301], rule="flood_during_EV_OUTLET_SURGE"),
        dict(id="RR_BUSBARS", name="Live busbars", rect=[436, 196, 474, 226], rule="electrocution_while_EV_POWER_RESTORE"),
        dict(id="RR_SLIDE", name="Unstable slide face", rect=[0, 120, 44, 430], rule="rockfall_damage_over_time"),
    ]
    events = [
        dict(id="EV_POWER_RESTORE", name="Station service power restored", trigger="IO_RELAY_BREAKER", duration_s=420,
             effects=["dam and powerhouse lights on", "EX_DIVERSION enabled", "RR_BUSBARS lethal", "audible hum"]),
        dict(id="EV_OUTLET_SURGE", name="Bottom outlet surge", trigger="IO_BOTTOM_OUTLET", warning_s=30, duration_s=90,
             effects=["RR_BASIN floods", "tailrace crossing closed", "siren on crest"]),
        dict(id="EV_FOG", name="Drawdown fog bank", trigger="random_per_raid", chance=0.35, area="D04",
             effects=["visibility under 40 m in D04 and D08"]),
        dict(id="EV_BELL", name="Church bell", trigger="IO_CHURCH_BELL", effects=["map-wide audio cue", "NPC_VILLAGE alerted"]),
        dict(id="EV_SIREN", name="Town siren", trigger="IO_FIRE_SIREN", effects=["NPC_TOWN_SQUARE converge on T14"]),
    ]
    gp = dict(schema="zodiac.advantage.gameplay/0.1", map=P.MAP["id"], units="blocks", axes="x east, y up, z south",
              player_spawn_regions=spawns, extraction_zones=extracts, npc_spawn_regions=npcs, loot_zones=loot,
              containers=ctx["containers"], points_of_interest=pois, quest_locations=quests,
              interactive_objects=inter, restricted_regions=restricted, environmental_events=events,
              rooms=ctx["placements"].rooms if ctx.get("placements") else [],
              assumptions=["10-14 players per raid, 35-40 min raid (design target, untested)",
                           "spawn group -> allowed extracts mapping is a proposal",
                           "keys, items and NPC archetypes are placeholder tags"])
    gp["validation"] = validate(w, gp)
    return gp


def validate(w, gp):
    bad, y0 = [], w.y0
    from zworld.reach import passable_ids
    passable = set(int(i) for i in passable_ids(w))

    def standable(pos, ident):
        x, y, z = pos
        if not w.inb(x, y, z):
            bad.append(f"{ident}: out of bounds {pos}")
            return
        if int(w.b[x, z, y - y0]) not in passable or int(w.b[x, z, y + 1 - y0]) not in passable:
            bad.append(f"{ident}: blocked at {pos} ({w.palette[w.b[x, z, y - y0]]})")
        elif w.b[x, z, y - 1 - y0] == 0:
            bad.append(f"{ident}: no floor under {pos}")
    for k in ("extraction_zones", "quest_locations", "interactive_objects"):
        for e in gp[k]:
            standable(e["pos"], e["id"])
    for s in gp["player_spawn_regions"] + [n for n in gp["npc_spawn_regions"] if "rect" in n]:
        x0, z0, x1, z1 = s["rect"]
        if not (0 <= x0 <= x1 < w.sx and 0 <= z0 <= z1 < w.sz):
            bad.append(f"{s['id']}: rect out of bounds")
    ex = {e["id"]: np.array(e["pos"]) for e in gp["extraction_zones"]}
    dmin = {}
    for s in gp["player_spawn_regions"]:
        c = np.array([(s["rect"][0] + s["rect"][2]) / 2, s["y_ref"], (s["rect"][1] + s["rect"][3]) / 2])
        ok = [e for e in gp["extraction_zones"] if s["group"] in e["groups"] or "ALL" in e["groups"]]
        d = {e["id"]: int(np.linalg.norm((ex[e["id"]] - c)[[0, 2]])) for e in ok}
        dmin[s["id"]] = d
        if not [v for k, v in d.items() if v >= 250]:
            bad.append(f"{s['id']}: no assigned extract further than 250 m")
    return dict(ok=not bad, problems=bad, spawn_to_extract_m=dmin,
                counts={k: len(v) for k, v in gp.items() if isinstance(v, list)})
