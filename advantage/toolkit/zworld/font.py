"""3x5 block pixel font for large painted wall lettering (unit numbers, codes)."""
GLYPHS = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "011", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
    "G": ["111", "100", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "A": ["010", "101", "111", "101", "101"], "R": ["110", "101", "110", "101", "101"],
    "D": ["110", "101", "101", "101", "110"], "H": ["101", "101", "111", "101", "101"],
    "P": ["110", "101", "110", "100", "100"], "K": ["101", "101", "110", "101", "101"],
    "-": ["000", "000", "111", "000", "000"], " ": ["000", "000", "000", "000", "000"],
    "S": ["111", "100", "111", "001", "111"], "T": ["111", "010", "010", "010", "010"],
    "N": ["101", "111", "111", "101", "101"], "E": ["111", "100", "110", "100", "111"],
}


def text_cells(txt, gap=1):
    """Yield (col, row_from_top) pixels for a string."""
    c0 = 0
    for ch in txt.upper():
        g = GLYPHS.get(ch, GLYPHS[" "])
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "1":
                    yield c0 + c, r
        c0 += 3 + gap


def paint_text(w, txt, origin, along, top_y, st, only=None, fade=None, rng=None):
    """Paint text on a wall plane. origin=(x,z) of the first column, along='east'|'west'|'north'|'south',
    top_y = row 0. `only` restricts to blocks currently in that set of names; `fade` drops pixels."""
    D = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    dx, dz = D[along]
    n = 0
    for c, r in text_cells(txt):
        x, z, y = origin[0] + dx * c, origin[1] + dz * c, top_y - r
        if only and w.get(x, y, z).split("[")[0] not in only:
            continue
        if fade and rng is not None and rng.random() < fade:
            continue
        w.set(x, y, z, st)
        n += 1
    return n
