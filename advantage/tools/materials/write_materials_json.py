"""Write assets/materials/materials.json from the registry below + measured mean albedo of each set."""
import json, os
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "materials"))

# id: (tile_m [u,v], category, uses, pbr_notes, base colour words, flags)
REG = {
 "concrete_cast_aged": (2.0, "mineral", "dam face, powerhouse walls, retaining walls, plinths",
   "board-formed, 125 mm boards, tie holes (half plugged), lift joint at 1.25 m with lime bleed and wet tracks; roughness 0.8-0.95",
   "mid grey, slightly warm", dict(periodic_by_design=True)),
 "concrete_spalled": (2.0, "mineral", "damaged walls and slabs, penstock gallery, spillway piers",
   "spalls with fractured aggregate, exposed rebar (30/42 mm cover), rust run-off, efflorescence at rims; height range 52 mm",
   "grey with rust-orange bars and pale spalls", {}),
 "paint_steel_reseda_worn": (1.0, "painted_metal", "machine housings, generator enclosures, gates, door leaves, railings",
   "reseda machine enamel over red-oxide primer over steel; chips follow edges, rivets and seams (exposure-driven); rust bleeds downward; satin, roughness 0.4-0.6; bare steel patches metallic=1",
   "grey-green (82,97,78)", dict(periodic_by_design=True)),
 "paint_steel_ivory_worn": (1.0, "painted_metal", "instrument panels, control desks, relay cabinets, cream enamel covers",
   "ivory enamel yellowed with age, crazed, corner screws with grease halos, butt gaps; chips reveal older reseda coat then primer",
   "cream/ivory (205,198,170)", dict(periodic_by_design=True)),
 "steel_rust_heavy": (1.0, "metal", "stripped/exposed plate, neglected pipework, gate leaves, tanks",
   "blistered rust scale, flaked pits, remnants of green paint, run-off; roughness 0.85-0.98; metallic only on bare patches",
   "oxide orange-brown", {}),
 "steel_galvanised": (1.0, "metal", "cable trays, ducts, roof sheet, galvanised cabinets, fixings",
   "spangled zinc, white-rust bloom near moisture sources, scratches exposing steel with rust specks; metallic 1",
   "light grey-blue", {}),
 "steel_checker_plate": (1.0, "metal", "walkway and platform floors, stair treads, catwalks",
   "32 lugs/m (31 mm pitch), alternating 90 degree bars, lug crowns polished in walking lanes, grime in valleys; height 3 mm",
   "dark steel with bright worn crowns", dict(periodic_by_design=True)),
 "wood_planks_weathered": (1.0, "wood", "decking, pallets, site huts, shelving, crates",
   "8 planks per metre (125 mm), staggered butt joints, nail heads, checks along grain, silver-grey weathering, damp mould low",
   "grey-brown", dict(periodic_by_design=True)),
 "rubber_black_worn": (0.4, "rubber", "stud floor mats, stair nosing, cable boots, gaskets",
   "25 mm pitch round studs, worn flat and shiny in traffic zones, dust in valleys, one tear",
   "near-black", dict(periodic_by_design=True)),
 "glass_dirty": (1.0, "glass", "window panes, instrument glazing, control-room glass",
   "TRANSMISSIVE material: use albedo as tint/dirt colour, roughness from ORM, transmission weight from glass_dirty_transmission.png (1 = clear); dirt gathers toward the bottom edge, rain tracks wash clean lines, hand-wiped arc, dried water spots",
   "pale green tint with brown dust", dict(transmission=True)),
 "brick_red_weathered": (1.0, "mineral", "boiler house, workshops, settlement walls, chimneys",
   "running bond, 4 bricks per metre, 14 courses; per-brick colour, recessed eroded mortar, efflorescence, sooty upper arrises washing down, spalled faces",
   "red-brown with grey mortar", dict(periodic_by_design=True)),
 "plaster_peeling": (1.0, "mineral", "interior walls of offices and corridors",
   "pale green paint over older ochre coat over plaster over brick (same scale as brick_red_weathered); loss concentrated at the wall head where water enters; curled paint lips, salts at plaster edge",
   "pale green-grey", {}),
 "asphalt_cracked": (2.0, "mineral", "roads, yards, parking, settlement lanes",
   "aggregate speckle, wheel-path polish at x=0.33 m and x=0.76 of the tile, alligator cracking zone, 3 sealed patch repairs, pothole, oil stains",
   "dark grey", {}),
 "floor_industrial_painted": (2.0, "floor", "machine hall floor, workshops, corridors",
   "grey-green floor paint worn through to polished slab along two walking routes, yellow safety line eaten away where crossed, 1 m saw-cut joints with chipped arrises, forklift arcs, oil",
   "grey-green over concrete", dict(periodic_by_design=True)),
 "tile_ceramic_white_glazed": (0.9, "ceramic", "washrooms, laboratory, control-room dado, kitchen",
   "6x6 tiles of 150 mm with 3 mm grout, crazing, corner chips (biscuit visible), two missing tiles, yellowed replacement tiles, grime in grout, rust trail from a bracket",
   "white", dict(periodic_by_design=True)),
 "terrazzo_floor": (1.0, "floor", "entrance hall, administration corridor, stair landings",
   "cream matrix with three chip scales and five stone colours, brass divider strips on the 1 m grid, polish worn along a traffic path, one long crack",
   "cream with green/terracotta/black chips", {}),
 "trim_industrial": ([1.024, 1.024], "trim_sheet", "hazard stripes, edge strips, bolt rows, gaskets, cable-tray rails, kick plates, door frames",
   "8 bands of 128 px (1 px = 1 mm); tile in U only; see trim_industrial/trim_bands.json for V ranges; UV-map strips into one band, never cross bands",
   "mixed", dict(tileable_axes="x", periodic_by_design=True)),
 "signage_atlas": ([2.048, 2.048], "atlas", "fictional signage plates (see signage_atlas/atlas_cells.json)",
   "2048x2048 atlas, not tileable; 4x4 grid of 512 cells plus non-square cells, enamel and painted steel plates, some faded, chipped and rust-bled",
   "mixed", dict(tileable_axes="")),
}


def main():
    mats = []
    for mid, (tile, cat, uses, notes, base, flags) in REG.items():
        d = os.path.join(ROOT, mid)
        if not os.path.isdir(d):
            continue
        files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        a = np.asarray(Image.open(os.path.join(d, f"{mid}_albedo.png")).convert("RGB"), np.float32).reshape(-1, 3).mean(0)
        e = dict(id=mid, category=cat, files={f.split(mid + "_")[1][:-4]: f"{mid}/{f}" for f in files if f.startswith(mid + "_")},
                 resolution=list(Image.open(os.path.join(d, f"{mid}_albedo.png")).size),
                 tile_size_m=tile if isinstance(tile, list) else [tile, tile],
                 intended_use=uses, pbr_notes=notes, base_colour=base,
                 mean_albedo_srgb=[int(round(x)) for x in a],
                 normal_convention="OpenGL (+Y up), tangent space", orm="R=AO G=roughness B=metallic",
                 transmission=bool(flags.get("transmission", False)),
                 tileable_axes=flags.get("tileable_axes", "xy"), periodic_by_design=bool(flags.get("periodic_by_design", False)))
        mats.append(e)
    doc = dict(library="SPILLWAY / ZODIAC industrial material library", version=1, generator="tools/materials/build_materials.py",
               colour_space=dict(albedo="sRGB", normal="linear", orm="linear"), materials=mats)
    json.dump(doc, open(os.path.join(ROOT, "materials.json"), "w"), indent=1)
    print(len(mats), "materials")


if __name__ == "__main__":
    main()
