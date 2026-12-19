"""
FINAL APPROACH - 3-blade kinetic propeller on runway base  (product code FA-PROP)

Builds every part, the sub-assemblies and the full assembly; writes
STEP / STL / DXF / SVG into ../step ../stl ../dxf ../svg.

    python3 propeller.py            # everything
    python3 propeller.py --quick    # skip STEP (fast STL check)

Axes: X right, Y back (-Y = nameplate / front), Z up. mm.
Gearbox frame (G): origin = bevel-gear cone apex, at world (0, GB_Y, HUB_Z).
    prop shaft = Y axis (prop toward -Y), crank shaft = +X axis.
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

# ======================================================================= params
DESIGNATOR = "24R"
B = BASE
TOP = B.H                    # 44 base top
GB_Y = 88.0                  # gearbox centre along base
HUB_Z = 200.0                # prop axis height
PROP_R = 130.0               # tip radius (260 mm prop)

# bevel gears: crank gear 30T drives prop pinion 15T -> prop turns 2x crank
M_GEAR, Z_CRANK, Z_PROP, FACE_W = 1.5, 30, 15, 8.0
D_FLAT = 3.5                 # shaft flat: 0.5 mm deep on 8 mm rod

# housing (gearbox frame)
DRUM_R, DRUM_X0, DRUM_X1 = 34.0, -22.0, 30.0
CAV_R, CAV_X1 = 27.0, 21.0
LIP_T, SEAT_W = 2.0, 7.0
REAR_LIP0 = 31.9             # y where rear lip starts (cavity ends)
FRONT_LIP0 = -31.9
BOSS_R = 17.0
SADDLE = dict(x=12.0, y=20.0, z0=-46.0, z1=-28.0)
SLOT_W, SLOT_Y = 6.6, 16.3
INSERT_R = 31.0              # M3 heat-set inserts for the brass side wheels

# prop stack along -Y (G frame)
Y_SEAT_F1 = FRONT_LIP0 - LIP_T          # -33.9  bearing inner face
Y_BOSS_F = Y_SEAT_F1 - SEAT_W           # -40.9  bearing outer face / boss face
Y_COLLAR1 = Y_BOSS_F - 1.0              # shim 1 mm
Y_COLLAR0 = Y_COLLAR1 - 8.0             # 8 mm wide collar
Y_HUBR = Y_COLLAR0                      # rear hub plate rear face
Y_ROOT_R = Y_HUBR - BRASS_125
ROOT_T = 0.5 * IN                       # 12.7 walnut blade root
Y_ROOT_F = Y_ROOT_R - ROOT_T
Y_HUBF = Y_ROOT_F - BRASS_125           # front face of front hub plate
Y_PROP = (Y_ROOT_R + Y_ROOT_F) / 2      # prop disc mid-plane

# crank stack along +X (G frame)
X_SEAT0 = CAV_X1 + LIP_T                # 23
X_WALL = X_SEAT0 + SEAT_W               # 30
X_WHEEL1 = X_WALL + BRASS_125
X_ARM0 = X_WHEEL1 + 2.3                 # printed spacer
X_ARM1 = X_ARM0 + BRASS_250
X_COLLAR1 = X_ARM1 + 8.0
CRANK_R = 36.0                          # arm centre distance

# pylon
FOOT_T = BRASS_125
Z_FOOT = TOP + FOOT_T
Z_SADDLE = HUB_Z + SADDLE["z0"]         # 168  fin shoulder
MORTISE_D = 8.0                         # tab depth into walnut

RUNWAY_END = GB_Y - 40.0                # runway stops short of the pylon foot
FIN_TABS = ((-20, -4), (10, 26))
FOOT_SCREWS = ((-30, -14), (-30, 14), (38, -14), (38, 14))

# aircraft on final
AC_POS = (-6.0, -38.0, 128.0)
ROD_BASE = (10.0, -74.0, TOP)

OUT = {k: os.path.join(ROOT, k) for k in ("step", "stl", "dxf", "svg")}
ensure(*OUT.values(), os.path.join(ROOT, "_render"))


def G(wp):
    """gearbox frame -> world"""
    return wp.translate((0, GB_Y, HUB_Z))


# ======================================================================= gears
def gears():
    pin, pi = bevel_gear(Z_PROP, Z_CRANK, M_GEAR, FACE_W, hub_d=16, hub_to=REAR_LIP0 - 0.3,
                         d_flat=D_FLAT, setscrew=True)
    gear, gi = bevel_gear(Z_CRANK, Z_PROP, M_GEAR, FACE_W, hub_d=18, hub_to=CAV_X1 - 0.3,
                          d_flat=D_FLAT, setscrew=True)
    # pinion axis +Z -> +Y ; gear axis +Z -> +X ; half-tooth phase for mesh
    pin_g = pin.rotate((0, 0, 0), (1, 0, 0), -90)
    gear_g = gear.rotate((0, 0, 0), (0, 1, 0), 90)   # phase 0 = zero interference (checked)
    return pin, gear, pin_g, gear_g, pi, gi


# ======================================================================= housing
def housing():
    drum = cylX(DRUM_R, DRUM_X0, DRUM_X1).edges().fillet(3.0)
    y_rear_end = REAR_LIP0 + LIP_T + SEAT_W
    s = SADDLE
    saddle = (cq.Workplane("XY").box(2 * s["x"], 2 * s["y"], s["z1"] - s["z0"] + 6, centered=(True, True, False))
              .translate((0, 0, s["z0"])).edges("|Z").fillet(4))
    h = drum.union(cylY(BOSS_R, Y_BOSS_F, 0)).union(cylY(BOSS_R, 0, y_rear_end)).union(saddle)
    # cavity, open on the left so the gears go in from the side
    h = h.cut(cylX(CAV_R, DRUM_X0 - 2, CAV_X1)).cut(cylY(15.0, -1, REAR_LIP0))
    # bearing lips (15 mm) and 608 seats (22.2 mm press fit)
    h = h.cut(cylY(7.5, 0, y_rear_end + 1)).cut(cylY(B608["bore_print"] / 2, REAR_LIP0 + LIP_T, y_rear_end + 1))
    h = h.cut(cylY(7.5, Y_BOSS_F - 1, 0)).cut(cylY(B608["bore_print"] / 2, Y_BOSS_F - 1, Y_SEAT_F1))
    h = h.cut(cylX(7.5, 0, X_WALL + 1)).cut(cylX(B608["bore_print"] / 2, X_SEAT0, X_WALL + 1))
    # pylon slot + M4 cross bolts
    h = h.cut(cq.Workplane("XY").box(SLOT_W, 2 * SLOT_Y, s["z1"] - 2 - s["z0"] + 0.1, centered=(True, True, False))
              .translate((0, 0, s["z0"] - 0.05)))
    for yy in (-9.0, 9.0):
        h = h.cut(cylX(2.5, -20, 20).translate((0, yy, -38.0)))   # AN3 (#10) bolt
    # M3 heat-set insert holes for the brass side wheels (6 each side)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        yy, zz = INSERT_R * math.cos(a), INSERT_R * math.sin(a)
        h = h.cut(cylX(2.0, DRUM_X0 - 0.01, DRUM_X0 + 6).translate((0, yy, zz)))
        h = h.cut(cylX(2.0, X_WALL - 6, X_WALL + 0.01).translate((0, yy, zz)))
    return h


# ======================================================================= brass flats
def wheel(center_hole=14.0, solid_hub=False):
    """6-spoke wheel, 68 mm, 0.125 in brass (side covers of the gearbox)."""
    R, rim, hubr, spoke = 34.0, 4.5, 11.0, 4.6
    w = cq.Workplane("XY").circle(R).extrude(BRASS_125)
    win = cq.Workplane("XY").circle(R - rim).circle(hubr).extrude(BRASS_125)
    spokes = None
    for k in range(6):
        sp = (cq.Workplane("XY").center((R - rim + hubr) / 2, 0).rect(R - rim - hubr + 2, spoke).extrude(BRASS_125)
              .rotate((0, 0, 0), (0, 0, 1), 60 * k))
        spokes = sp if spokes is None else spokes.union(sp)
    lugs = None
    for k in range(6):
        a = math.radians(30 + 60 * k)
        lg = cq.Workplane("XY").center(INSERT_R * math.cos(a), INSERT_R * math.sin(a)).circle(3.6).extrude(BRASS_125)
        lugs = lg if lugs is None else lugs.union(lg)
    w = w.cut(win.cut(spokes).cut(lugs))
    if center_hole:
        w = w.cut(cq.Workplane("XY").circle(center_hole / 2).extrude(BRASS_125))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        w = w.cut(cq.Workplane("XY").center(INSERT_R * math.cos(a), INSERT_R * math.sin(a)).circle(1.7).extrude(BRASS_125))
    return w


def hub_plate(front=True):
    """Prop hub plate, 0.125 in brass, 76 mm disc: 2 x M4 per blade root."""
    p = cq.Workplane("XY").circle(38).extrude(BRASS_125)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        for r in (19.0, 29.0):
            p = p.cut(cq.Workplane("XY").center(r * math.cos(a), r * math.sin(a)).circle(2.15).extrude(BRASS_125))
    if front:
        p = p.cut(cq.Workplane("XY").circle(2.25).extrude(BRASS_125))       # 8-32 stud
        for k in range(3):   # decorative lightening holes between blades
            a = math.radians(30 + 120 * k)
            p = p.cut(cq.Workplane("XY").center(27 * math.cos(a), 27 * math.sin(a)).circle(4.5).extrude(BRASS_125))
    else:
        p = p.cut(d_profile(cq.Workplane("XY"), 8.1, D_FLAT + 0.05).extrude(BRASS_125))
    return p


def crank_arm():
    a = (cq.Workplane("XY").circle(11).extrude(BRASS_250)
         .union(cq.Workplane("XY").center(0, CRANK_R).circle(8).extrude(BRASS_250)))
    # tangent web
    web = cq.Workplane("XY").polyline([(-11, 0), (11, 0), (8, CRANK_R), (-8, CRANK_R)]).close().extrude(BRASS_250)
    a = a.union(web)
    a = a.cut(d_profile(cq.Workplane("XY"), 8.1, D_FLAT + 0.05).extrude(BRASS_250))
    a = a.cut(cq.Workplane("XY").center(0, CRANK_R).circle(4.2 / 2).extrude(BRASS_250))   # tap M5 (4.2 drill)
    a = a.cut(cq.Workplane("XY").center(0, CRANK_R * 0.52).slot2D(11, 5, 90).extrude(BRASS_250))
    return a


def fin_profile_pts():
    """Pylon fin outline in (v = y - GB_Y, z) world heights."""
    zf, zt = Z_FOOT, Z_SADDLE
    ztab = HUB_Z - 30.6
    return zf, zt, ztab


def fin():
    """Swept pylon, 0.25 in brass, drawn in its own XY (x = v, y = z)."""
    zf, zt, ztab = fin_profile_pts()
    sk = (cq.Workplane("XY")
          .moveTo(-30, zf)
          .lineTo(-20, zf).lineTo(-20, zf - FOOT_T - MORTISE_D).lineTo(-4, zf - FOOT_T - MORTISE_D).lineTo(-4, zf)
          .lineTo(10, zf).lineTo(10, zf - FOOT_T - MORTISE_D).lineTo(26, zf - FOOT_T - MORTISE_D).lineTo(26, zf)
          .lineTo(38, zf)
          .spline([(27, zf + 12), (20.0, zf + 48), (17.0, zt)], includeCurrent=True)
          .lineTo(15.0, zt).lineTo(15.0, ztab).lineTo(-15.0, ztab).lineTo(-15.0, zt)
          .lineTo(-17.0, zt)
          .spline([(-20.5, zf + 55), (-23.0, zf + 16), (-30, zf)], includeCurrent=True)
          .close())
    f = sk.extrude(BRASS_250)
    for yy in (-9.0, 9.0):
        f = f.cut(cq.Workplane("XY").center(yy, HUB_Z - 38.0).circle(2.5).extrude(BRASS_250))
    return f


def fin_world(f):
    # sketch XY (x=v, y=z) -> world: x_world = thickness, y = GB_Y + v, z = z
    w = f.rotate((0, 0, 0), (1, 0, 0), 90)       # sketch y -> world z, thickness -> -y
    w = w.rotate((0, 0, 0), (0, 0, 1), 90)       # v -> world y, thickness -> +x
    return w.translate((-BRASS_250 / 2, GB_Y, 0))


def foot_plate():
    p = cq.Workplane("XY").center(4, 0).rect(80, 42).extrude(FOOT_T).edges("|Z").fillet(8)
    for y0, y1 in FIN_TABS:
        p = p.cut(cq.Workplane("XY").center((y0 + y1) / 2, 0).rect(y1 - y0 + 0.4, BRASS_250 + 0.3).extrude(FOOT_T))
    for x, y in FOOT_SCREWS:
        p = p.cut(cq.Workplane("XY").center(x, y).circle(1.6).extrude(FOOT_T))
    return p


def foot_world(p):
    return p.rotate((0, 0, 0), (0, 0, 1), 90).translate((0, GB_Y, TOP))


# ======================================================================= blades
def blade_half_width(r):
    tbl = [(12, 10), (38, 10), (48, 11.5), (70, 13.6), (88, 14.0), (108, 12.6), (120, 10.6)]
    for (r0, w0), (r1, w1) in zip(tbl, tbl[1:]):
        if r0 <= r <= r1:
            t = (r - r0) / (r1 - r0)
            t = 0.5 - 0.5 * math.cos(math.pi * t)
            return w0 + (w1 - w0) * t
    return tbl[-1][1]


def blade_planform_pts(r_from=12.0, n=48):
    rs = [r_from + (120 - r_from) * i / n for i in range(n + 1)]
    right = [(blade_half_width(r), r) for r in rs]
    tip = []
    w_end = blade_half_width(120)
    for i in range(1, 16):
        t = math.pi / 2 * i / 16
        tip.append((w_end * math.cos(t), 120 + (PROP_R - 120) * math.sin(t)))
    pts = right + tip + [(0, PROP_R)] + [(-x, y) for x, y in reversed(tip)] + [(-x, y) for x, y in reversed(right)]
    return pts


TIP_FROM = 110.0


def le_inlay(blade_wp, width=1.6, depth=0.8, r0=46.0, r1=TIP_FROM - 2):
    """Gold-filled engraved leading-edge line on the FRONT face (same laser +
    epoxy process as the runway)."""
    n = 30
    rs = [r0 + (r1 - r0) * i / n for i in range(n + 1)]
    outer = [(blade_half_width(r) - 1.2, r) for r in rs]
    inner = [(blade_half_width(r) - 1.2 - width, r) for r in reversed(rs)]
    prism = cq.Workplane("XZ").polyline(outer + inner).close().extrude(20, both=True)
    skin = blade_wp.cut(blade_wp.translate((0, depth, 0)))
    return prism.intersect(skin)


def blade_thickness(r):
    if r <= 44:
        return ROOT_T
    if r >= 105:
        return 6.5
    return ROOT_T + (6.5 - ROOT_T) * (r - 44) / (105 - 44)


def blade():
    """Walnut blade in blade frame: radial +Z, width X, thickness Y (centred)."""
    pts = blade_planform_pts()
    b = cq.Workplane("XZ").polyline(pts).close().extrude(ROOT_T / 2, both=True)
    for sgn in (1, -1):
        prof = [(44, sgn * ROOT_T / 2), (105, sgn * 3.25), (PROP_R + 5, sgn * 3.25),
                (PROP_R + 5, sgn * 20), (44, sgn * 20)]
        cutter = (cq.Workplane("YZ").polyline([(y, z) for z, y in prof]).close()
                  .extrude(60, both=True))
        b = b.cut(cutter)
    try:
        b = b.faces(">Y or <Y").edges().fillet(1.6)
    except Exception:
        b = b.faces(">Y or <Y").edges().chamfer(1.0)
    for r in (19.0, 29.0):
        b = b.cut(cq.Workplane("XZ").center(0, r).circle(2.15).extrude(ROOT_T, both=True))
    return b


def tip_overlay():
    pts = blade_planform_pts(r_from=TIP_FROM)
    # close along the straight cut line
    return cq.Workplane("XY").polyline(pts).close().extrude(BRASS_040)


def place_blade(part, k):
    """blade frame -> world. Blade k at 90 + 120k deg in the XZ disc."""
    ang = 90 + 120 * k
    p = part.rotate((0, 0, 0), (0, 1, 0), -(ang - 90))
    return G(p.translate((0, Y_PROP, 0)))


def tip_overlays_world(k):
    t = tip_overlay()                                     # XY plane, thickness +Z
    out = []
    for side in (1, -1):
        o = t.rotate((0, 0, 0), (1, 0, 0), 90)            # y->z, thickness -> -y
        if side > 0:
            o = o.translate((0, -3.25, 0))                 # front face  (-Y side) of blade
        else:
            o = o.translate((0, 3.25 + BRASS_040, 0))
        out.append(place_blade(o, k))
    return out


# ======================================================================= base
def base_part():
    rw = Runway(DESIGNATOR, y1=RUNWAY_END, hw1=33.0)
    b = base_block()
    inl = runway_inlay(rw)
    b = engrave(b, inl)
    # fin tab mortises (rectangular, drill + chisel or 1/4" spiral bit + jig)
    for y0, y1 in FIN_TABS:
        b = b.cut(cq.Workplane("XY").box(BRASS_250 + 0.4, y1 - y0 + 0.6, MORTISE_D + 0.5, centered=(True, True, False))
                  .translate((0, GB_Y + (y0 + y1) / 2, TOP - MORTISE_D - 0.5)))
    # foot-plate screw pilots #4 (2.0 mm)
    for x, y in FOOT_SCREWS:
        b = b.cut(cq.Workplane("XY").circle(1.0).extrude(-14).translate((y * -1 if False else -y, GB_Y + x, TOP)))
    # display-rod socket 2.4 mm x 14
    b = b.cut(cq.Workplane("XY").circle(1.25).extrude(-14).translate(ROD_BASE))
    # edge-light pin pilots 1.5 mm
    for x, y in rw.light_positions():
        b = b.cut(cq.Workplane("XY").circle(0.75).extrude(-11).translate((x, y, TOP)))
    return b, inl, rw


# ======================================================================= build
def build():
    P = {}   # name -> dict(wp, color, sa, qty_note)

    def add(name, wp, color, sa):
        P[name] = dict(wp=wp, color=color, sa=sa)

    print("base ...", flush=True)
    base, inl, rw = base_part()
    add("FA-P-W01_walnut_base", base, "walnut", "SA1_base")
    add("FA-P-X01_runway_gold_fill", inl, "gold", "SA1_base")
    add("FA-P-H01_edge_light_pins", edge_pins(rw), "brass", "SA1_base")
    add("FA-P-H02_nameplate_2x4", plaque_solid(), "gold", "SA1_base")
    add("FA-P-H03_bun_feet", bun_feet(), "brass", "SA1_base")

    print("pylon ...", flush=True)
    f = fin()
    add("FA-P-B01_pylon_fin", fin_world(f), "brass", "SA2_pylon")
    fp = foot_plate()
    add("FA-P-B02_pylon_foot", foot_world(fp), "brass", "SA2_pylon")
    screws = []
    for x, y in FOOT_SCREWS:
        screws.append(button_bolt(12, d=2.8, head_d=5.4, head_h=1.8).translate((-y, GB_Y + x, TOP + FOOT_T)).val())
    add("FA-P-H04_foot_wood_screws", cq.Workplane().add(cq.Compound.makeCompound(screws)), "brass", "SA2_pylon")

    print("gears ...", flush=True)
    pin, gear, pin_g, gear_g, pi, gi = gears()
    print("  pinion", {k: round(v, 2) for k, v in pi.items()}, "\n  crank gear", {k: round(v, 2) for k, v in gi.items()})
    add("FA-P-P02_bevel_pinion_15T", G(pin_g), "brass", "SA3_gearbox")
    add("FA-P-P03_bevel_gear_30T", G(gear_g), "brass", "SA3_gearbox")
    print("housing ...", flush=True)
    hs = housing()
    add("FA-P-P01_gearbox_housing", G(hs), "brass_dk", "SA3_gearbox")
    wl = wheel(center_hole=0)
    wr = wheel(center_hole=14.0)
    add("FA-P-B03_side_wheel_left", G(to_axis(wl, "-X").translate((DRUM_X0, 0, 0))), "brass", "SA3_gearbox")
    add("FA-P-B04_side_wheel_right", G(to_axis(wr, "+X").translate((X_WALL, 0, 0))), "brass", "SA3_gearbox")
    brgs = [G(to_axis(bearing_608(), "-Y").translate((0, Y_SEAT_F1, 0))),
            G(to_axis(bearing_608(), "+Y").translate((0, REAR_LIP0 + LIP_T, 0))),
            G(to_axis(bearing_608(), "+X").translate((X_SEAT0, 0, 0)))]
    add("FA-P-H05_608ZZ_bearings", cq.Workplane().add(cq.Compound.makeCompound([b.val() for b in brgs])), "steel", "SA3_gearbox")
    y_shaft_r = REAR_LIP0 + LIP_T + SEAT_W
    prop_shaft = G(to_axis(shaft(y_shaft_r - (Y_ROOT_F + 1.0)), "-Y").translate((0, y_shaft_r, 0)))
    add("FA-P-H06_prop_shaft_8mm", prop_shaft, "steel", "SA3_gearbox")
    crank_shaft = G(to_axis(shaft(X_COLLAR1 - 0.5 - 7.0), "+X").translate((7.0, 0, 0)))
    add("FA-P-H07_crank_shaft_8mm", crank_shaft, "steel", "SA3_gearbox")
    # cross bolts through saddle
    xb = []
    for yy in (-9.0, 9.0):
        xb.append(G(to_axis(button_bolt(26), "-X").translate((-SADDLE["x"], yy, -38))).val())
        xb.append(G(to_axis(acorn_nut(), "+X").translate((SADDLE["x"], yy, -38))).val())
    add("FA-P-H08_saddle_bolts_M4", cq.Workplane().add(cq.Compound.makeCompound(xb)), "brass", "SA3_gearbox")

    print("propeller ...", flush=True)
    bl = blade()
    le = le_inlay(bl)
    bl_cut = bl.cut(le)
    for k in range(3):
        add(f"FA-P-W02_blade_{k+1}", place_blade(bl_cut, k), "walnut_lt", "SA4_propeller")
        add(f"FA-P-X02_blade_line_{k+1}", place_blade(le, k), "gold", "SA4_propeller")
        tips = tip_overlays_world(k)
        add(f"FA-P-B05_tip_caps_{k+1}", cq.Workplane().add(cq.Compound.makeCompound([t.val() for t in tips])), "brass", "SA4_propeller")
    hr = hub_plate(front=False)
    hf = hub_plate(front=True)
    add("FA-P-B06_hub_plate_rear", G(to_axis(hr, "+Y").translate((0, Y_ROOT_R, 0))), "brass", "SA4_propeller")
    add("FA-P-B07_hub_plate_front", G(to_axis(hf, "-Y").translate((0, Y_ROOT_F, 0))), "brass", "SA4_propeller")
    hb = []
    for k in range(3):
        a = math.radians(90 + 120 * k)
        for r in (19.0, 29.0):
            x, z = r * math.cos(a), r * math.sin(a)
            hb.append(G(to_axis(button_bolt(24), "-Y").translate((x, Y_HUBF, z))).val())
            hb.append(G(to_axis(acorn_nut(), "+Y").translate((x, Y_HUBR, z))).val())
    add("FA-P-H09_hub_bolts_M4", cq.Workplane().add(cq.Compound.makeCompound(hb)), "brass", "SA4_propeller")
    add("FA-P-H10_shaft_collar_front", G(to_axis(collar(), "-Y").translate((0, Y_COLLAR1, 0))), "black", "SA4_propeller")
    add("FA-P-H11_spinner_knob", G(to_axis(spinner(), "-Y").translate((0, Y_HUBF - 2.5, 0))), "brass", "SA4_propeller")
    add("FA-P-H12_stud_nut", G(to_axis(cq.Workplane("XY").polygon(6, 9.2).extrude(2.5), "-Y").translate((0, Y_HUBF, 0))), "brass", "SA4_propeller")

    print("crank ...", flush=True)
    ca = crank_arm()
    ang = -50  # arm pose for renders
    arm_w = to_axis(ca, "+X").rotate((0, 0, 0), (1, 0, 0), ang).translate((X_ARM0, 0, 0))
    add("FA-P-B08_crank_arm", G(arm_w), "brass", "SA5_crank")
    hx = CRANK_R * math.cos(math.radians(90 + ang))
    hpos = (X_ARM1 + 0.6, -CRANK_R * math.sin(math.radians(ang)) * 0 + CRANK_R * math.cos(math.radians(ang + 90)) * 0, 0)
    # arm hole is at sketch (0, CRANK_R) -> after to_axis(+X): (x, y=CRANK_R?, ...) compute exactly:
    probe = to_axis(cq.Workplane("XY").center(0, CRANK_R).circle(0.1).extrude(0.1), "+X").rotate((0, 0, 0), (1, 0, 0), ang)
    c = probe.val().BoundingBox().center
    hy, hz = c.y, c.z
    add("FA-P-W03_crank_handle", G(to_axis(handle(), "+X").translate((X_ARM1 + 0.8, hy, hz))), "walnut", "SA5_crank")
    add("FA-P-H13_crank_collar", G(to_axis(collar(), "+X").translate((X_ARM1, 0, 0))), "black", "SA5_crank")
    add("FA-P-P04_crank_spacer", G(to_axis(cq.Workplane("XY").circle(6.0).circle(4.15).extrude(X_ARM0 - X_WHEEL1 + 2.0), "+X")
                                     .translate((X_WHEEL1 - 2.0, 0, 0))), "black", "SA5_crank")
    add("FA-P-H14_handle_bolt_M5", G(to_axis(button_bolt(50, d=5, head_d=9.5, head_h=2.8), "+X")
                                      .translate((X_ARM1 + 0.8 + HANDLE_L + 0.6, hy, hz))), "brass", "SA5_crank")

    print("aircraft ...", flush=True)
    ac = airliner()
    acw = pose_aircraft(ac, AC_POS, pitch=5, roll=-10, yaw=10)
    add("FA-P-P05_airliner", acw, "gold", "SA6_on_final")
    bbac = acw.val().BoundingBox()
    rod, rod_len = display_rod(ROD_BASE[:2] + (TOP - 12,), (AC_POS[0], AC_POS[1] - 1.0, AC_POS[2] - 3.0), bulge=(4, -22, -10))
    add("FA-P-H15_display_rod_3-32", rod, "brass", "SA6_on_final")
    print(f"  display rod length {rod_len:.0f} mm", flush=True)
    return P, dict(base=base, pin=pin, gear=gear, pin_g=pin_g, gear_g=gear_g, housing=hs, wheel_l=wl, wheel_r=wr, hub_r=hr, hub_f=hf,
                   crank=ca, fin=f, foot=fp, blade=bl_cut, handle=handle(), airliner=ac, rw=rw, rod_len=rod_len)


# ======================================================================= checks
def checks(P, raw):
    rep = []
    pin_g = raw["pin_g"]; gear_g = raw["gear_g"]
    ov = pin_g.intersect(gear_g)
    v = sum(x.Volume() for x in ov.vals()) if ov.vals() else 0.0
    rep.append(f"bevel mesh interference volume: {v:.3f} mm3 (want ~0)")
    hs = raw["housing"]
    for nm in ("pin_g", "gear_g"):
        o = hs.intersect(raw[nm])
        vv = sum(x.Volume() for x in o.vals()) if o.vals() else 0.0
        rep.append(f"housing vs {nm}: {vv:.3f} mm3")
    # crank sweep vs prop disc and hub nuts
    handle_min_y = -(CRANK_R + HANDLE_D / 2)
    arm_min_y = -(CRANK_R + 8)
    nut_r = 29 + 3.5
    rep.append(f"crank handle min y {handle_min_y:.1f} vs blade rear face {Y_ROOT_R:.1f}: clearance {handle_min_y - Y_ROOT_R:+.1f} mm")
    rep.append(f"crank arm x from {X_ARM0:.1f}; hub-nut sweep radius {nut_r:.1f}: clearance {X_ARM0 - nut_r:+.1f} mm")
    rep.append(f"blade tip to base top: {HUB_Z - PROP_R - TOP:.1f} mm")
    bb = cq.Workplane().add(cq.Compound.makeCompound([d["wp"].val() if len(d["wp"].vals()) == 1 else
                                                    cq.Compound.makeCompound(d["wp"].vals()) for d in P.values()])).val().BoundingBox()
    rep.append(f"overall envelope X {bb.xlen:.0f}  Y {bb.ylen:.0f}  Z {bb.zlen:.0f} mm (incl. feet)")
    rep.append(f"display rod: cut {raw['rod_len'] + 14 + 6:.0f} mm of 3/32 in brass rod (14 mm in base, 6 mm in aircraft)")
    return rep


FAB = {   # part -> (process, stock, qty) ; raw key for flat/print geometry
    "FA-P-B01_pylon_fin": ("laser", "C260 brass 0.250 in", 1, "fin"),
    "FA-P-B02_pylon_foot": ("laser", "C260 brass 0.125 in", 1, "foot"),
    "FA-P-B03_side_wheel_left": ("laser", "C260 brass 0.125 in", 1, "wheel_l"),
    "FA-P-B04_side_wheel_right": ("laser", "C260 brass 0.125 in", 1, "wheel_r"),
    "FA-P-B05_tip_cap": ("laser", "C260 brass 0.040 in", 6, "tip"),
    "FA-P-B06_hub_plate_rear": ("laser", "C260 brass 0.125 in", 1, "hub_r"),
    "FA-P-B07_hub_plate_front": ("laser", "C260 brass 0.125 in", 1, "hub_f"),
    "FA-P-B08_crank_arm": ("laser", "C260 brass 0.250 in", 1, "crank"),
    "FA-P-P01_gearbox_housing": ("print", "PETG matte black", 1, "housing"),
    "FA-P-P02_bevel_pinion_15T": ("print", "PETG (silk-brass PLA ok)", 1, "pin"),
    "FA-P-P03_bevel_gear_30T": ("print", "PETG (silk-brass PLA ok)", 1, "gear"),
    "FA-P-P04_crank_spacer": ("print", "PETG matte black", 1, "spacer"),
    "FA-P-P05_airliner": ("print", "resin or PLA, gold finish", 1, "airliner"),
    "FA-P-W01_walnut_base": ("wood", "8/4 black walnut", 1, "base"),
    "FA-P-W02_blade": ("wood", "4/4 black walnut planed to 1/2 in", 3, "blade"),
    "FA-P-W03_crank_handle": ("wood", "walnut turning square 1 in (or print)", 1, "handle"),
}


def export_all(P, raw):
    import json
    steps = os.path.join(OUT["step"]); parts_dir = os.path.join(steps, "parts")
    ensure(parts_dir, os.path.join(OUT["stl"], "print"), os.path.join(OUT["stl"], "reference"))
    # ---- fabrication geometry, local frames
    raw["tip"] = tip_overlay()
    raw["spacer"] = cq.Workplane("XY").circle(6.0).circle(4.15).extrude(X_ARM0 - X_WHEEL1 + 2.0)
    for name, (proc, stock, qty, key) in FAB.items():
        wp = raw[key]
        if not QUICK:
            export_part(wp, name, step_dir=parts_dir)
        if proc == "laser":
            t = stock.split()[-2]
            dxf_from_profile(wp, os.path.join(OUT["dxf"], f"{name}__brass_{t}in_qty{qty}.dxf"))
        if proc == "print":
            pw = wp
            if key in ("pin", "gear"):
                pw = wp.rotate((0, 0, 0), (1, 0, 0), 180)      # hub on the bed, teeth up
            if key == "housing":
                pw = wp.rotate((0, 0, 0), (0, 1, 0), 90)       # right (bearing) face on the bed
            bb = pw.val().BoundingBox()
            pw = pw.translate((-bb.center.x, -bb.center.y, -bb.zmin))
            export_part(pw, name, stl_dir=os.path.join(OUT["stl"], "print"), tol=0.01, ang=0.1)
        if proc == "wood":
            export_part(wp, name, stl_dir=os.path.join(OUT["stl"], "reference"), tol=0.05, ang=0.2)
    # ---- world-positioned STL of every part (for viewing / slicer previews)
    for name, d in P.items():
        export_part(d["wp"], name, stl_dir=os.path.join(ROOT, "_render"))
    json.dump({k: dict(color=v["color"], sa=v["sa"]) for k, v in P.items()},
              open(os.path.join(ROOT, "_render", "parts.json"), "w"), indent=1)
    if QUICK:
        return
    # ---- assemblies
    SA_NAMES = {"SA1_base": "SA1_runway_base", "SA2_pylon": "SA2_pylon", "SA3_gearbox": "SA3_gearbox",
                "SA4_propeller": "SA4_propeller", "SA5_crank": "SA5_hand_crank", "SA6_on_final": "SA6_aircraft_on_final"}
    full = cq.Assembly(name="FA-PROP_full_assembly")
    for sa, sa_name in SA_NAMES.items():
        a = cq.Assembly(name=sa_name)
        for name, d in P.items():
            if d["sa"] != sa:
                continue
            c = COL[d["color"]]
            shape = d["wp"].val() if len(d["wp"].vals()) == 1 else cq.Compound.makeCompound(d["wp"].vals())
            a.add(shape, name=name, color=cq.Color(*c))
        a.save(os.path.join(steps, f"FA-PROP_{sa_name}.step"))
        full.add(a, name=sa_name)
    full.save(os.path.join(steps, "FA-PROP_full_assembly.step"))


def svgs(raw):
    sv = OUT["svg"]
    runway_svg(raw["rw"], os.path.join(sv, f"FA-PROP_runway_{DESIGNATOR}_engrave_1to1.svg"),
               title=f"Final Approach runway {DESIGNATOR} - 0.8 mm engrave")
    plaque_svg(os.path.join(sv, "FA-PROP_nameplate_2x4_engrave.svg"),
               'CAPTAIN FIRST "CALLSIGN" LAST', "35 YEARS OF SERVICE \u2022 AIRLINE NAME",
               "1991 \u2013 2026 \u2022 21,500 FLIGHT HOURS", "\u201cFinal Approach \u2022 Blue Skies and Tailwinds\u201d")
    # ---- blade template (planform + side taper), 1:1
    pts = blade_planform_pts()
    W, H = 120, PROP_R + 40
    tx = lambda x: 30 + x
    ty = lambda r: H - 15 - r
    b = [svg_poly(pts, tx, ty, sw=0.35)]
    for r in (19.0, 29.0):
        b.append(f'<circle cx="{tx(0):.2f}" cy="{ty(r):.2f}" r="2.15" fill="none" stroke="black" stroke-width="0.3"/>')
    b.append(svg_poly([(-blade_half_width(TIP_FROM) - 3, TIP_FROM), (blade_half_width(TIP_FROM) + 3, TIP_FROM)], tx, ty,
                      stroke="red", sw=0.25, close=False, extra='stroke-dasharray="2,1"'))
    b.append(svg_text(tx(18), ty(TIP_FROM) + 1, "brass tip cap line", 3, color="red"))
    b.append(svg_poly([(-12, 38), (12, 38)], tx, ty, stroke="blue", sw=0.25, close=False, extra='stroke-dasharray="1,1"'))
    b.append(svg_text(tx(14), ty(38) + 1, "hub plate edge (R38)", 3, color="blue"))
    n = 30
    rs = [46 + (TIP_FROM - 2 - 46) * i / n for i in range(n + 1)]
    le = [(blade_half_width(r) - 1.2, r) for r in rs] + [(blade_half_width(r) - 2.8, r) for r in reversed(rs)]
    b.append(svg_poly(le, tx, ty, stroke="none", fill="#c8a24f", sw=0))
    b.append(svg_text(tx(-30) + 2, ty(PROP_R) - 4, "BLADE x3 - 1/2 in walnut, grain along the blade", 3.4))
    # side view (thickness taper)
    sx = lambda y: 92 + y
    side = [(-ROOT_T / 2, 12), (-ROOT_T / 2, 44), (-3.25, 105), (-3.25, PROP_R), (3.25, PROP_R), (3.25, 105),
            (ROOT_T / 2, 44), (ROOT_T / 2, 12)]
    b.append(svg_poly(side, sx, ty, sw=0.3))
    b.append(svg_text(sx(0), ty(PROP_R) - 4, "EDGE VIEW: 12.7 -> 6.5 mm", 3, anchor="middle"))
    b.append(svg_text(sx(8), ty(44), "taper starts R44", 2.6))
    b.append(svg_text(sx(5), ty(105), "flat from R105", 2.6))
    b.append(svg_scale_bar(4, H - 4))
    open(os.path.join(sv, "FA-PROP_blade_template_1to1.svg"), "w").write(
        svg_doc(W + 20, H, "\n".join(b), "Print 1:1. Black = bandsaw/scroll-saw line; gold band = 0.8 mm laser-engraved leading-edge line"))
    # ---- crank handle turning drawing
    prof = HANDLE_PROFILE
    tx2 = lambda x: 30 + x
    ty2 = lambda z: 10 + z
    outline = prof + [(-r, z) for r, z in reversed(prof)]
    b = [svg_poly(outline, tx2, ty2, sw=0.35),
         svg_poly([(-3.3, 0), (-3.3, HANDLE_L), (3.3, HANDLE_L), (3.3, 0)], tx2, ty2, stroke="red", sw=0.2, close=False,
                  extra='stroke-dasharray="1,1"'),
         svg_text(45, 20, "CRANK HANDLE - walnut, turn between centres", 3.2),
         svg_text(45, 25, "6.6 mm bore for 1/4 in brass tube bushing", 3),
         svg_text(45, 30, "Max dia 18 mm, length 44 mm", 3),
         svg_text(45, 35, "Or print FA-P-W03 in wood-fill PLA", 3),
         svg_scale_bar(45, 50)]
    open(os.path.join(sv, "FA-PROP_crank_handle_turning_1to1.svg"), "w").write(svg_doc(150, 60, "\n".join(b), "1:1"))


if __name__ == "__main__":
    P, raw = build()
    svgs(raw)
    print("export ...", flush=True)
    export_all(P, raw)
    rep = checks(P, raw)
    open(os.path.join(ROOT, "_render", "checks.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    print("done", flush=True)
