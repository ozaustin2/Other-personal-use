"""
Sink caddy: dish brush cradle + washcloth bar + top shelf + drip tray with spout.
CadQuery (writes STEP + STL). All units mm.

Axes: X = along the backsplash (left/right), Y = depth (-Y = front, toward
you/the sink), Z = up from the counter.

Three printed parts, each fits a 256 x 256 bed with no supports:
  1. base   - drip tray, sloped floor, front-left drain spout, brush cradle
              (bristle ribs + handle yoke), 4 pins for the frame
  2. frame  - back wall, two side panels, top shelf (prints lying on its back)
  3. rod    - washcloth bar (prints flat, D-profile), pushes through the panels
"""
import math, os, sys
import cadquery as cq

# ------------------------------------------------------------------ PARAMETERS
MAX_H      = 195.0   # to the windowsill
TOP_CLEAR  = 7.0     # gap left under the sill
L, D       = 240.0, 150.0    # tray footprint (X, Y); keep <= bed
TRAY_H     = 28.0
WALL       = 2.4
CORNER_R   = 10.0
FLOOR_HI   = 7.0     # floor top at the back-right corner
FLOOR_LO   = 3.0     # floor top at the drain outlet (front-left)

# brush (from the photos: ~320 mm long, head ~70-75 mm wide, grip ~20-25 mm)
BRUSH_LEN  = 320.0
BRUSH_ANG  = 22.0    # incline from horizontal
RIB_X      = (-95.0, -75.0, -55.0)   # bristle-rest ribs
RIB_Y      = (-68.0, -12.0)           # rib span (front zone)
RIB_Z0     = 26.0    # rib top height at x = -85
YOKE_X, YOKE_Y = 92.0, -40.0
YOKE_W, YOKE_DEPTH = 32.0, 18.0       # U opening for the grip

# open-top cloth rack (v2: no shelf, cloth drapes over the bar from above)
SPINE_Y1   = D/2 - WALL - 0.6    # back face of the spine (sits inside the tray back wall)
SPINE_T    = 5.0
SPINE_TOP  = 178.0               # well under MAX_H - TOP_CLEAR
ARM_T      = 6.0
ROD_D      = 12.0
ROD_Y, ROD_Z = 26.0, 164.0       # bar out in front of the spine, open above
PAD_Z      = FLOOR_HI + 1.0      # flat tops of the spine pads
PIN_D, PIN_H = 4.6, 6.0

# spout
SPOUT_X    = -95.0   # centre of outlet along the front wall
SPOUT_W    = 22.0    # channel inner width
SPOUT_LEN  = 32.0    # projection past the front wall
SPOUT_WALL = 2.0

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))

# ------------------------------------------------------------------ 1. BASE
def floor_plane_cut():
    """Solid ABOVE the sloped floor (to subtract from the tray block)."""
    x_out, y_out = SPOUT_X, -D/2
    x_far, y_far = L/2, D/2
    dz = FLOOR_HI - FLOOR_LO
    # plane z = FLOOR_LO + a*(x-x_out) + b*(y-y_out), split the rise between x and y
    a = (dz*0.5)/(x_far - x_out)
    b = (dz*0.5)/(y_far - y_out)
    big = cq.Workplane("XY").box(1000, 1000, 400, centered=(True, True, False))
    nx, ny = -a, -b
    n = cq.Vector(nx, ny, 1).normalized()
    ang = math.degrees(math.acos(n.z))
    axis = cq.Vector(0, 0, 1).cross(n)
    big = big.rotate((0, 0, 0), axis.toTuple(), ang)
    return big.translate((x_out, y_out, FLOOR_LO)), a, b

def base():
    outer = (cq.Workplane("XY").rect(L, D).extrude(TRAY_H)
             .edges("|Z").fillet(CORNER_R))
    inner = (cq.Workplane("XY").rect(L-2*WALL, D-2*WALL).extrude(TRAY_H+10)
             .edges("|Z").fillet(CORNER_R-WALL))
    above, a, b = floor_plane_cut()
    tray = outer.cut(inner.intersect(above))
    tray = tray.faces(">Z").edges().fillet(1.0)

    zf = lambda x, y: FLOOR_LO + a*(x-SPOUT_X) + b*(y+D/2)   # floor height

    # outlet notch in the front wall + spout channel
    notch = box(SPOUT_X-SPOUT_W/2, SPOUT_X+SPOUT_W/2, -D/2-1, -D/2+WALL+1, FLOOR_LO, TRAY_H+1)
    tray = tray.cut(notch)
    ch_floor = 2.2
    spout = box(SPOUT_X-SPOUT_W/2-SPOUT_WALL, SPOUT_X+SPOUT_W/2+SPOUT_WALL,
                -D/2-SPOUT_LEN, -D/2+0.5, 0, 10)
    spout = spout.faces("<Y").edges("|Z").fillet(1.0)
    spout = spout.cut(box(SPOUT_X-SPOUT_W/2, SPOUT_X+SPOUT_W/2, -D/2-SPOUT_LEN-1, -D/2+1, ch_floor, 20))
    # drip-break groove under the tip so water doesn't run back under the spout
    spout = spout.cut(box(SPOUT_X-SPOUT_W/2-SPOUT_WALL-1, SPOUT_X+SPOUT_W/2+SPOUT_WALL+1,
                          -D/2-SPOUT_LEN+4, -D/2-SPOUT_LEN+6, -1, 1.2))
    # ramp from the outlet floor down to the channel floor
    tray = tray.union(spout)

    # bristle-rest ribs (thin, rounded tops follow the brush angle)
    t = math.tan(math.radians(BRUSH_ANG))
    for rx in RIB_X:
        ztop = RIB_Z0 + (rx - RIB_X[1])*t
        rib = box(rx-1.2, rx+1.2, RIB_Y[0], RIB_Y[1], 1.0, ztop)
        rib = rib.edges("|X and >Z").fillet(1.1)
        tray = tray.union(rib)

    # handle yoke: post + U, all printable (U opens upward)
    yoke_z = RIB_Z0 + (YOKE_X - RIB_X[1])*t + 19.0    # grip underside (bristles down on ribs)
    post_w = YOKE_W + 2*5
    post = box(YOKE_X-6, YOKE_X+6, YOKE_Y-post_w/2, YOKE_Y+post_w/2, 1.0, yoke_z + YOKE_DEPTH)
    u = (cq.Workplane("YZ").center(YOKE_Y, yoke_z + YOKE_DEPTH)
         .rect(YOKE_W, 2*YOKE_DEPTH).extrude(20).translate((YOKE_X-10, 0, 0)))
    u_round = (cq.Workplane("YZ").center(YOKE_Y, yoke_z + YOKE_W/2)
               .circle(YOKE_W/2).extrude(20).translate((YOKE_X-10, 0, 0)))
    post = post.cut(u.cut(box(-1e3, 1e3, -1e3, 1e3, -1e3, yoke_z + YOKE_W/2)).union(u_round))
    post = post.edges("|X").fillet(1.5)
    tray = tray.union(post)
    yoke_info = (YOKE_X, YOKE_Y, yoke_z)

    # frame pads with locating pins (flat tops above the sloped floor)
    for (px, py) in pad_xy():
        pad = box(px-7, px+7, py-7, py+7, 1.0, PAD_Z)
        pin = cq.Workplane("XY").circle(PIN_D/2).extrude(PIN_H).translate((px, py, PAD_Z))
        pin = pin.faces(">Z").edges().chamfer(0.8)
        tray = tray.union(pad).union(pin)
    return tray, yoke_info

def pad_xy():
    return [(x, SPINE_Y1 - 7) for x in (-100.0, -35.0, 35.0, 100.0)]

# ------------------------------------------------------------------ 2. RACK
def frame():
    """Back spine + two arms with open-top hooks for the cloth bar.
    Prints lying on its back (spine face on the bed), no supports."""
    xi = L/2 - WALL - 0.6
    y1 = SPINE_Y1
    y0 = y1 - SPINE_T
    f = box(-xi, xi, y0, y1, PAD_Z, SPINE_TOP)
    f = f.edges("|Y and >Z").fillet(6)
    # windows in the spine (less plastic, lets the cloth breathe)
    for cx in (-xi/2 - 2, xi/2 + 2):
        win = box(cx - (xi/2 - 16), cx + (xi/2 - 16), y0 - 1, y1 + 1, 40, 140)
        f = f.cut(win.edges("|Y").fillet(14))
    # feet blocks over the base pins
    for (px, py) in pad_xy():
        f = f.union(box(px-7, px+7, py-7, y1, PAD_Z, PAD_Z + 12))
        f = f.cut(cq.Workplane("XY").circle(PIN_D/2 + 0.25).extrude(PIN_H + 1)
                  .translate((px, py, PAD_Z - 0.5)))
    # arms (side plates) carrying the bar out in front of the spine
    r = ROD_D/2
    arm2d = [(y1, 96), (y1, SPINE_TOP), (ROD_Y + r + 5, ROD_Z + r + 6),
             (ROD_Y - r - 5, ROD_Z + r + 2), (ROD_Y - r - 5, ROD_Z - r - 2),
             (ROD_Y + 2, ROD_Z - r - 7), (y1 - 26, 96)]
    for sx in (-1, 1):
        x0 = xi - ARM_T if sx > 0 else -xi
        arm = (cq.Workplane("YZ").polyline(arm2d).close().extrude(ARM_T).translate((x0, 0, 0)))
        arm = arm.edges("|X").fillet(2.5)
        f = f.union(arm)
    # open-top hook: round seat + slot straight up, neck 0.8 mm narrower = gentle snap
    seat = (cq.Workplane("YZ").center(ROD_Y, ROD_Z).circle(r + 0.3).extrude(2*xi + 10)
            .translate((-xi - 5, 0, 0)))
    neck = box(-xi - 5, xi + 5, ROD_Y - (r - 0.4), ROD_Y + (r - 0.4), ROD_Z, ROD_Z + 40)
    f = f.cut(seat).cut(neck)
    return f

# ------------------------------------------------------------------ 3. ROD
def rod():
    """Cloth bar: drops into the hooks; end caps sit outside the arms."""
    xi = L/2 - WALL - 0.6
    r = ROD_D/2
    flat = box(-1e3, 1e3, -1e3, 1e3, -1e3, ROD_Z - r + 1.0)   # D-flat to print on
    body = (cq.Workplane("YZ").center(ROD_Y, ROD_Z).circle(r).extrude(2*xi + 1)
            .translate((-xi - 0.5, 0, 0)))
    for s in (-1, 1):
        x0 = (xi + 0.5) if s > 0 else -(xi + 3.5)
        body = body.union(cq.Workplane("YZ").center(ROD_Y, ROD_Z).circle(r + 3).extrude(3)
                          .translate((x0, 0, 0)))
    return body.cut(flat)

# ------------------------------------------------------------------ BUILD
if __name__ == "__main__":
    b, yoke = base()
    f = frame()
    r = rod()
    os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)
    asm = cq.Assembly(name="sink_caddy")
    asm.add(b, name="base", color=cq.Color(0.95, 0.95, 0.93))
    asm.add(f, name="frame", color=cq.Color(0.45, 0.70, 0.55))
    asm.add(r, name="rod", color=cq.Color(0.30, 0.30, 0.32))
    want_step = "--step" in sys.argv
    for name, part in (("base", b), ("frame", f), ("rod", r)):
        cq.exporters.export(part, os.path.join(OUT, "stl", f"_{name}_assembled_pos.stl"), tolerance=0.05, angularTolerance=0.1)
        if want_step:
            cq.exporters.export(part, os.path.join(OUT, "step", f"sink_caddy_{name}.step"))
    if want_step:
        asm.save(os.path.join(OUT, "step", "sink_caddy_assembly.step"))
    bb = b.union(f).val().BoundingBox()
    print(f"overall: X {bb.xlen:.1f}  Y {bb.ylen:.1f}  Z {bb.zmax:.1f} (limit {MAX_H})")
    print("yoke (x,y,z grip underside):", tuple(round(v, 1) for v in yoke))
