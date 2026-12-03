"""Shared construction for shelving_steel_a (empty) and shelving_steel_a_loaded."""
from furnkit import *   # noqa

for nm, col in (("binder_red", (118, 42, 36)), ("binder_grey", (96, 100, 98)), ("binder_blue", (50, 66, 92)),
                ("binder_black", (34, 34, 36)), ("binder_green", (60, 84, 66))):
    MATS[nm] = Mat(nm, col, 0.6, rustable=False, rust=0.0, bare_metal=False, primer=(190, 180, 150), wear=0.45, dust=0.7,
                   grime=0.6)

LEVELS = [0.15, 0.55, 0.95, 1.35, 1.75]
CODES = ["A-1", "A-2", "A-3", "A-4", "A-5"]
FX, FY = 0.48, 0.23


def holes_side(P):
    for u in (0.02, 0.14):
        z = 0.03
        while z < P.h - 0.03:
            P.rect(u - 0.003, z - 0.007, u + 0.003, z + 0.007, INK["recess"], r=0.002)
            z += 0.05


def L_poly(a=0.04, t=0.004):
    return np.array([(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)], float)


def carton(kit, x, y, z, w, d, h, rz=0.0, l1="", l2="", salt=1, xf=None, base=1.0):
    M = mul(xf if xf is not None else np.eye(4), T(x, y, z), Rz(rz))

    def front(P):
        W, H = P.w, P.h
        P.rect(W * 0.14, H * 0.2, W * 0.86, H * 0.78, Ink((206, 198, 168), 0.9, 0, 0.5))
        P.text(l1, W / 2, H * 0.58, min(H * 0.17, W * 0.095), Ink((52, 40, 36), 0.8, 0, 0.44), kind="cond")
        P.text(l2, W / 2, H * 0.36, min(H * 0.1, W * 0.06), Ink((52, 40, 36), 0.8, 0, 0.44), kind="cond")
        P.line([(0.0, H * 0.86), (W, H * 0.86)], 0.004, Ink((176, 148, 104), 0.9, 0, 0.5))

    def top(P):
        P.line([(P.w / 2, 0), (P.w / 2, P.h)], 0.003, Ink((60, 44, 30), 0.95, 0, 0.35))
        P.line([(0, P.h / 2), (P.w, P.h / 2)], 0.012, Ink((178, 150, 108), 0.9, 0, 0.5))

    return fbox(kit, "cartons", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), "card", name=f"carton{salt}", xf=M, base=base,
                paint={"front": [front], "top": [top]}, wear=0.6, dust=0.8)


def binder(kit, x, y, z, w, d, h, mat, label, salt):
    def spine(P):
        W, H = P.w, P.h
        P.rect(W * 0.12, H * 0.5, W * 0.88, H * 0.88, Ink((208, 200, 172), 0.9, 0, 0.5))
        P.text(label, W / 2, H * 0.69, W * 0.2, Ink((40, 40, 70), 0.8, 0, 0.45), kind="cond", rot=90)
        P.line([(0, H * 0.12), (W, H * 0.12)], 0.003, Ink((16, 16, 16), 0.6, 0, 0.4))
    return fbox(kit, "binders", (x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), mat, name=f"binder{salt}",
                paint={"front": [spine]}, wear=0.5, dust=0.9)


def frame(kit, loaded):
    for i, (sx, sy, rz) in enumerate(((-1, -1, 0), (1, -1, 90), (1, 1, 180), (-1, 1, 270))):
        kit.prism("uprights", f"post{i}", L_poly(), 2.0, "steel_blue_grey", xf=mul(T(sx * FX, sy * FY, 0.0), Rz(rz)),
                  paint={"side": [holes_side]}, mult=0.9, wear=0.55, rust=0.55, crease=60)
        # floor plate
        fbox(kit, "feet", (-0.03, -0.03, 0.0), (0.03, 0.03, 0.005), "black_steel", name=f"foot{i}",
             xf=T(sx * (FX - 0.015), sy * (FY - 0.015), 0.0), rust=0.8, base=0.4)
    for k, zt in enumerate(LEVELS):
        # shelf plate, folded lips, and a stencilled location code
        fbox(kit, "shelves", (-FX + 0.004, -FY, zt - 0.004), (FX - 0.004, FY, zt), "steel_grey", name=f"plate{k}", wear=0.45,
             rust=0.5, dust=0.55, paint={"top": [stain(0.2 + 0.19 * k, 0.2, 0.12, 0.08, (50, 40, 32), 0.35, 20 + k, rough=0.6),
                                                dirt_floor(0.0, 0.1)],
                                        "bottom": [chain()]}, fm={"top": {"mult": 0.9}})
        fbox(kit, "shelves", (-FX, -FY - 0.006, zt - 0.04), (FX, -FY, zt + 0.012), "steel_grey", name=f"lipf{k}", wear=0.55,
             rust=0.55, paint={"front": [lambda P, c=CODES[k]: (P.stencil(c, P.w * 0.5, P.h * 0.42, 0.03, kind="cond"),
                                                              P.rect(P.w * 0.5 - 0.06, P.h * 0.42 - 0.018, P.w * 0.5 - 0.058, P.h * 0.42 + 0.018, INK["stencil"]))]},
             fm={"front": {"mult": 0.9}})
        fbox(kit, "shelves", (-FX, FY, zt - 0.04), (FX, FY + 0.006, zt + 0.045), "steel_grey", name=f"lipb{k}", wear=0.5)
        for sx in (-1, 1):
            fbox(kit, "shelves", (sx * FX - 0.003, -FY, zt - 0.035), (sx * FX + 0.003, FY, zt), "steel_grey", name=f"lips{sx}{k}", wear=0.5, base=0.5)
        # shelf bolts at the front uprights
        for sx in (-1, 1):
            for dz in (-0.022, 0.0):
                kit.hexbolt("bolts", f"bolt{k}{sx}{dz}", mul(T(sx * (FX - 0.02), -FY - 0.001, zt + dz - 0.006), Rx(90)), 0.011, 0.005, "zinc", rust=0.5)
    # back bracing
    for sx in (-1, 1):
        bar(kit, "brace", f"brace{sx}", (-0.46 * sx, FY - 0.004, 0.3), (0.46 * sx, FY - 0.004, 1.6), 0.026, 0.003, "steel_blue_grey", up=(0, 1, 0), mult=0.4, rust=0.6)
    fbox(kit, "brace", (-FX, FY - 0.004, 1.95), (FX, FY, 1.99), "steel_blue_grey", name="topbar", wear=0.55)
    # bent flat tie rod on top cross-brace + warning plate
    fbox(kit, "plate", (-0.07, -FY - 0.001, 1.89), (0.07, -FY, 1.96), "enamel_cream", name="plate", base=1.2, wear=0.4,
         paint={"front": [lambda P: (P.text("MAX 80 kg", P.w / 2, P.h * 0.6, 0.016, Ink((30, 30, 30), 0.7, 0, 0.5), kind="cond"),
                                     P.text("PER SHELF", P.w / 2, P.h * 0.28, 0.012, Ink((30, 30, 30), 0.7, 0, 0.5), kind="cond"))]})


def contents(kit):
    z = LEVELS
    # level 1
    carton(kit, -0.26, -0.02, z[0], 0.40, 0.31, 0.22, 3, "SEALS  G3", "SET 3/4", 1)
    carton(kit, -0.25, -0.01, z[0] + 0.22, 0.36, 0.28, 0.14, -5, "PACKING", "ø120", 2)
    rbox(kit, "casing", "gearbox", 0.22, -0.02, z[0], 0.30, 0.22, 0.20, 0.03, "black_steel", mult=0.6, rust=0.7, wear=0.5, dust=0.9)
    kit.cyl("casing", "gbcap", 0.045, 0.2, 0.22, 14, "cast_iron", xf=T(0.22, -0.02, z[0]), mult=0.3)
    kit.lathe("cans", "oilcan", [(0.0, 0.0), (0.04, 0.0), (0.045, 0.01), (0.045, 0.19), (0.035, 0.2), (0.0, 0.2)], 14, "steel_cream",
              xf=T(0.40, 0.05, z[0]), mult=0.6, wear=0.7)
    # level 2: binders + small cartons
    labs = ["G1 LOG", "G2 LOG", "G3 LOG", "G4 LOG", "MAINT 74", "MAINT 75", "VALVES"]
    ms = ["binder_grey", "binder_blue", "binder_red", "binder_black", "binder_green", "binder_grey", "binder_blue"]
    x = -0.435
    for i, (lb, m) in enumerate(zip(labs, ms)):
        w = 0.05 + 0.006 * (i % 3)
        x += w / 2
        if i == 5:
            x += 0.01
        binder(kit, x, -0.04, z[1], w, 0.30, 0.31 - 0.01 * (i % 2), m, lb, i)
        x += w / 2 + 0.002
    carton(kit, 0.31, -0.03, z[1], 0.20, 0.18, 0.14, 8, "FUSE 6A", "x 200", 3)
    carton(kit, 0.31, -0.03, z[1] + 0.14, 0.18, 0.16, 0.12, -12, "FUSE 10A", "x 100", 4)
    carton(kit, 0.12, 0.0, z[1], 0.14, 0.16, 0.10, 0, "LAMP", "E27", 5)
    # level 3: bearing housings, flange, hose coil
    for i, x0 in enumerate((-0.30, -0.06)):
        kit.lathe("housings", f"bh{i}", [(0.0, 0.0), (0.075, 0.0), (0.075, 0.02), (0.06, 0.03), (0.06, 0.09), (0.075, 0.1), (0.075, 0.115), (0.0, 0.115)], 18,
                  "cast_iron", xf=T(x0, 0.0, z[2]), mult=0.6, rust=0.7, wear=0.0, crease=40)
        kit.cyl("housings", f"bhh{i}", 0.032, 0.115, 0.118, 14, "black_steel", xf=T(x0, 0.0, z[2]), mult=0.3)
    kit.lathe("housings", "flange", [(0.0, 0.0), (0.1, 0.0), (0.1, 0.022), (0.06, 0.026), (0.06, 0.06), (0.0, 0.06)], 20, "galv",
              xf=T(0.20, -0.03, z[2]), mult=0.6, rust=0.5, crease=40)
    ph = arc_path((0, 0, 0), 0.075, 0, 360, 16, plane="xy")[:-1]
    kit.sweep("coil", "hose", ph, 0.014, 6, "cable_black", xf=T(0.36, 0.02, z[2] + 0.014), closed=True, mult=0.5)
    kit.sweep("coil", "hose2", ph, 0.014, 6, "cable_black", xf=T(0.355, 0.02, z[2] + 0.04), closed=True, mult=0.5)
    # level 4: paper stack and paint cans
    fbox(kit, "papers", (-0.38, -0.12, z[3]), (-0.08, 0.09, z[3] + 0.055), "paper", name="papers", wear=0.0, dust=1.0, base=0.8,
         paint={"top": [paper_art(9, 0.02, 3, "ACCEPTANCE LOG G3")],
                "front": [lambda P: [P.line([(0.0, 0.002 + 0.0035 * k), (P.w, 0.002 + 0.0035 * k)], 0.0006, Ink((150, 144, 120), 0.9, 0, 0.45))
                                     for k in range(int(P.h / 0.0035))]]})
    for i, (x0, y0) in enumerate(((0.10, -0.05), (0.26, 0.0))):
        kit.lathe("cans", f"paint{i}", [(0.0, 0.0), (0.075, 0.0), (0.077, 0.004), (0.077, 0.17), (0.08, 0.172), (0.08, 0.178), (0.07, 0.18), (0.0, 0.18)], 16,
                  "steel_olive" if i == 0 else "primer_red", xf=T(x0, y0, z[3]), mult=0.6, wear=0.6, rust=0.5)
    # level 5: lying drawing tube and two flat binders
    tube(kit, "tube", "drawtube", (-0.40, -0.06, z[4] + 0.045), (0.12, -0.06, z[4] + 0.045), 0.045, "card", segs=14, mult=0.5, dust=0.9)
    fbox(kit, "binders", (0.18, -0.15, z[4]), (0.45, 0.12, z[4] + 0.05), "binder_red", name="flat1", wear=0.5, dust=1.0, base=0.8,
         xf=about(Rz(7), (0.3, 0, z[4])))
    fbox(kit, "binders", (0.2, -0.13, z[4] + 0.05), (0.43, 0.10, z[4] + 0.095), "binder_grey", name="flat2", wear=0.5, dust=1.0, base=0.8,
         xf=about(Rz(-4), (0.3, 0, z[4])))
    # fallen carton at the foot, spilled washers
    carton(kit, -0.30, -0.36, 0.0, 0.34, 0.26, 0.20, 25, "BEARING", "6310 2RS", 6)
    fm_ = mul(T(-0.30, -0.36, 0.0), Rz(25), T(0, 0.13, 0.20), Rx(48))
    fbox(kit, "cartons", (-0.17, 0.0, 0.0), (0.17, 0.12, 0.003), "card", name="flap", xf=fm_, base=0.8, wear=0.6)
    for i in range(7):
        a = i * 2.4
        kit.cyl("washers", f"wash{i}", 0.022, 0.0, 0.004, 12, "zinc", xf=mul(T(-0.12 + 0.05 * math.cos(a) * (1 + i * 0.1), -0.37 + 0.04 * math.sin(a * 1.7), 0.0),
                                                                          Rz(i * 31)), mult=0.2, rust=0.6)
