"""
FINAL APPROACH - 5-cylinder cutaway radial engine on runway base  (product code FA-RAD)

Working master-rod / link-rod radial: turn the rear crank and the 5 pistons
stroke in their cut-away walnut cylinders while the 2-blade prop turns 1:1.

    python3 radial.py            # everything (STEP, STL, DXF, SVG)
    python3 radial.py --quick    # skip STEP
    python3 radial.py --phi=35   # crank angle used for the posed assembly

Axes: X right, Y back (-Y = nameplate / front), Z up. mm.
Engine frame (E): origin on the crank axis in the cylinder plane, at world
(0, EN_Y, HUB_Z). Crank axis = Y, prop toward -Y.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "common", "cad"))
from common import *  # noqa
from common import svg_doc, svg_poly, svg_text, svg_scale_bar, HANDLE_PROFILE, HANDLE_L, HANDLE_D

ROOT = os.path.abspath(os.path.join(HERE, ".."))
QUICK = "--quick" in sys.argv
PHI = 35.0
for a in sys.argv:
    if a.startswith("--phi="):
        PHI = float(a.split("=")[1])

# ======================================================================= params
DESIGNATOR = "09R"
TOP = BASE.H
EN_Y = 60.0
HUB_Z = 190.0

# kinematics
THROW = 9.0                 # crank radius -> 18 mm stroke
L_MASTER = 58.0             # crankpin -> wrist pin 1
A_LINK = 20.0               # link-pin circle on the master rod
L_LINK = 38.2               # link rod centres (equalises strokes)
THETA = [90.0 + 72.0 * k for k in range(5)]   # cyl 1 straight up

# pistons / cylinders
PISTON_D, BORE_D = 28.0, 28.6
PIN_TO_CROWN, PIN_TO_SKIRT = 10.0, 14.0
SLOT_Y0, SLOT_Y1 = -4.5, 6.0           # rod slot inside piston (Y)
CB = 44.0                              # pad face / cylinder base radius
R_IN = 36.0                            # crankcase inner radius
STUD_R = 23.0                          # M3 studs on 45 deg diagonals
WIN_W = 18.0                           # cut-away window width
FIN_OD, SPACER_OD, HEAD_FIN_OD = 56.0, 40.0, 60.0
N_BARREL, N_HEAD = 16, 9
LAYER = WALNUT_SHEET                   # 3.175
FLANGE_OD, BAND_OD = 56.0, 58.0

# planes along Y (E frame)
T_MR = BRASS_250
Y_MR0 = -0.775                         # master rod plate rear->front: [Y_MR0, Y_MR0+T_MR]
Y_LR1 = Y_MR0 - 0.05                   # link rods [Y_LR1 - 3.175, Y_LR1]
Y_LR0 = Y_LR1 - BRASS_125
Y_WEB_F = (-12.75, -6.4)
Y_WEB_R = (6.6, 12.95)
Y_CASE0, Y_CASE1 = -20.0, 24.0         # crankcase prism
Y_REAR_SEAT1 = (14.0, 21.0)            # bearing, inserted from the cavity
ACC_R, ACC_Y1 = 26.0, 54.0             # accessory case
Y_REAR_SEAT2 = (47.0, 54.0)
Y_SPIDER = (Y_CASE0 - BRASS_125, Y_CASE0)
Y_NOSE0 = -34.0                        # nose case front face
Y_FRONT_SEAT = (-34.0, -27.0)

# prop stack (-Y)
Y_COLLAR = (-43.0, -35.0)
Y_HUBR = Y_COLLAR[0]
PROP_T = 0.5 * IN
Y_PROP_R = Y_HUBR - BRASS_125
Y_PROP_F = Y_PROP_R - PROP_T
Y_HUBF = Y_PROP_F - BRASS_125
Y_PROP = (Y_PROP_R + Y_PROP_F) / 2
PROP_R = 125.0
PROP_ANGLE = 58.0                      # render pose

# rear crank (+Y)
Y_ARM0 = ACC_Y1 + 2.5
Y_ARM1 = Y_ARM0 + BRASS_250
CRANK_R = 40.0

# posts
POST_X, POST_YL = 22.0, 40.0           # E frame
POST_OD = 0.5 * IN
Z_MOUNT = -36.0                        # block underside (E frame)

AC_POS = (-24.0, -40.0, 120.0)
ROD_BASE = (6.0, -76.0, TOP)
RUNWAY_END = 80.0

OUT = {k: os.path.join(ROOT, k) for k in ("step", "stl", "dxf", "svg")}
ensure(*OUT.values(), os.path.join(ROOT, "_render"))


def E(wp):
    return wp.translate((0, EN_Y, HUB_Z))


def u(th):
    t = math.radians(th)
    return np.array([math.cos(t), math.sin(t)])


# ======================================================================= kinematics
def kin(phi_deg):
    """Return crankpin C, master angle beta, link pins Lk, wrist pins Pk, strokes sk (XZ plane)."""
    phi = math.radians(phi_deg)
    C = np.array([THROW * math.cos(phi), THROW * math.sin(phi)])
    u1 = u(THETA[0]); n1 = np.array([-u1[1], u1[0]])
    s1 = C @ u1 + math.sqrt(L_MASTER ** 2 - (C @ n1) ** 2)
    P = [s1 * u1]
    S = [s1]
    beta = math.degrees(math.atan2(*(P[0] - C)[::-1]))
    Lp = [None]
    for k in range(1, 5):
        d = math.radians(beta + THETA[k] - THETA[0])
        Lk = C + A_LINK * np.array([math.cos(d), math.sin(d)])
        uk = u(THETA[k]); nk = np.array([-uk[1], uk[0]])
        sk = Lk @ uk + math.sqrt(L_LINK ** 2 - (Lk @ nk) ** 2)
        P.append(sk * uk); S.append(sk); Lp.append(Lk)
    return dict(C=C, beta=beta, L=Lp, P=P, s=S)


def place_plate(wp, ang_localY_deg, origin_xz, y_rear):
    """wp: flat part in XY, thickness 0..t along +Z. Local +Y is pointed at world
    angle ang (in XZ, from +X toward +Z); plate occupies world y in [y_rear - t, y_rear]."""
    w = wp.rotate((0, 0, 0), (1, 0, 0), 90)                 # XY -> XZ, thickness -> -Y
    w = w.rotate((0, 0, 0), (0, 1, 0), 90.0 - ang_localY_deg)
    return w.translate((origin_xz[0], y_rear, origin_xz[1]))


def place_radial(wp, th_deg):
    """part built along +Z (radial outward) -> cylinder direction th."""
    return wp.rotate((0, 0, 0), (0, 1, 0), 90.0 - th_deg)


# ======================================================================= brass flats
def master_rod():
    t = T_MR
    p = cq.Workplane("XY").circle(16.0).extrude(t)
    for k in range(1, 5):
        a = math.radians(90 + THETA[k] - THETA[0])
        cx, cy = A_LINK * math.cos(a), A_LINK * math.sin(a)
        arm = (cq.Workplane("XY").polyline([(-4.5, 0), (4.5, 0), (4.5, A_LINK), (-4.5, A_LINK)]).close().extrude(t)
               .rotate((0, 0, 0), (0, 0, 1), math.degrees(a) - 90))
        p = p.union(arm).union(cq.Workplane("XY").center(cx, cy).circle(4.6).extrude(t))
    shank = cq.Workplane("XY").polyline([(-5.5, 10), (5.5, 10), (3.8, L_MASTER), (-3.8, L_MASTER)]).close().extrude(t)
    p = p.union(shank).union(cq.Workplane("XY").center(0, L_MASTER).circle(5.5).extrude(t))
    p = p.cut(cq.Workplane("XY").circle(B608["od"] / 2).extrude(t))            # 608 (Loctite 641)
    p = p.cut(cq.Workplane("XY").center(0, L_MASTER).circle(1.55).extrude(t))  # 3 mm wrist pin
    for k in range(1, 5):
        a = math.radians(90 + THETA[k] - THETA[0])
        p = p.cut(cq.Workplane("XY").center(A_LINK * math.cos(a), A_LINK * math.sin(a)).circle(1.25).extrude(t))  # tap M3
    p = p.cut(cq.Workplane("XY").center(0, 32).slot2D(16, 3.5, 90).extrude(t))
    return p


def link_rod():
    t = BRASS_125
    p = (cq.Workplane("XY").circle(4.6).extrude(t)
         .union(cq.Workplane("XY").polyline([(-3.2, 0), (3.2, 0), (2.6, L_LINK), (-2.6, L_LINK)]).close().extrude(t))
         .union(cq.Workplane("XY").center(0, L_LINK).circle(4.0).extrude(t)))
    p = p.cut(cq.Workplane("XY").circle(2.05).extrude(t))                      # 4 mm brass sleeve
    p = p.cut(cq.Workplane("XY").center(0, L_LINK).circle(1.55).extrude(t))    # 3 mm wrist pin
    return p


def crank_web():
    """0.25 in brass web: main shaft (D) at origin, crankpin on +X."""
    t = BRASS_250
    p = (cq.Workplane("XY").circle(12.5).extrude(t)
         .union(cq.Workplane("XY").center(THROW, 0).circle(9.0).extrude(t))
         .union(cq.Workplane("XY").polyline([(0, -12.5), (THROW, -9), (THROW, 9), (0, 12.5)]).close().extrude(t)))
    cw = cq.Workplane("XY").circle(19.0).extrude(t).intersect(
        cq.Workplane("XY").center(-14, 0).rect(28, 40).extrude(t))
    p = p.union(cw)
    p = p.cut(d_profile(cq.Workplane("XY"), 8.1, 3.55).extrude(t))
    p = p.cut(cq.Workplane("XY").center(THROW, 0).circle(4.0).extrude(t))
    for yy in (-8, 8):
        p = p.cut(cq.Workplane("XY").center(-12, yy).circle(2.2).extrude(t))      # lightening / balance
    return p


def spider():
    """Front cover: 88 mm ring, 5 spokes on the corners, bearing-nose hub."""
    t = BRASS_125
    p = cq.Workplane("XY").circle(CB).circle(35.0).extrude(t)
    p = p.union(cq.Workplane("XY").circle(17.0).extrude(t))
    for k in range(5):
        a = THETA[k] + 36
        sp = cq.Workplane("XY").center(26, 0).rect(20, 6).extrude(t).rotate((0, 0, 0), (0, 0, 1), a)
        p = p.union(sp)
    p = p.cut(cq.Workplane("XY").circle(7.5).extrude(t))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        p = p.cut(cq.Workplane("XY").center(12.5 * math.cos(a), 12.5 * math.sin(a)).circle(1.7).extrude(t))
    for k in range(5):
        for off in (0, 36):
            a = math.radians(THETA[k] + off)
            p = p.cut(cq.Workplane("XY").center(40 * math.cos(a), 40 * math.sin(a)).circle(1.7).extrude(t))
    return p


def cyl_ring(od, t, bore=True, window=True, studs=True):
    p = cq.Workplane("XY").circle(od / 2).extrude(t)
    if bore:
        p = p.cut(cq.Workplane("XY").circle(BORE_D / 2).extrude(t))
    if window:
        p = p.cut(cq.Workplane("XY").center(0, -od / 4 - 1).rect(WIN_W, od / 2 + 2).extrude(t))
    if studs:
        for sx in (-1, 1):
            for sy in (-1, 1):
                p = p.cut(cq.Workplane("XY").center(sx * STUD_R * 0.7071, sy * STUD_R * 0.7071).circle(1.65).extrude(t))
    return p


def hub_plate(front):
    t = BRASS_125
    p = cq.Workplane("XY").circle(22.0).extrude(t)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p = p.cut(cq.Workplane("XY").center(14 * math.cos(a), 14 * math.sin(a)).circle(2.15).extrude(t))
    if front:
        p = p.cut(cq.Workplane("XY").circle(2.25).extrude(t))
    else:
        p = p.cut(d_profile(cq.Workplane("XY"), 8.1, 3.55).extrude(t))
    return p


def crank_arm():
    t = BRASS_250
    a = (cq.Workplane("XY").circle(11).extrude(t)
         .union(cq.Workplane("XY").center(0, CRANK_R).circle(8).extrude(t))
         .union(cq.Workplane("XY").polyline([(-11, 0), (11, 0), (8, CRANK_R), (-8, CRANK_R)]).close().extrude(t)))
    a = a.cut(d_profile(cq.Workplane("XY"), 8.1, 3.55).extrude(t))
    a = a.cut(cq.Workplane("XY").center(0, CRANK_R).circle(2.1).extrude(t))
    a = a.cut(cq.Workplane("XY").center(0, CRANK_R * 0.52).slot2D(13, 5, 90).extrude(t))
    return a


# ======================================================================= printed
def piston():
    """Axis +Z, wrist pin on the origin (along Y). Print crown-down."""
    R = PISTON_D / 2
    p = cq.Workplane("XY").circle(R).extrude(PIN_TO_CROWN + PIN_TO_SKIRT).translate((0, 0, -PIN_TO_SKIRT))
    p = p.edges(">Z").chamfer(0.8)
    for zz in (PIN_TO_CROWN - 2.2, PIN_TO_CROWN - 4.4, PIN_TO_CROWN - 6.6):
        p = p.cut(cq.Workplane("XY").circle(R + 1).circle(R - 0.6).extrude(0.8).translate((0, 0, zz)))
    slot = cq.Workplane("XY").box(PISTON_D + 2, SLOT_Y1 - SLOT_Y0, PIN_TO_SKIRT + 5, centered=(True, False, False))
    p = p.cut(slot.translate((0, SLOT_Y0, -PIN_TO_SKIRT - 0.5)))
    p = p.cut(cq.Workplane("XZ").circle(1.53).extrude(R + 1, both=True))
    return p


def crankcase():
    pent = [(CB / math.cos(math.radians(36)) * math.cos(math.radians(t + 36)),
             CB / math.cos(math.radians(36)) * math.sin(math.radians(t + 36))) for t in THETA]
    body = (cq.Workplane("XY").polyline(pent).close().extrude(Y_CASE1 - Y_CASE0)
            .edges("|Z").fillet(7.0)
            .rotate((0, 0, 0), (1, 0, 0), -90).translate((0, Y_CASE0, 0)))
    # rotate: XY sketch -> XZ? (x, y, z) -R_x(-90)-> (x, z, -y): sketch y -> world -z. fix by mirroring
    body = body.mirror("XY")
    acc = cylY(ACC_R, Y_CASE1 - 1, ACC_Y1)
    block = (cq.Workplane("XY").box(2 * (POST_X + 9), 22, (-14) - Z_MOUNT, centered=(True, False, False))
             .translate((0, POST_YL - 11, Z_MOUNT)).edges("|Y").fillet(4))
    h = body.union(acc).union(block)
    # cavity, bearing seats, shaft holes
    h = h.cut(cylY(R_IN, Y_CASE0 - 1, Y_REAR_SEAT1[0]))
    h = h.cut(cylY(B608["bore_print"] / 2, Y_REAR_SEAT1[0] - 0.1, Y_REAR_SEAT1[1]))
    h = h.cut(cylY(4.6, Y_REAR_SEAT1[1] - 0.1, Y_REAR_SEAT2[0] + 0.1))
    h = h.cut(cylY(7.5, Y_REAR_SEAT2[0] - 2, Y_REAR_SEAT2[0] + 0.1))
    h = h.cut(cylY(B608["bore_print"] / 2, Y_REAR_SEAT2[0], ACC_Y1 + 1))
    for k, th in enumerate(THETA):
        bore = place_radial(cq.Workplane("XY").circle(BORE_D / 2).extrude(CB - R_IN + 6).translate((0, 0, R_IN - 3)), th)
        h = h.cut(bore)
        for sx in (-1, 1):
            for sy in (-1, 1):
                ins = place_radial(cq.Workplane("XY").center(sx * STUD_R * 0.7071, sy * STUD_R * 0.7071)
                                   .circle(2.0).extrude(6.0).translate((0, 0, CB - 6.0)), th)
                h = h.cut(ins)
    # spider inserts on the front face
    for k in range(5):
        for off, dep in ((36, 6.0), (0, 4.5)):
            a = math.radians(THETA[k] + off)
            h = h.cut(cylY(2.0, Y_CASE0 - 0.1, Y_CASE0 + dep).translate((40 * math.cos(a), 0, 40 * math.sin(a))))
    # post sockets + M6 nut traps (slide nut in from the back)
    for sx in (-1, 1):
        x = sx * POST_X
        h = h.cut(cq.Workplane("XY").circle(POST_OD / 2 + 0.15).extrude(4.0).translate((x, POST_YL, Z_MOUNT - 0.01)))
        h = h.cut(cq.Workplane("XY").circle(3.3).extrude(14).translate((x, POST_YL, Z_MOUNT)))
        h = h.cut(cq.Workplane("XY").box(11.6, 20, 5.4, centered=(True, False, False)).translate((x, POST_YL - 5.8, Z_MOUNT + 8)))
    return h


def nose_case():
    n = cylY(17.0, Y_NOSE0, Y_SPIDER[0])
    n = n.cut(cylY(B608["bore_print"] / 2, Y_NOSE0 - 0.1, Y_FRONT_SEAT[1]))
    n = n.cut(cylY(7.5, Y_FRONT_SEAT[1] - 0.1, Y_SPIDER[0] + 0.1))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        n = n.cut(cylY(2.0, Y_SPIDER[0] - 5, Y_SPIDER[0] + 0.1).translate((12.5 * math.cos(a), 0, 12.5 * math.sin(a))))
    return n.edges("<Y").fillet(2.0)


# ======================================================================= walnut
def prop_half_width(r):
    tbl = [(0, 20.0), (20, 20.0), (32, 12.6), (60, 13.6), (95, 12.2), (113, 10.0)]
    for (r0, w0), (r1, w1) in zip(tbl, tbl[1:]):
        if r0 <= r <= r1:
            t = (r - r0) / (r1 - r0)
            t = 0.5 - 0.5 * math.cos(math.pi * t)
            return w0 + (w1 - w0) * t
    return tbl[-1][1]


TIP_FROM = 103.0


def prop_outline(r_from=None):
    """2-blade outline, blades along +-Y (sketch), hub circle R20."""
    def half(sign, r0):
        rs = [r0 + (113 - r0) * i / 40 for i in range(41)]
        right = [(prop_half_width(r), r) for r in rs]
        we = prop_half_width(113)
        tip = [(we * math.cos(math.pi / 2 * i / 14), 113 + (PROP_R - 113) * math.sin(math.pi / 2 * i / 14)) for i in range(1, 14)]
        side = right + tip + [(0.0, PROP_R)] + [(-x, y) for x, y in reversed(tip)] + [(-x, y) for x, y in reversed(right)]
        return [(x * sign, y * sign) for x, y in side]
    if r_from:
        return half(1, r_from)
    a = half(1, 20.0)
    b = half(-1, 20.0)
    return a + b


def propeller():
    """Walnut 2-blade prop, sketch XY (blades along Y), thickness Z centred."""
    pts = prop_outline()
    p = cq.Workplane("XY").polyline(pts).close().extrude(PROP_T / 2, both=True)
    p = p.union(cq.Workplane("XY").circle(20.0).extrude(PROP_T / 2, both=True))
    for sgn in (1, -1):
        for side in (1, -1):
            prof = [(28, side * PROP_T / 2), (100, side * 3.0), (PROP_R + 5, side * 3.0), (PROP_R + 5, side * 20), (28, side * 20)]
            cutter = cq.Workplane("YZ").polyline([(sgn * r, z) for r, z in prof]).close().extrude(40, both=True)
            p = p.cut(cutter)
    try:
        p = p.faces(">Z or <Z").edges().fillet(1.5)
    except Exception:
        pass
    p = p.cut(cq.Workplane("XY").circle(4.1).extrude(PROP_T, both=True))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p = p.cut(cq.Workplane("XY").center(14 * math.cos(a), 14 * math.sin(a)).circle(2.15).extrude(PROP_T, both=True))
    return p


def prop_le_inlay(p, width=1.5, depth=0.8):
    out = None
    for sgn in (1, -1):
        rs = [34 + (TIP_FROM - 2 - 34) * i / 30 for i in range(31)]
        o = [(sgn * (prop_half_width(r) - 1.2), sgn * r) for r in rs]
        i = [(sgn * (prop_half_width(r) - 1.2 - width), sgn * r) for r in reversed(rs)]
        prism = cq.Workplane("XY").polyline(o + i).close().extrude(20, both=True)
        out = prism if out is None else out.union(prism)
    skin = p.cut(p.translate((0, 0, -depth)))       # top (+Z) skin = front face after placing
    return out.intersect(skin)


def tip_cap():
    return cq.Workplane("XY").polyline(prop_outline(r_from=TIP_FROM)).close().extrude(BRASS_040)


# ======================================================================= base
def base_part():
    rw = Runway(DESIGNATOR, y1=RUNWAY_END, hw1=33.0)
    b = engrave(base_block(), runway_inlay(rw))
    for sx in (-1, 1):
        x, y = sx * POST_X, EN_Y + POST_YL
        b = b.cut(cq.Workplane("XY").circle(POST_OD / 2 + 0.15).extrude(-6).translate((x, y, TOP)))
        b = b.cut(cq.Workplane("XY").circle(3.3).extrude(TOP + 1).translate((x, y, -0.5)))
        b = b.cut(cq.Workplane("XY").circle(9.5).extrude(9).translate((x, y, -0.01)))     # washer + nut recess
    b = b.cut(cq.Workplane("XY").circle(1.25).extrude(-14).translate(ROD_BASE))
    for x, y in rw.light_positions():
        b = b.cut(cq.Workplane("XY").circle(0.75).extrude(-11).translate((x, y, TOP)))
    return b, runway_inlay(rw), rw


# ======================================================================= build
def build(phi=PHI):
    P = {}

    def add(name, wp, color, sa):
        P[name] = dict(wp=wp, color=color, sa=sa)

    K = kin(phi)
    print("base ...", flush=True)
    base, inl, rw = base_part()
    add("FA-R-W01_walnut_base", base, "walnut", "SA1_base")
    add("FA-R-X01_runway_gold_fill", inl, "gold", "SA1_base")
    add("FA-R-H01_edge_light_pins", edge_pins(rw), "brass", "SA1_base")
    add("FA-R-H02_nameplate_2x4", plaque_solid(), "gold", "SA1_base")
    add("FA-R-H03_bun_feet", bun_feet(), "brass", "SA1_base")

    print("posts ...", flush=True)
    posts = []
    for sx in (-1, 1):
        x, y = sx * POST_X, EN_Y + POST_YL
        z0, z1 = TOP - 6, HUB_Z + Z_MOUNT + 4
        posts.append(cq.Workplane("XY").circle(POST_OD / 2).circle(POST_OD / 2 - 0.9).extrude(z1 - z0).translate((x, y, z0)).val())
    add("FA-R-H04_posts_half-inch_brass_tube", cq.Workplane().add(cq.Compound.makeCompound(posts)), "brass", "SA2_mount")
    rods = []
    for sx in (-1, 1):
        x, y = sx * POST_X, EN_Y + POST_YL
        rods.append(cq.Workplane("XY").circle(3.0).extrude(HUB_Z + Z_MOUNT + 13.5 - 2).translate((x, y, 2)).val())
    add("FA-R-H05_M6_tie_rods", cq.Workplane().add(cq.Compound.makeCompound(rods)), "steel", "SA2_mount")

    print("crankcase ...", flush=True)
    cc = crankcase()
    add("FA-R-P01_crankcase", E(cc), "walnut_lt", "SA3_powersection")
    nc = nose_case()
    add("FA-R-P02_nose_case", E(nc), "walnut_lt", "SA3_powersection")
    sp = spider()
    add("FA-R-B04_front_spider", E(place_plate(sp, 90, (0, 0), Y_SPIDER[1])), "brass", "SA3_powersection")
    bolts = []
    for k in range(5):
        for off in (0, 36):
            a = math.radians(THETA[k] + off)
            bolts.append(E(to_axis(button_bolt(8, d=3.0, head_d=5.6, head_h=1.7), "-Y")
                           .translate((40 * math.cos(a), Y_SPIDER[0], 40 * math.sin(a)))).val())
    add("FA-R-H06_spider_bolts_M3", cq.Workplane().add(cq.Compound.makeCompound(bolts)), "brass", "SA3_powersection")
    brg = [to_axis(bearing_608(), "+Y").translate((0, Y_REAR_SEAT1[0], 0)),
           to_axis(bearing_608(), "+Y").translate((0, Y_REAR_SEAT2[0], 0)),
           to_axis(bearing_608(), "+Y").translate((0, Y_FRONT_SEAT[0], 0))]
    add("FA-R-H07_608ZZ_main_bearings", E(cq.Workplane().add(cq.Compound.makeCompound([b.val() for b in brg]))), "steel", "SA3_powersection")

    print("cylinders ...", flush=True)
    fins, spacers, hfins, flanges, bands, studs, nuts = [], [], [], [], [], [], []
    fin = cyl_ring(FIN_OD, LAYER)
    spc = cyl_ring(SPACER_OD, LAYER, studs=False)
    hfin = cyl_ring(HEAD_FIN_OD, LAYER, bore=False, window=False)
    hspc = cyl_ring(SPACER_OD, LAYER, bore=False, window=False, studs=False)
    fl = cyl_ring(FLANGE_OD, BRASS_063, window=False)
    bd = cyl_ring(BAND_OD, BRASS_063, window=False)
    z_head_top = None
    for k, th in enumerate(THETA):
        z = CB
        flanges.append(E(place_radial(fl.translate((0, 0, z)), th)).val()); z += BRASS_063
        for i in range(N_BARREL):
            part = fin if i % 2 == 0 else spc
            (fins if i % 2 == 0 else spacers).append(E(place_radial(part.translate((0, 0, z)), th)).val())
            z += LAYER
        bands.append(E(place_radial(bd.translate((0, 0, z)), th)).val()); z += BRASS_063
        for i in range(N_HEAD):
            part = hfin if i % 2 == 0 else hspc
            (hfins if i % 2 == 0 else spacers).append(E(place_radial(part.translate((0, 0, z)), th)).val())
            z += LAYER
        z_head_top = z
        for sx in (-1, 1):
            for sy in (-1, 1):
                st = cq.Workplane("XY").center(sx * STUD_R * 0.7071, sy * STUD_R * 0.7071).circle(1.5).extrude(z + 3 - (CB - 6)).translate((0, 0, CB - 6))
                studs.append(E(place_radial(st, th)).val())
                nt = acorn_nut(d=3, s=5.5, h=5.0).translate((sx * STUD_R * 0.7071, sy * STUD_R * 0.7071, z))
                nuts.append(E(place_radial(nt, th)).val())
    add("FA-R-W04_cylinder_fins", cq.Workplane().add(cq.Compound.makeCompound(fins)), "walnut", "SA4_cylinders")
    add("FA-R-W05_cylinder_spacers", cq.Workplane().add(cq.Compound.makeCompound(spacers)), "walnut_lt", "SA4_cylinders")
    add("FA-R-W06_head_fins", cq.Workplane().add(cq.Compound.makeCompound(hfins)), "walnut", "SA4_cylinders")
    add("FA-R-B08_cylinder_base_flanges", cq.Workplane().add(cq.Compound.makeCompound(flanges)), "brass", "SA4_cylinders")
    add("FA-R-B09_cylinder_bands", cq.Workplane().add(cq.Compound.makeCompound(bands)), "brass", "SA4_cylinders")
    add("FA-R-H08_M3_brass_studs", cq.Workplane().add(cq.Compound.makeCompound(studs)), "brass", "SA4_cylinders")
    add("FA-R-H09_M3_acorn_nuts", cq.Workplane().add(cq.Compound.makeCompound(nuts)), "brass", "SA4_cylinders")

    print("crank train ...", flush=True)
    C = K["C"]
    web = crank_web()
    add("FA-R-B03_crank_web_front", E(place_plate(web, PHI_TO_LOCALY(phi), (0, 0), Y_WEB_F[1])), "brass", "SA5_crank_train")
    add("FA-R-B03_crank_web_rear", E(place_plate(web, PHI_TO_LOCALY(phi), (0, 0), Y_WEB_R[1])), "brass", "SA5_crank_train")
    cp = to_axis(shaft(Y_WEB_R[1] - Y_WEB_F[0]), "+Y").translate((C[0], Y_WEB_F[0], C[1]))
    add("FA-R-H10_crankpin_8mm", E(cp), "steel", "SA5_crank_train")
    mr = master_rod()
    add("FA-R-B01_master_rod", E(place_plate(mr, K["beta"], C, Y_MR0 + T_MR)), "brass", "SA5_crank_train")
    add("FA-R-H11_608ZZ_master_bearing", E(to_axis(bearing_608(), "+Y").translate((C[0], Y_MR0 + T_MR / 2 - 3.5, C[1]))), "steel", "SA5_crank_train")
    lr = link_rod()
    lrs, pins, sleeves = [], [], []
    for k in range(1, 5):
        Lk, Pk = K["L"][k], K["P"][k]
        ang = math.degrees(math.atan2(Pk[1] - Lk[1], Pk[0] - Lk[0]))
        lrs.append(E(place_plate(lr, ang, Lk, Y_LR1)).val())
        pins.append(E(to_axis(button_bolt(10, d=3.0, head_d=5.6, head_h=1.65), "-Y").translate((Lk[0], Y_LR0, Lk[1]))).val())
    add("FA-R-B02_link_rods", cq.Workplane().add(cq.Compound.makeCompound(lrs)), "brass", "SA5_crank_train")
    add("FA-R-H12_link_pins_M3", cq.Workplane().add(cq.Compound.makeCompound(pins)), "brass", "SA5_crank_train")
    pst, wps = [], []
    pis = piston()
    for k, th in enumerate(THETA):
        Pk = K["P"][k]
        pst.append(E(place_radial(pis, th).translate((Pk[0], 0, Pk[1]))).val())
        wps.append(E(to_axis(shaft(26, d=3.0), "+Y").translate((Pk[0], -13, Pk[1]))).val())
    add("FA-R-P03_pistons", cq.Workplane().add(cq.Compound.makeCompound(pst)), "gold", "SA5_crank_train")
    add("FA-R-H13_wrist_pins_3mm", cq.Workplane().add(cq.Compound.makeCompound(wps)), "brass", "SA5_crank_train")
    fs = to_axis(shaft(Y_WEB_F[1] - (Y_PROP_F + 1.5)), "-Y").translate((0, Y_WEB_F[1], 0))
    rs = to_axis(shaft(Y_ARM1 + 8 - 0.5 - Y_WEB_R[0]), "+Y").translate((0, Y_WEB_R[0], 0))
    add("FA-R-H14_main_shafts_8mm", E(cq.Workplane().add(cq.Compound.makeCompound([fs.val(), rs.val()]))), "steel", "SA5_crank_train")
    spF = to_axis(cq.Workplane("XY").circle(5.8).circle(4.15).extrude(Y_WEB_F[0] - Y_FRONT_SEAT[1]), "-Y").translate((0, Y_WEB_F[0], 0))
    spM = to_axis(cq.Workplane("XY").circle(5.8).circle(4.15).extrude((Y_MR0 + T_MR / 2 - 3.5) - Y_WEB_F[1]), "+Y").translate((C[0], Y_WEB_F[1], C[1]))
    add("FA-R-P04_crank_spacers", E(cq.Workplane().add(cq.Compound.makeCompound([spF.val(), spM.val()]))), "black", "SA5_crank_train")

    print("prop ...", flush=True)
    pr = propeller()
    le = prop_le_inlay(pr)
    pr_cut = pr.cut(le)

    def place_prop(wp):
        w = wp.rotate((0, 0, 0), (0, 0, 1), PROP_ANGLE)     # blades along Y-sketch -> angle
        w = w.rotate((0, 0, 0), (1, 0, 0), 90)               # sketch XY -> world XZ, +Z (front skin) -> -Y
        return E(w.translate((0, Y_PROP, 0)))
    add("FA-R-W02_propeller", place_prop(pr_cut), "walnut_lt", "SA6_propeller")
    add("FA-R-X02_prop_edge_lines", place_prop(le), "gold", "SA6_propeller")
    tc = tip_cap()
    caps = []
    for sgn in (1, -1):
        c = tc.rotate((0, 0, 0), (0, 0, 1), 0 if sgn > 0 else 180)
        caps.append(place_prop(c.translate((0, 0, 3.0))).val())
        caps.append(place_prop(c.translate((0, 0, -3.0 - BRASS_040))).val())
    add("FA-R-B10_prop_tip_caps", cq.Workplane().add(cq.Compound.makeCompound(caps)), "brass", "SA6_propeller")
    hr, hf = hub_plate(False), hub_plate(True)
    add("FA-R-B05_hub_plate_rear", E(place_plate(hr, 90 + PROP_ANGLE, (0, 0), Y_HUBR)), "brass", "SA6_propeller")
    add("FA-R-B06_hub_plate_front", E(place_plate(hf, 90 + PROP_ANGLE, (0, 0), Y_PROP_F)), "brass", "SA6_propeller")
    hb = []
    for k in range(4):
        a = math.radians(45 + 90 * k + PROP_ANGLE)
        x, z = 14 * math.cos(a), 14 * math.sin(a)
        hb.append(E(to_axis(button_bolt(24), "-Y").translate((x, Y_HUBF, z))).val())
        hb.append(E(to_axis(acorn_nut(), "+Y").translate((x, Y_HUBR, z))).val())
    add("FA-R-H15_hub_bolts_M4", cq.Workplane().add(cq.Compound.makeCompound(hb)), "brass", "SA6_propeller")
    add("FA-R-H16_shaft_collar_front", E(to_axis(collar(), "-Y").translate((0, Y_COLLAR[1], 0))), "black", "SA6_propeller")
    add("FA-R-H17_spinner_knob", E(to_axis(spinner(31.75, 25.0), "-Y").translate((0, Y_HUBF - 2.5, 0))), "brass", "SA6_propeller")
    add("FA-R-H18_stud_nut", E(to_axis(cq.Workplane("XY").polygon(6, 9.2).extrude(2.5), "-Y").translate((0, Y_HUBF, 0))), "brass", "SA6_propeller")

    print("crank ...", flush=True)
    ca = crank_arm()
    arm_ang = 90 + phi + 180                                    # handle opposite the crankpin, any pose works
    add("FA-R-B07_crank_arm", E(place_plate(ca, arm_ang, (0, 0), Y_ARM1)), "brass", "SA7_hand_crank")
    hx, hz = CRANK_R * math.cos(math.radians(arm_ang)), CRANK_R * math.sin(math.radians(arm_ang))
    add("FA-R-W03_crank_handle", E(to_axis(handle(), "+Y").translate((hx, Y_ARM1 + 0.6, hz))), "walnut", "SA7_hand_crank")
    add("FA-R-H19_handle_bolt_M5", E(to_axis(button_bolt(50, d=5, head_d=9.5, head_h=2.8), "+Y")
                                     .translate((hx, Y_ARM1 + 0.6 + HANDLE_L + 0.6, hz))), "brass", "SA7_hand_crank")
    add("FA-R-H20_crank_collar", E(to_axis(collar(), "+Y").translate((0, Y_ARM1, 0))), "black", "SA7_hand_crank")
    add("FA-R-P06_crank_spacer", E(to_axis(cq.Workplane("XY").circle(6.0).circle(4.15).extrude(Y_ARM0 - ACC_Y1), "+Y")
                                   .translate((0, ACC_Y1, 0))), "black", "SA7_hand_crank")

    print("aircraft ...", flush=True)
    ac = ga_single()
    add("FA-R-P05_ga_single", pose_aircraft(ac, AC_POS, pitch=4, roll=-10, yaw=14), "gold", "SA8_on_final")
    rod, rod_len = display_rod(ROD_BASE[:2] + (TOP - 12,), (AC_POS[0], AC_POS[1] - 1.5, AC_POS[2] - 6.0), bulge=(-6, -18, -10))
    add("FA-R-H21_display_rod_3-32", rod, "brass", "SA8_on_final")

    raw = dict(base=base, rw=rw, crankcase=cc, nose=nc, spider=sp, fin=fin, spacer=spc, head_fin=hfin,
               head_spacer=hspc, flange=fl, band=bd, web=web, master=mr, link=lr, piston=pis, prop=pr_cut,
               tip=tc, hub_r=hr, hub_f=hf, crank=ca, handle=handle(), aircraft=ac, rod_len=rod_len,
               z_head_top=z_head_top)
    return P, raw


def PHI_TO_LOCALY(phi):
    """web local +X points at the crankpin; local +Y is 90 deg further."""
    return phi + 90.0


# ======================================================================= checks
def checks(P, raw):
    rep = []
    smin, smax = [1e9] * 5, [-1e9] * 5
    worst_bore = 0.0
    worst_case = 1e9
    for f in range(0, 360, 2):
        K = kin(f)
        for k in range(5):
            smin[k] = min(smin[k], K["s"][k]); smax[k] = max(smax[k], K["s"][k])
            a = (K["C"] if k == 0 else K["L"][k]); b = K["P"][k]
            uk = u(THETA[k]); nk = np.array([-uk[1], uk[0]])
            half = 5.5 if k == 0 else 3.2
            for t in np.linspace(0, 1, 60):
                p = a + (b - a) * t
                rr = p @ uk
                if R_IN - 1 <= rr <= CB + 2:
                    worst_bore = max(worst_bore, abs(p @ nk) + half)
        # master-rod flange reach (lugs) vs crankcase bore
        for k in range(1, 5):
            worst_case = min(worst_case, R_IN - (np.linalg.norm(K["L"][k]) + 4.6))
        worst_case = min(worst_case, R_IN - (np.linalg.norm(K["C"]) + 16.0))
    rep.append("piston strokes (wrist-pin radius) min/max: " +
               ", ".join(f"#{k+1} {smin[k]:.1f}/{smax[k]:.1f}" for k in range(5)))
    rep.append(f"crown max radius {max(smax) + PIN_TO_CROWN:.1f}; skirt min radius {min(smin) - PIN_TO_SKIRT:.1f}; "
               f"barrel bore spans {CB:.0f}..{CB + BRASS_063 + N_BARREL * LAYER:.1f}")
    rep.append(f"rod swing in pad bore: worst edge {worst_bore:.1f} mm vs bore radius {BORE_D/2:.1f}  "
               f"(clearance {BORE_D/2 - worst_bore:+.1f})")
    rep.append(f"master-rod flange vs crankcase wall: min clearance {worst_case:+.1f} mm")
    rep.append(f"link-pin heads y {Y_LR0 - 1.65:.2f} vs front web {Y_WEB_F[1]:.2f}: {Y_LR0 - 1.65 - Y_WEB_F[1]:+.2f} mm")
    rep.append(f"piston slot y [{SLOT_Y0},{SLOT_Y1}] vs master [{Y_MR0:.2f},{Y_MR0 + T_MR:.2f}] / links [{Y_LR0:.2f},{Y_LR1:.2f}]")
    low_cyl = raw["z_head_top"] * math.sin(math.radians(54)) + HEAD_FIN_OD / 2 * math.cos(math.radians(54))
    rep.append(f"lowest cylinder point {HUB_Z - low_cyl - TOP:.1f} mm above base top; prop tip {HUB_Z - PROP_R - TOP:.1f} mm")
    rep.append(f"crank handle vs posts: handle min |x| at bottom = 0, post inner edge x = {POST_X - POST_OD/2:.1f}, "
               f"handle y {Y_ARM1:.0f}..{Y_ARM1 + HANDLE_L:.0f} vs posts y {POST_YL - POST_OD/2:.0f}..{POST_YL + POST_OD/2:.0f} (E frame)")
    rep.append(f"head radius {raw['z_head_top']:.1f} -> engine across heads ~{2 * raw['z_head_top'] + 10:.0f} mm")
    bb = cq.Compound.makeCompound([d["wp"].val() if len(d["wp"].vals()) == 1 else cq.Compound.makeCompound(d["wp"].vals())
                                   for d in P.values()]).BoundingBox()
    rep.append(f"overall envelope X {bb.xlen:.0f}  Y {bb.ylen:.0f}  Z {bb.zlen:.0f} mm")
    rep.append(f"display rod: cut {raw['rod_len'] + 20:.0f} mm of 3/32 in brass rod")
    rep.append(f"posts: cut 2 x {HUB_Z + Z_MOUNT + 4 - (TOP - 6):.0f} mm of 1/2 in brass tube; "
               f"M6 rod 2 x {HUB_Z + Z_MOUNT + 13.5 - 2:.0f} mm")
    stud = raw["z_head_top"] + 3 - (CB - 6)
    rep.append(f"cylinder studs: 20 x {stud:.0f} mm of M3 brass threaded rod")
    return rep


# ======================================================================= export
FAB = {
    "FA-R-B01_master_rod": ("laser", "C260 brass 0.250 in", 1, "master"),
    "FA-R-B02_link_rod": ("laser", "C260 brass 0.125 in", 4, "link"),
    "FA-R-B03_crank_web": ("laser", "C260 brass 0.250 in", 2, "web"),
    "FA-R-B04_front_spider": ("laser", "C260 brass 0.125 in", 1, "spider"),
    "FA-R-B05_hub_plate_rear": ("laser", "C260 brass 0.125 in", 1, "hub_r"),
    "FA-R-B06_hub_plate_front": ("laser", "C260 brass 0.125 in", 1, "hub_f"),
    "FA-R-B07_crank_arm": ("laser", "C260 brass 0.250 in", 1, "crank"),
    "FA-R-B08_cylinder_base_flange": ("laser", "C260 brass 0.063 in", 5, "flange"),
    "FA-R-B09_cylinder_band": ("laser", "C260 brass 0.063 in", 5, "band"),
    "FA-R-B10_prop_tip_cap": ("laser", "C260 brass 0.040 in", 4, "tip"),
    "FA-R-P01_crankcase": ("print", "wood-fill PLA walnut (or PETG)", 1, "crankcase"),
    "FA-R-P02_nose_case": ("print", "wood-fill PLA walnut (or PETG)", 1, "nose"),
    "FA-R-P03_piston": ("print", "silk-brass PLA or PETG", 5, "piston"),
    "FA-R-P05_ga_single": ("print", "resin or PLA, gold finish", 1, "aircraft"),
    "FA-R-W01_walnut_base": ("wood", "8/4 black walnut", 1, "base"),
    "FA-R-W02_propeller": ("wood", "4/4 walnut planed to 1/2 in", 1, "prop"),
    "FA-R-W03_crank_handle": ("wood", "walnut turning square", 1, "handle"),
    "FA-R-W04_cyl_fin": ("woodlaser", "1/8 in walnut sheet", 40, "fin"),
    "FA-R-W05_cyl_spacer": ("woodlaser", "1/8 in walnut sheet", 40, "spacer"),
    "FA-R-W06_head_fin": ("woodlaser", "1/8 in walnut sheet", 25, "head_fin"),
    "FA-R-W07_head_spacer": ("woodlaser", "1/8 in walnut sheet", 20, "head_spacer"),
}


def export_all(P, raw):
    import json
    parts_dir = os.path.join(OUT["step"], "parts")
    ensure(parts_dir, os.path.join(OUT["stl"], "print"), os.path.join(OUT["stl"], "reference"))
    for name, (proc, stock, qty, key) in FAB.items():
        wp = raw[key]
        if not QUICK:
            export_part(wp, name, step_dir=parts_dir)
        if proc in ("laser", "woodlaser"):
            t = stock.split()[-2] if proc == "laser" else "0.125"
            mat = "brass" if proc == "laser" else "walnut"
            dxf_from_profile(wp, os.path.join(OUT["dxf"], f"{name}__{mat}_{t}in_qty{qty}.dxf"))
        if proc == "print":
            pw = wp
            if key == "piston":
                pw = wp.rotate((0, 0, 0), (1, 0, 0), 180)          # crown on the bed
            if key in ("crankcase", "nose"):
                pw = wp.rotate((0, 0, 0), (1, 0, 0), 90)           # front face (-Y) on the bed
            bb = pw.val().BoundingBox()
            pw = pw.translate((-bb.center.x, -bb.center.y, -bb.zmin))
            export_part(pw, name, stl_dir=os.path.join(OUT["stl"], "print"), tol=0.01, ang=0.1)
        if proc in ("wood", "woodlaser"):
            export_part(wp, name, stl_dir=os.path.join(OUT["stl"], "reference"), tol=0.05, ang=0.2)
    for name, d in P.items():
        export_part(d["wp"], name, stl_dir=os.path.join(ROOT, "_render"))
    json.dump({k: dict(color=v["color"], sa=v["sa"]) for k, v in P.items()},
              open(os.path.join(ROOT, "_render", "parts.json"), "w"), indent=1)
    if QUICK:
        return
    SA = {"SA1_base": "SA1_runway_base", "SA2_mount": "SA2_engine_mount_posts",
          "SA3_powersection": "SA3_crankcase_power_section", "SA4_cylinders": "SA4_cylinders_x5",
          "SA5_crank_train": "SA5_crank_master_link_pistons", "SA6_propeller": "SA6_propeller",
          "SA7_hand_crank": "SA7_hand_crank", "SA8_on_final": "SA8_aircraft_on_final"}
    full = cq.Assembly(name="FA-RAD_full_assembly")
    for sa, nm in SA.items():
        a = cq.Assembly(name=nm)
        for name, d in P.items():
            if d["sa"] != sa:
                continue
            shape = d["wp"].val() if len(d["wp"].vals()) == 1 else cq.Compound.makeCompound(d["wp"].vals())
            a.add(shape, name=name, color=cq.Color(*COL[d["color"]]))
        a.save(os.path.join(OUT["step"], f"FA-RAD_{nm}.step"))
        full.add(a, name=nm)
    full.save(os.path.join(OUT["step"], "FA-RAD_full_assembly.step"))


def svgs(raw):
    sv = OUT["svg"]
    runway_svg(raw["rw"], os.path.join(sv, f"FA-RAD_runway_{DESIGNATOR}_engrave_1to1.svg"),
               title=f"Final Approach runway {DESIGNATOR} - 0.8 mm engrave")
    plaque_svg(os.path.join(sv, "FA-RAD_nameplate_2x4_engrave.svg"),
               'CAPTAIN FIRST "CALLSIGN" LAST', "35 YEARS OF SERVICE \u2022 AIRLINE NAME",
               "1991 \u2013 2026 \u2022 22,000 FLIGHT HOURS", "\u201cFinal Approach \u2022 Blue Skies and Tailwinds\u201d")
    # prop template
    pts = prop_outline()
    W, H = 2 * PROP_R + 30, 90
    tx = lambda y: W / 2 + y          # blade length horizontal on the sheet
    ty = lambda x: 35 - x
    b = [svg_poly([(y, x) for x, y in pts], tx, ty, sw=0.35)]
    b.append(f'<circle cx="{tx(0):.2f}" cy="{ty(0):.2f}" r="4.1" fill="none" stroke="black" stroke-width="0.3"/>')
    for k in range(4):
        a = math.radians(45 + 90 * k)
        b.append(f'<circle cx="{tx(14*math.sin(a)):.2f}" cy="{ty(14*math.cos(a)):.2f}" r="2.15" fill="none" stroke="black" stroke-width="0.3"/>')
    for sgn in (1, -1):
        b.append(svg_poly([(sgn * TIP_FROM, -16), (sgn * TIP_FROM, 16)], tx, ty, stroke="red", sw=0.25, close=False,
                          extra='stroke-dasharray="2,1"'))
        rs = [34 + (TIP_FROM - 2 - 34) * i / 30 for i in range(31)]
        le = [(sgn * r, sgn * (prop_half_width(r) - 1.2)) for r in rs] + [(sgn * r, sgn * (prop_half_width(r) - 2.7)) for r in reversed(rs)]
        b.append(svg_poly(le, tx, ty, stroke="none", fill="#c8a24f", sw=0))
    side = [(-PROP_R, -3.0), (-100, -3.0), (-28, -PROP_T / 2), (28, -PROP_T / 2), (100, -3.0), (PROP_R, -3.0),
            (PROP_R, 3.0), (100, 3.0), (28, PROP_T / 2), (-28, PROP_T / 2), (-100, 3.0), (-PROP_R, 3.0)]
    b.append(svg_poly(side, tx, lambda z: 72 - z, sw=0.3))
    b.append(svg_text(tx(0), 84, "EDGE VIEW: 12.7 mm hub, tapers from R28 to 6 mm at R100 (both faces)", 3, anchor="middle"))
    b.append(svg_text(6, 6, "2-BLADE PROP - 1/2 in walnut, grain along the blades. Red = brass tip-cap line. Gold = engraved edge line.", 3))
    b.append(svg_scale_bar(6, H - 3))
    open(os.path.join(sv, "FA-RAD_propeller_template_1to1.svg"), "w").write(svg_doc(W, H, "\n".join(b), "print 1:1"))
    # walnut laser nest for one engine (5 cylinders)
    rings = [("FIN", FIN_OD, True, True, True, 40), ("SPACER", SPACER_OD, True, True, False, 40),
             ("HEAD FIN", HEAD_FIN_OD, False, False, True, 25), ("HEAD SPACER", SPACER_OD, False, False, False, 20)]
    sheet_w, sheet_h = 6 * IN - 2, 12 * IN - 2      # Ocooch 1/8 x 6 x 12 in sheets
    out, x, y, row_h, sheet_i = [], 4.0, 4.0, 0, 0
    sheets = [[]]
    for label, od, bore, win, studs, qty in rings:
        for i in range(qty):
            if x + od > sheet_w - 2:
                x = 4.0; y += row_h + 3; row_h = 0
            if y + od > sheet_h - 2:
                sheets.append([]); x, y, row_h = 4.0, 4.0, 0
            cx, cy = x + od / 2, y + od / 2
            g = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{od/2:.2f}" fill="none" stroke="red" stroke-width="0.1"/>']
            if bore and win:
                hw = WIN_W / 2
                a0 = math.degrees(math.asin(hw / (BORE_D / 2)))
                g = []
                ro, ri = od / 2, BORE_D / 2
                ao = math.degrees(math.asin(hw / ro))
                # C-shape outline (window toward +y of sheet)
                def P(r, a):
                    return cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))
                p1, p2 = P(ro, ao), P(ro, 360 - ao)
                p3, p4 = P(ri, 360 - a0), P(ri, a0)
                g.append(f'<path d="M {p1[0]:.3f},{p1[1]:.3f} A {ro} {ro} 0 1 1 {p2[0]:.3f},{p2[1]:.3f} '
                         f'L {p3[0]:.3f},{p3[1]:.3f} A {ri} {ri} 0 1 0 {p4[0]:.3f},{p4[1]:.3f} Z" fill="none" stroke="red" stroke-width="0.1"/>')
            elif bore:
                g.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{BORE_D/2:.2f}" fill="none" stroke="red" stroke-width="0.1"/>')
            if studs:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        g.append(f'<circle cx="{cx + sx*STUD_R*0.7071:.2f}" cy="{cy + sy*STUD_R*0.7071:.2f}" r="1.65" fill="none" stroke="red" stroke-width="0.1"/>')
            sheets[-1] += g
            x += od + 3
            row_h = max(row_h, od)
    for i, s in enumerate(sheets):
        body = "\n".join(s) + "\n" + svg_text(3, sheet_h - 1, f"sheet {i+1}/{len(sheets)} - 1/8 x 6 x 12 in walnut", 2.6)
        open(os.path.join(sv, f"FA-RAD_walnut_cylinder_rings_sheet{i+1:02d}_6x12in.svg"), "w").write(svg_doc(sheet_w, sheet_h, body, "diode laser cut file, red hairline = cut"))
    return len(sheets)


if __name__ == "__main__":
    P, raw = build()
    n = svgs(raw)
    print(f"walnut ring sheets: {n}")
    print("export ...", flush=True)
    export_all(P, raw)
    rep = checks(P, raw)
    open(os.path.join(ROOT, "_render", "checks.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    print("done", flush=True)
