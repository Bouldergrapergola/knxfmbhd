"""Block appearance tables for previews (ADVANTAGE-authored approximate colours;
no Mojang textures are used or shipped) and coarse shape classes for meshing."""
from .world import split_state

COLOR = {
    "stone": (125, 125, 125), "andesite": (136, 136, 137), "polished_andesite": (132, 134, 133),
    "tuff": (108, 109, 102), "deepslate": (80, 80, 82), "cobblestone": (127, 127, 127), "sand": (219, 207, 163),
    "mossy_cobblestone": (110, 118, 94), "gravel": (131, 127, 126), "dirt": (120, 92, 68),
    "coarse_dirt": (110, 90, 72), "rooted_dirt": (144, 103, 76), "grass_block": (90, 114, 74),
    "podzol": (86, 70, 48), "moss_block": (89, 109, 45), "mud": (60, 57, 60), "packed_mud": (142, 106, 79),
    "clay": (160, 166, 179), "calcite": (223, 224, 220), "diorite": (188, 188, 188),
    "granite": (149, 103, 85), "bedrock": (85, 85, 85), "water": (44, 74, 110),
    "light_gray_concrete": (128, 129, 125), "gray_concrete": (54, 57, 61), "white_concrete": (207, 213, 214),
    "black_concrete": (8, 10, 15), "yellow_concrete": (240, 175, 21), "red_concrete": (142, 32, 32),
    "smooth_stone": (158, 158, 158), "stone_brick": (122, 121, 122), "stone_bricks": (122, 121, 122),
    "cracked_stone_bricks": (118, 117, 118), "mossy_stone_bricks": (115, 121, 105),
    "smooth_basalt": (72, 72, 78), "polished_deepslate": (72, 72, 73), "deepslate_tiles": (54, 54, 55),
    "deepslate_tile": (54, 54, 55), "deepslate_bricks": (70, 70, 71), "cobbled_deepslate": (77, 77, 80),
    "bricks": (150, 97, 83), "brick": (150, 97, 83), "mud_bricks": (137, 103, 79), "mud_brick": (137, 103, 79),
    "smooth_sandstone": (216, 203, 155), "cut_sandstone": (211, 197, 149), "sandstone": (216, 203, 155),
    "terracotta": (152, 94, 67), "cyan_terracotta": (86, 91, 91), "light_blue_terracotta": (113, 108, 137),
    "yellow_terracotta": (186, 133, 35), "white_terracotta": (209, 178, 161), "red_terracotta": (143, 61, 46),
    "orange_terracotta": (161, 83, 37), "brown_terracotta": (77, 51, 35), "gray_terracotta": (57, 42, 35),
    "light_gray_terracotta": (135, 106, 97), "green_terracotta": (76, 83, 42),
    "spruce_planks": (114, 84, 48), "spruce": (114, 84, 48), "spruce_log": (58, 37, 16),
    "stripped_spruce_log": (115, 89, 52), "spruce_leaves": (43, 70, 43), "birch_leaves": (118, 142, 62),
    "birch_log": (216, 215, 210), "birch_planks": (192, 175, 121), "birch": (192, 175, 121),
    "oak_planks": (162, 130, 78), "oak": (162, 130, 78), "oak_log": (109, 85, 50),
    "dark_oak_planks": (66, 43, 20), "dark_oak": (66, 43, 20), "dark_oak_log": (60, 46, 26),
    "glass": (150, 185, 195), "glass_pane": (150, 185, 195), "light_gray_stained_glass_pane": (140, 150, 150),
    "iron_bars": (120, 123, 120), "iron_block": (215, 215, 215), "iron_door": (190, 190, 190),
    "iron_trapdoor": (190, 190, 190), "chain": (60, 66, 80), "anvil": (68, 68, 68),
    "waxed_oxidized_cut_copper": (79, 153, 126), "waxed_weathered_cut_copper": (109, 145, 107),
    "waxed_oxidized_copper": (82, 162, 132), "waxed_exposed_copper": (161, 125, 103),
    "rail": (120, 108, 88), "dirt_path": (148, 121, 65), "short_grass": (96, 122, 76), "fern": (88, 120, 70),
    "dead_bush": (107, 78, 40), "ladder": (124, 96, 54), "lantern": (255, 200, 120), "sea_lantern": (200, 230, 225),
    "redstone_lamp": (255, 190, 110), "barrel": (120, 88, 52), "chest": (160, 115, 40), "hay_block": (166, 139, 12),
    "white_wool": (233, 236, 236), "coal_block": (16, 15, 15), "quartz_block": (235, 229, 222),
    "quartz_pillar": (235, 230, 224), "smooth_quartz": (235, 229, 222), "bookshelf": (117, 94, 59),
    "crafting_table": (120, 84, 50), "furnace": (110, 110, 110), "blast_furnace": (80, 80, 82),
    "cauldron": (72, 72, 72), "hopper": (72, 72, 72), "dispenser": (110, 110, 110), "observer": (100, 100, 100),
    "andesite_wall": (136, 136, 137), "netherite_block": (66, 61, 63), "lodestone": (147, 149, 152),
    "tinted_glass": (44, 38, 46), "scaffolding": (170, 131, 73), "bone_block": (209, 206, 179),
    "gray_carpet": (62, 68, 71), "red_carpet": (160, 39, 34), "green_carpet": (84, 109, 27),
    "light_gray_carpet": (142, 142, 134), "cyan_carpet": (21, 137, 145), "brown_carpet": (114, 71, 40),
    "polished_tuff": (97, 104, 99), "tuff_bricks": (98, 102, 95), "tuff_brick": (98, 102, 95),
    "smooth_stone_slab": (158, 158, 158), "heavy_weighted_pressure_plate": (220, 220, 220),
    "exposed_copper": (161, 125, 103), "lightning_rod": (197, 111, 83), "stonecutter": (120, 118, 115),
    "loom": (140, 120, 90), "composter": (112, 70, 31), "smoker": (85, 83, 81), "lectern": (160, 125, 75),
    "yellow_wool": (248, 197, 39), "black_wool": (20, 21, 25), "red_wool": (160, 39, 34), "gray_wool": (62, 68, 71),
    "light_gray_wool": (142, 142, 134), "green_wool": (84, 109, 27), "cyan_wool": (21, 137, 145),
    "brown_wool": (114, 71, 40), "blue_wool": (53, 57, 157), "white_carpet": (233, 236, 236),
    "flower_pot": (124, 68, 53), "cobweb": (228, 233, 234), "oak_wall_sign": (162, 130, 78),
    "bell": (253, 235, 110), "grindstone": (140, 140, 140), "brewing_stand": (122, 100, 80),
    "note_block": (88, 58, 40), "jukebox": (93, 64, 47), "target": (226, 170, 157), "tnt": (142, 62, 53),
}
EMISSIVE = {"lantern", "sea_lantern", "glowstone", "shroomlight", "torch", "wall_torch", "soul_lantern", "end_rod"}
INVISIBLE = {"air", "cave_air", "barrier", "light", "structure_void", "lever", "stone_button", "oak_wall_sign",
             "tripwire", "cobweb"}
PLANT = {"short_grass", "fern", "dead_bush", "tall_grass", "large_fern", "dandelion", "poppy", "sweet_berry_bush",
         "brown_mushroom"}
_missing = set()


def base_name(state):
    return split_state(state)[0].split(":", 1)[1]


def color_of(state):
    n = base_name(state)
    if n in COLOR:
        return COLOR[n]
    for suf in ("_slab", "_stairs", "_wall", "_fence", "_fence_gate", "_trapdoor", "_door", "_pressure_plate", "_button"):
        if n.endswith(suf):
            b = n[:-len(suf)]
            for cand in (b, b + "s", b + "_planks", b + "_block"):
                if cand in COLOR:
                    return COLOR[cand]
    _missing.add(n)
    return (128, 128, 128)


def missing_colors():
    return sorted(_missing)


def shape_of(state):
    """Coarse render class: (kind, boxes). kind in cube|none|water|glass|emissive|boxes."""
    name, p = split_state(state)
    n = name.split(":", 1)[1]
    if n in INVISIBLE:
        return "none", None
    if n == "water":
        return "water", None
    if n in EMISSIVE or (n == "redstone_lamp" and p.get("lit") == "true"):
        return "emissive", [(0.3, 0.1, 0.3, 0.7, 0.7, 0.7)] if "lantern" in n and n != "sea_lantern" else [(0, 0, 0, 1, 1, 1)]
    if n in PLANT:
        return "boxes", [(0.3, 0, 0.3, 0.7, 0.55, 0.7)]
    thin = "glass_pane" in n or n == "iron_bars"
    if thin or n.endswith("_fence") or n.endswith("_wall") or n == "chain":
        ew = p.get("east") in ("true", "low", "tall") or p.get("west") in ("true", "low", "tall")
        ns = p.get("north") in ("true", "low", "tall") or p.get("south") in ("true", "low", "tall")
        a, b = (0.44, 0.56) if thin else (0.3, 0.7)
        h = 1.0
        boxes = []
        if ew:
            boxes.append((0, 0, a, 1, h, b))
        if ns:
            boxes.append((a, 0, 0, b, h, 1))
        if not boxes:
            boxes.append((a, 0, a, b, h, b))
        return ("glass" if "glass" in n else "boxes"), boxes
    if "glass" in n:
        return "glass", [(0, 0, 0, 1, 1, 1)]
    if n.endswith("_slab"):
        t = p.get("type", "bottom")
        return ("cube", None) if t == "double" else ("boxes", [(0, 0, 0, 1, .5, 1)] if t == "bottom" else [(0, .5, 0, 1, 1, 1)])
    if n.endswith("_stairs"):
        f = p.get("facing", "north")
        top = p.get("half") == "top"
        lo = (0, .5, 0, 1, 1, 1) if top else (0, 0, 0, 1, .5, 1)
        y0, y1 = (0, .5) if top else (.5, 1)
        hi = {"east": (.5, y0, 0, 1, y1, 1), "west": (0, y0, 0, .5, y1, 1),
              "south": (0, y0, .5, 1, y1, 1), "north": (0, y0, 0, 1, y1, .5)}[f]
        return "boxes", [lo, hi]
    if n.endswith("_carpet") or n.endswith("pressure_plate") or n == "rail" or n == "snow":
        return "boxes", [(0, 0, 0, 1, 0.07, 1)]
    if n.endswith("_trapdoor"):
        return "boxes", [(0, .82, 0, 1, 1, 1)] if p.get("half") == "top" else [(0, 0, 0, 1, .18, 1)]
    if n.endswith("_door"):
        f = p.get("facing", "north")
        return "boxes", [{"north": (0, 0, .82, 1, 1, 1), "south": (0, 0, 0, 1, 1, .18),
                          "east": (0, 0, 0, .18, 1, 1), "west": (.82, 0, 0, 1, 1, 1)}[f]]
    if n == "ladder":
        f = p.get("facing", "north")
        return "boxes", [{"north": (0, 0, .9, 1, 1, 1), "south": (0, 0, 0, 1, 1, .1),
                          "east": (0, 0, 0, .1, 1, 1), "west": (.9, 0, 0, 1, 1, 1)}[f]]
    if n == "dirt_path":
        return "cube", None
    if n in ("flower_pot", "brewing_stand", "bell", "lightning_rod"):
        return "boxes", [(.35, 0, .35, .65, .5, .65)]
    if n in ("cauldron", "hopper", "anvil", "lectern", "grindstone", "stonecutter", "scaffolding"):
        return "boxes", [(.1, 0, .1, .9, .8, .9)]
    return "cube", None
