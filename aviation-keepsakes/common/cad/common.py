"""
Shared CAD for the Final Approach aviation keepsakes (CadQuery 2.x).

World axes, used by every product:
    X  across the base (+X = viewer's right)
    Y  along the base  (-Y = FRONT / nameplate end, +Y = back)
    Z  up, z = 0 is the underside of the walnut base

Everything is in millimetres.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

import cadquery as cq
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MplPath
from matplotlib.textpath import TextPath

IN = 25.4

# ---------------------------------------------------------------- stock sizes
# SendCutSend C260 brass gauges (nominal)
BRASS_040 = 0.040 * IN    # 1.016  overlays, tip caps
BRASS_063 = 0.063 * IN    # 1.600  rings, flanges
BRASS_125 = 0.125 * IN    # 3.175  plates, hub plates, link rods
BRASS_250 = 0.250 * IN    # 6.350  pylon, crank arm, master rod
WALNUT_SHEET = 0.125 * IN  # 1/8" solid walnut laser sheet (Ocooch / similar)

# 608 / 625 bearings
B608 = dict(od=22.0, id=8.0, w=7.0, bore_print=22.2)
B625 = dict(od=16.0, id=5.0, w=5.0, bore_print=16.2)

# ---------------------------------------------------------------- base block
@dataclass
class BaseSpec:
    L: float = 280.0          # bottom footprint length (Y)
    W: float = 135.0          # bottom footprint width  (X)
    H: float = 44.0           # thickness = surfaced 8/4 walnut
    side_taper: float = 12.0  # deg from vertical, sides and back (table-saw bevel)
    front_bevel: float = 45.0  # deg from vertical, nameplate face
    edge_chamfer: float = 2.0  # top arris, router chamfer bit / sanding

    @property
    def y_front_bot(self): return -self.L / 2
    @property
    def y_back_bot(self): return self.L / 2
    @property
    def y_front_top(self): return -self.L / 2 + self.H * math.tan(math.radians(self.front_bevel))
    @property
    def y_back_top(self): return self.L / 2 - self.H * math.tan(math.radians(self.side_taper))
    @property
    def hw_top(self): return self.W / 2 - self.H * math.tan(math.radians(self.side_taper))
    @property
    def top_len(self): return self.y_back_top - self.y_front_top


BASE = BaseSpec()


def base_block(spec: BaseSpec = BASE) -> cq.Workplane:
    """Tapered walnut block: four table-saw bevel cuts + router chamfer."""
    b, t = spec, spec
    bot = [(-b.W / 2, b.y_front_bot), (b.W / 2, b.y_front_bot),
           (b.W / 2, b.y_back_bot), (-b.W / 2, b.y_back_bot)]
    top = [(-t.hw_top, t.y_front_top), (t.hw_top, t.y_front_top),
           (t.hw_top, t.y_back_top), (-t.hw_top, t.y_back_top)]
    w0 = cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in bot], close=True)
    w1 = cq.Wire.makePolygon([cq.Vector(x, y, b.H) for x, y in top], close=True)
    solid = cq.Solid.makeLoft([w0, w1], ruled=True)
    wp = cq.Workplane().add(solid)
    if spec.edge_chamfer > 0:
        wp = wp.faces(">Z").edges().chamfer(spec.edge_chamfer)
    return wp


def front_face_frame(spec: BaseSpec = BASE):
    """(origin, x_dir, normal) of the nameplate face centre."""
    yc = (spec.y_front_bot + spec.y_front_top) / 2
    zc = spec.H / 2
    a = math.radians(spec.front_bevel)
    normal = cq.Vector(0, -math.cos(a), math.sin(a))
    return cq.Vector(0, yc, zc), cq.Vector(1, 0, 0), normal


# ---------------------------------------------------------------- runway art
@dataclass
class Runway:
    """Forced-perspective runway laid on the base top.

    Runway-space: u in [-1, 1] across, d in [0, 1] along (0 = threshold at front).
    The far end is narrower AND markings are compressed toward the back, so it
    reads as 'on final approach' from the nameplate side.
    """
    designator: str = "24R"
    y0: float = -88.0      # threshold (front) on top face
    y1: float = 122.0      # far end
    hw0: float = 46.0      # half-width at threshold
    hw1: float = 29.0      # half-width at far end
    k: float = 0.9         # perspective compression (0 = linear)
    depth: float = 0.8     # engrave depth

    def y_of(self, d):
        d = np.clip(d, 0, 1)
        f = d * (1 + self.k) / (1 + self.k * d)
        return self.y0 + (self.y1 - self.y0) * f

    def hw_of_y(self, y):
        t = (y - self.y0) / (self.y1 - self.y0)
        return self.hw0 + (self.hw1 - self.hw0) * t

    def xy(self, u, d):
        y = self.y_of(d)
        return u * self.hw_of_y(y), y

    def scale_at(self, d):
        return self.hw_of_y(self.y_of(d)) / self.hw0

    # -- marking polygons in world XY (outer rings only, CCW) + holes
    def _quad(self, u0, u1, d0, d1, n=4):
        pts = []
        for i in range(n + 1):
            pts.append(self.xy(u0, d0 + (d1 - d0) * i / n))
        for i in range(n + 1):
            pts.append(self.xy(u1, d1 - (d1 - d0) * i / n))
        return pts

    def markings(self):
        """Return list of (outer_pts, [hole_pts...]) polygons in world XY."""
        polys = []
        lw = 1.5 / self.hw0  # edge line width in u at threshold (~1.5 mm)
        # edge lines (side stripes)
        polys.append((self._quad(-1.0, -1.0 + 2 * lw, 0.0, 1.0, n=24), []))
        polys.append((self._quad(1.0 - 2 * lw, 1.0, 0.0, 1.0, n=24), []))
        # threshold bar across the front
        polys.append((self._quad(-1.0, 1.0, 0.0, 0.012, n=1), []))
        # piano-key threshold bars: 6 per side
        nb, gap_c = 6, 0.10
        span = (1.0 - 2 * lw - 0.06) - gap_c
        bw = span / (nb * 2 - 1)
        for side in (-1, 1):
            for i in range(nb):
                ua = gap_c + i * 2 * bw
                ub = ua + bw
                u0, u1 = (ua, ub) if side > 0 else (-ub, -ua)
                polys.append((self._quad(u0, u1, 0.03, 0.135), []))
        # designator text
        polys += self._text(self.designator, d0=0.165, d1=0.245, uw=0.62)
        # centreline dashes
        d = 0.285
        while d < 0.985:
            dl = 0.040 * (1 - 0.35 * d)
            polys.append((self._quad(-0.035, 0.035, d, min(d + dl, 0.985)), []))
            d += dl + 0.030 * (1 - 0.35 * d)
        # touchdown-zone + aiming-point bars (pairs either side)
        tdz = [(0.34, 3, 0.012), (0.47, 1, 0.050), (0.60, 2, 0.012),
               (0.72, 2, 0.012), (0.84, 1, 0.012)]
        for d0, nbar, bwu in tdz:
            dl = 0.055 if nbar != 1 or bwu < 0.03 else 0.085
            for side in (-1, 1):
                for j in range(nbar):
                    if bwu > 0.03:      # aiming point: one fat bar
                        ua, ub = 0.22, 0.22 + 0.16
                    else:
                        ua = 0.28 + j * 0.10
                        ub = ua + 0.055
                    u0, u1 = (ua, ub) if side > 0 else (-ub, -ua)
                    polys.append((self._quad(u0, u1, d0, d0 + dl), []))
        return polys

    def _text(self, s, d0, d1, uw):
        fp = FontProperties(family="DejaVu Sans", weight="bold")
        tp = TextPath((0, 0), s, size=10, prop=fp)
        rings = [np.asarray(r) for r in tp.to_polygons(closed_only=True) if len(r) > 2]
        allp = np.vstack(rings)
        x0, x1 = allp[:, 0].min(), allp[:, 0].max()
        y0, y1 = allp[:, 1].min(), allp[:, 1].max()
        out = []
        mapped = []
        for r in rings:
            u = (-uw / 2) + (r[:, 0] - x0) / (x1 - x0) * uw
            d = d0 + (r[:, 1] - y0) / (y1 - y0) * (d1 - d0)
            mapped.append([self.xy(uu, dd) for uu, dd in zip(u, d)])
        # sort holes into outers (containment test)
        paths = [MplPath(np.array(m)) for m in mapped]
        is_hole = []
        for i, m in enumerate(mapped):
            inside = any(j != i and paths[j].contains_point(m[0]) for j in range(len(mapped)))
            is_hole.append(inside)
        for i, m in enumerate(mapped):
            if is_hole[i]:
                continue
            holes = [mapped[j] for j in range(len(mapped)) if is_hole[j] and paths[i].contains_point(mapped[j][0])]
            out.append((m, holes))
        return out

    def light_positions(self, n=13, offset=5.5):
        pts = []
        for i in range(n):
            d = i / (n - 1)
            y = self.y_of(d)
            hw = self.hw_of_y(y) + offset * self.scale_at(d)
            pts += [(-hw, y), (hw, y)]
        return pts


def _poly_face(outer, holes, z):
    ow = cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in outer], close=True)
    hws = [cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in h], close=True) for h in holes]
    return cq.Face.makeFromWires(ow, hws)


def runway_inlay(rw: Runway, spec: BaseSpec = BASE):
    """Solids of the engraved recesses (used to CUT the base and to RENDER the
    gold-epoxy fill)."""
    solids = []
    for outer, holes in rw.markings():
        f = _poly_face(outer, holes, spec.H - rw.depth)
        solids.append(cq.Solid.extrudeLinear(f, cq.Vector(0, 0, rw.depth)))
    return cq.Workplane().add(cq.Compound.makeCompound(solids))


def engrave(base: cq.Workplane, inlay: cq.Workplane) -> cq.Workplane:
    """Cut the recesses one at a time (one compound cut blows up OCC memory)."""
    for s in inlay.val().Solids():
        base = base.cut(cq.Workplane().add(s))
    return base


def runway_svg(rw: Runway, path: str, spec: BaseSpec = BASE, title=""):
    """1:1 engraving file for the diode laser. Origin of the drawing = top-face
    centre line at the threshold; a dashed outline shows the base top edge."""
    pad = 10
    x0, x1 = -spec.hw_top - pad, spec.hw_top + pad
    yA, yB = spec.y_front_top - pad, spec.y_back_top + pad
    W, H = x1 - x0, yB - yA

    def P(x, y):  # SVG y down; drawing so FRONT is at the bottom
        return f"{x - x0:.3f},{yB - y:.3f}"

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" '
           f'viewBox="0 0 {W:.3f} {H:.3f}">',
           f'<title>{title}</title>',
           '<!-- BLACK = engrave 0.8 mm deep, fill w/ gold epoxy or gilding wax. '
           'RED dashed = base top outline (do not cut). BLUE dots = 1.5 mm pilot holes for edge-light pins. -->']
    bx = [(-spec.hw_top, spec.y_front_top), (spec.hw_top, spec.y_front_top),
          (spec.hw_top, spec.y_back_top), (-spec.hw_top, spec.y_back_top)]
    out.append('<polygon points="' + " ".join(P(*p) for p in bx) +
               '" fill="none" stroke="red" stroke-width="0.2" stroke-dasharray="2,1"/>')
    for outer, holes in rw.markings():
        d = "M " + " L ".join(P(*p) for p in outer) + " Z"
        for h in holes:
            d += " M " + " L ".join(P(*p) for p in h) + " Z"
        out.append(f'<path d="{d}" fill="black" fill-rule="evenodd" stroke="none"/>')
    for x, y in rw.light_positions():
        out.append(f'<circle cx="{x - x0:.3f}" cy="{yB - y:.3f}" r="0.75" fill="blue"/>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out))


def edge_pins(rw: Runway, spec: BaseSpec = BASE, head_d=4.0):
    """#16 x 1/2" brass escutcheon pins: dome head proud of the surface."""
    out = []
    for x, y in rw.light_positions():
        head = cq.Workplane().sphere(head_d / 2).intersect(
            cq.Workplane().box(head_d, head_d, head_d / 2, centered=(True, True, False)))
        head = head.translate((0, 0, -0.6)).val().scale(1.0)
        shank = cq.Workplane().circle(0.82).extrude(-11).val()
        p = cq.Workplane().add(head).union(cq.Workplane().add(shank)).translate((x, y, spec.H))
        out.append(p.val())
    return cq.Workplane().add(cq.Compound.makeCompound(out))


# ---------------------------------------------------------------- nameplate
PLAQUE_W, PLAQUE_H, PLAQUE_T = 4.0 * IN, 2.0 * IN, 0.8


def plaque_outline(w=PLAQUE_W, h=PLAQUE_H, notch=5.0):
    """Clipped-and-notched trophy corners (like the reference photo)."""
    n = notch
    hw, hh = w / 2, h / 2
    pts = []
    for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
        cx, cy = sx * hw, sy * hh
        # inward step notch: corner -> along x -> step in -> along y
        a = (cx - sx * n, cy)
        b = (cx - sx * n, cy - sy * n * 0.45)
        c = (cx - sx * n * 0.45, cy - sy * n * 0.45)
        d = (cx - sx * n * 0.45, cy - sy * n)
        e = (cx, cy - sy * n)
        seq = [a, b, c, d, e] if sx * sy > 0 else [e, d, c, b, a]
        pts += seq
    # order counter-clockwise from top-right going left
    return pts


def plaque_solid(spec: BaseSpec = BASE):
    pts = plaque_outline()
    p = cq.Workplane("XY").polyline(pts).close().extrude(PLAQUE_T)
    o, xd, n = front_face_frame(spec)
    # rotate plate (XY, normal +Z) so that its normal = n
    ang = math.degrees(math.acos(n.z))  # tilt about X
    p = p.rotate((0, 0, 0), (1, 0, 0), ang)
    return p.translate(o.toTuple())


def plaque_dxf(path):
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    msp.add_lwpolyline(plaque_outline(), close=True)
    for x, y in [(-PLAQUE_W / 2 + 5.5, 0), (PLAQUE_W / 2 - 5.5, 0)]:
        msp.add_circle((x, y), 0.9)  # escutcheon pin holes (optional)
    doc.saveas(path)


def plaque_svg(path, name, line2, line3, line4):
    """Engraving artwork for a 2x4 in black-coated brass / gold-anodised Al
    blank (laser removes coating where FILLED)."""
    w, h = PLAQUE_W, PLAQUE_H
    pts = " ".join(f"{x + w/2:.2f},{h/2 - y:.2f}" for x, y in plaque_outline())
    inset = " ".join(f"{x*0.94 + w/2:.2f},{h/2 - y*0.88:.2f}" for x, y in plaque_outline())
    # simple pilot-wings emblem built from paths
    cx, cy = w / 2, 8.5
    wing = []
    for s in (-1, 1):
        for i in range(5):
            L = 15 - i * 2.4
            yy = cy - 2.4 + i * 1.25
            x0 = cx + s * 4.2
            x1 = cx + s * (4.2 + L)
            wing.append(f'<path d="M {x0:.2f},{yy:.2f} L {x1:.2f},{yy - 1.2 + i*0.25:.2f} '
                        f'L {x1 - s*1.2:.2f},{yy + 0.55:.2f} L {x0:.2f},{yy + 0.8:.2f} Z" fill="#000"/>')
    shield = (f'<path d="M {cx-3.6:.2f},{cy-4.2:.2f} L {cx+3.6:.2f},{cy-4.2:.2f} L {cx+3.6:.2f},{cy+0.6:.2f} '
              f'Q {cx+3.4:.2f},{cy+3.6:.2f} {cx:.2f},{cy+4.8:.2f} Q {cx-3.4:.2f},{cy+3.6:.2f} {cx-3.6:.2f},{cy+0.6:.2f} Z" '
              f'fill="none" stroke="#000" stroke-width="0.7"/>')
    t = []
    t.append(f'<text x="{cx}" y="22.5" font-family="DejaVu Serif" font-weight="bold" font-size="5.6" text-anchor="middle">{name}</text>')
    t.append(f'<text x="{cx}" y="29.5" font-family="DejaVu Serif" font-size="3.6" text-anchor="middle">{line2}</text>')
    t.append(f'<text x="{cx}" y="35.0" font-family="DejaVu Serif" font-size="3.6" text-anchor="middle">{line3}</text>')
    t.append(f'<text x="{cx}" y="40.8" font-family="DejaVu Serif" font-style="italic" font-size="3.3" text-anchor="middle">{line4}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="0 0 {w:.2f} {h:.2f}">\n'
           f'<!-- 2 x 4 in plaque blank. Filled black = laser-ablate. Edit the text, keep sizes. -->\n'
           f'<polygon points="{pts}" fill="none" stroke="red" stroke-width="0.2"/>\n'
           f'<polygon points="{inset}" fill="none" stroke="#000" stroke-width="0.5"/>\n'
           + "\n".join(wing) + "\n" + shield + "\n" + "\n".join(t) + "\n</svg>")
    with open(path, "w") as f:
        f.write(svg)


def bun_feet(spec: BaseSpec = BASE, d=19.0, h=4.0, inset=14.0):
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = (cq.Workplane().circle(d / 2).extrude(-h).edges("<Z").fillet(1.4)
                 .translate((sx * (spec.W / 2 - inset), sy * (spec.L / 2 - inset), 0)))
            out.append(f.val())
    return cq.Workplane().add(cq.Compound.makeCompound(out))


# ---------------------------------------------------------------- aircraft on final
def _revolve_profile(pts, axis_len_dir=(0, 1, 0)):
    """pts: list of (along, radius); revolved about Y."""
    prof = [(0, pts[0][0])] + [(r, a) for a, r in pts] + [(0, pts[-1][0])]
    w = cq.Workplane("XY").polyline(prof).close()
    return w.revolve(360, (0, 0, 0), (0, 1, 0))


def airliner(span=74.0):
    """Twin-jet airliner, nose = -Y. Printed in resin/PLA then gold finished.
    Rod socket: 2.5 mm hole in the belly at the CG (marked)."""
    s = span / 74.0
    L = 70 * s
    R = 3.9 * s
    prof = [(-L/2, 0.01), (-L/2 + 2.5*s, 1.9*s), (-L/2 + 6*s, 3.2*s), (-L/2 + 11*s, R),
            (L/2 - 20*s, R), (L/2 - 8*s, 2.6*s), (L/2, 1.0*s)]
    fus = _revolve_profile([(a, r) for a, r in prof])
    # wings: swept, 1.4 mm thick, slight dihedral
    sweep = 30
    root_c, tip_c = 15 * s, 4.5 * s
    half = span / 2
    def wing(side):
        x_tip = side * half
        y_le_root = -3 * s
        y_le_tip = y_le_root + half * math.tan(math.radians(sweep))
        pts = [(0, y_le_root), (x_tip, y_le_tip), (x_tip, y_le_tip + tip_c), (0, y_le_root + root_c)]
        w = cq.Workplane("XY").polyline(pts).close().extrude(1.4 * s).translate((0, 0, -R * 0.55))
        return w.rotate((0, 0, -R*0.55), (0, 1, 0), -side * 5)
    wings = wing(1).union(wing(-1))
    # engines
    eng = None
    for side in (-1, 1):
        e = (cq.Workplane("XZ").circle(2.1 * s).extrude(-10 * s)
             .translate((side * 11 * s, 0.5 * s, -R * 0.55 - 2.6 * s)))
        eng = e if eng is None else eng.union(e)
    # tail
    hs_half = 13 * s
    y0 = L/2 - 10*s
    hs = (cq.Workplane("XY").polyline([(0, y0), (hs_half, y0 + 7*s), (hs_half, y0 + 10.5*s), (0, y0 + 9*s)])
          .close().mirrorY().extrude(1.0 * s).translate((0, 0, 0.4 * s)))
    vf = (cq.Workplane("YZ").polyline([(y0 - 1*s, 0), (L/2 - 1*s, 13*s), (L/2 + 3*s, 13*s), (L/2, 0)])
          .close().extrude(0.6 * s, both=True))
    ac = fus.union(wings).union(eng).union(hs).union(vf)
    ac = ac.cut(cq.Workplane().circle(1.25).extrude(-8).translate((0, -2 * s, 0)).rotate((0,0,0),(1,0,0),0)
                .translate((0, 0, -R + 6)))
    return ac


def ga_single(span=78.0):
    """Low-wing single-engine GA aircraft (Bonanza-ish, generic), nose = -Y."""
    s = span / 78.0
    L = 58 * s
    prof = [(-L/2, 0.01), (-L/2 + 1.5*s, 3.4*s), (-L/2 + 6*s, 4.6*s), (-L/2 + 20*s, 4.8*s),
            (L/2 - 14*s, 3.2*s), (L/2, 0.9*s)]
    fus = _revolve_profile(prof)
    # canopy bump
    can = cq.Workplane("XY").sphere(4.6 * s).val().scale(1.0)
    canopy = (cq.Workplane().add(can).translate((0, -L/2 + 17*s, 2.2*s))
              .intersect(cq.Workplane().box(20*s, 20*s, 20*s).translate((0, -L/2 + 17*s, 12*s))))
    canopy = cq.Workplane().add(canopy.val()).union(
        cq.Workplane("XZ").ellipse(3.2*s, 3.6*s).extrude(-10*s).translate((0, -L/2 + 17*s, 2.6*s)))
    half = span / 2
    root_c, tip_c = 13 * s, 8 * s
    y_le = -L/2 + 13 * s
    wing_pts = [(0, y_le), (half, y_le + 2 * s), (half, y_le + 2 * s + tip_c), (0, y_le + root_c)]
    wing = cq.Workplane("XY").polyline(wing_pts).close().mirrorY().extrude(1.5 * s).translate((0, 0, -3.8 * s))
    y0 = L/2 - 9 * s
    hs = (cq.Workplane("XY").polyline([(0, y0), (12*s, y0 + 2*s), (12*s, y0 + 7*s), (0, y0 + 8*s)])
          .close().mirrorY().extrude(1.0 * s).translate((0, 0, 0)))
    vf = (cq.Workplane("YZ").polyline([(y0 - 3*s, 1*s), (L/2 - 2*s, 11*s), (L/2 + 1.5*s, 11*s), (L/2, 0)])
          .close().extrude(0.6 * s, both=True))
    spin = cq.Workplane("XZ").circle(1.6 * s).extrude(3 * s).translate((0, -L/2 + 0.5*s, 0))
    prop = cq.Workplane("XY").box(1.0*s, 0.8*s, 17*s).translate((0, -L/2 - 2.2*s, 0)).rotate((0, -L/2, 0), (0, 1, 0), 20)
    ac = fus.union(canopy).union(wing).union(hs).union(vf).union(spin).union(prop)
    ac = ac.cut(cq.Workplane().circle(1.25).extrude(8).translate((0, -2 * s, -4.8 * s - 2)))
    return ac


def pose_aircraft(ac: cq.Workplane, pos, pitch=4.0, roll=-8.0, yaw=8.0):
    ac = ac.rotate((0, 0, 0), (1, 0, 0), pitch)    # + nose up (nose is -Y)
    ac = ac.rotate((0, 0, 0), (0, 1, 0), roll)
    ac = ac.rotate((0, 0, 0), (0, 0, 1), yaw)
    return ac.translate(pos)


def display_rod(p0, p1, bulge=(0, 0, 0), d=2.38, n=24):
    """Bent 3/32 in brass rod from base socket p0 up to aircraft belly p1
    (quadratic Bezier for a smooth hand-bent arc)."""
    p0, p1, c = np.array(p0, float), np.array(p1, float), np.array(bulge, float)
    mid = (p0 + p1) / 2 + c
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * mid + t ** 2 * p1))
    path = cq.Workplane().spline([cq.Vector(*p) for p in pts], includeCurrent=False)
    tan0 = cq.Vector(*(np.array(pts[1]) - np.array(pts[0])))
    plane = cq.Plane(origin=pts[0], xDir=tan0.cross(cq.Vector(1, 0, 0)) if abs(tan0.normalized().x) < 0.9 else cq.Vector(0, 1, 0), normal=tan0)
    rod = cq.Workplane(plane).circle(d / 2).sweep(path)
    length = sum(np.linalg.norm(np.array(pts[i + 1]) - np.array(pts[i])) for i in range(n))
    return rod, length


# ---------------------------------------------------------------- gears
def _inv(a):
    return math.tan(a) - a


def involute_tooth_profile(z, m, alpha=20.0, backlash=0.15, n_flank=10, addendum=1.0, dedendum=1.25):
    """One tooth + following root gap as (r, theta) list for a spur gear of z
    teeth (z may be non-integer for Tredgold virtual gears). Tooth centred on theta=0."""
    a = math.radians(alpha)
    rp = z * m / 2
    rb = rp * math.cos(a)
    ra = rp + addendum * m
    rf = rp - dedendum * m
    psi = math.pi / (2 * z) - backlash / (2 * rp) / 2
    def th(r):
        ar = math.acos(min(1.0, rb / r))
        return psi + _inv(a) - _inv(ar)
    r_start = max(rb, rf)
    rs = [r_start + (ra - r_start) * (i / n_flank) ** 1.3 for i in range(n_flank + 1)]
    left = [(r, -th(r)) for r in rs]            # rising flank (negative side)
    right = [(r, th(r)) for r in reversed(rs)]   # falling flank
    pitch = 2 * math.pi / z
    prof = []
    if rf < rb:
        prof.append((rf, -th(rb)))
    prof += left
    # tip
    prof.append((ra, 0.0))
    prof += right
    if rf < rb:
        prof.append((rf, th(rb)))
    # root land toward next tooth
    prof.append((rf, pitch / 2))
    prof.insert(0, (rf, -pitch / 2))
    return prof


def spur_gear_outline(z, m, **kw):
    """Closed XY polygon (list of points) for a spur gear, for DXF/laser."""
    prof = involute_tooth_profile(z, m, **kw)
    pts = []
    for i in range(z):
        c = 2 * math.pi * i / z
        for r, t in prof[1:]:
            pts.append((r * math.cos(c + t), r * math.sin(c + t)))
    return pts


def _faces_to_solid(verts, tris):
    faces = []
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        if np.linalg.norm(np.cross(np.subtract(pb, pa), np.subtract(pc, pa))) < 1e-9:
            continue
        w = cq.Wire.makePolygon([cq.Vector(*pa), cq.Vector(*pb), cq.Vector(*pc)], close=True)
        faces.append(cq.Face.makeFromWires(w))
    sh = cq.Shell.makeShell(faces)
    so = cq.Solid.makeSolid(sh)
    so = so.fix()
    return so


def bevel_gear(z, z_mate, m, face_w, bore_d=8.0, hub_d=None, hub_len=0.0, alpha=20.0,
               backlash=0.15, flat=True, hub_to=None, d_flat=None, setscrew=False):
    """Straight bevel gear, Tredgold back-cone approximation.

    Pitch-cone apex at the origin, gear axis = +Z, teeth point TOWARD the apex
    (i.e. the gear sits at +Z and its back face looks +Z). Shaft angle 90 deg.
    Returns (solid, info dict).
    """
    delta = math.atan2(z, z_mate)          # pitch cone half-angle
    rp = z * m / 2
    A = rp / math.sin(delta)               # cone distance
    zp = A * math.cos(delta)
    rv = rp / math.cos(delta)
    zv = z / math.cos(delta)
    prof = involute_tooth_profile(zv, m, alpha=alpha, backlash=backlash, n_flank=8)
    # one tooth in virtual polar -> 3D on back cone
    outer = []
    for i in range(z):
        c = 2 * math.pi * i / z
        for rho, phi in prof[1:]:
            th = c + phi / math.cos(delta)
            r = rho * math.cos(delta)
            zz = zp + rv * math.sin(delta) - rho * math.sin(delta)
            outer.append((r * math.cos(th), r * math.sin(th), zz))
    k = (A - face_w) / A
    inner = [(x * k, y * k, zz * k) for x, y, zz in outer]
    n = len(outer)
    verts = outer + inner
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [(i, j, n + j), (i, n + j, n + i)]
    # caps: fan to axis points (back cone apex outside; front)
    c_out = len(verts); verts.append((0, 0, zp + rv * math.sin(delta) - rv * math.sin(delta) * 0.0 + 0))
    # use a point on axis at the pitch-plane height of the outer root circle (cap is a shallow cone)
    rf_out = (rv - 1.25 * m) * math.cos(delta)
    verts[c_out] = (0, 0, zp + rv * math.sin(delta) - (rv - 1.25 * m) * math.sin(delta))
    c_in = len(verts); verts.append((0, 0, verts[c_out][2] * k))
    for i in range(n):
        j = (i + 1) % n
        tris.append((c_out, j, i))
        tris.append((c_in, n + i, n + j))
    tooth = _faces_to_solid(verts, tris)
    g = cq.Workplane().add(tooth)
    if flat:
        # flat back face + body: fill under the teeth from front-inner to back
        z_back = verts[c_out][2] + 1.5
        z_front = verts[c_in][2]
        rr = (rv - 1.25 * m) * math.cos(delta)
        body = (cq.Workplane().circle(rr).workplane(offset=0).circle(rr).extrude(1)  # placeholder
                )
        body = cq.Workplane("XY").workplane(offset=z_front).circle(rr * k * 0.98).workplane(offset=z_back - z_front).circle(rr).loft()
        g = g.union(body)
        g = g.cut(cq.Workplane("XY").workplane(offset=z_back).circle(rr + 20).extrude(30))
    flat_back = g.val().BoundingBox().zmax
    if hub_d and (hub_len > 0 or hub_to):
        if hub_to:
            hub_len = hub_to - flat_back
        g = g.union(cq.Workplane("XY").workplane(offset=flat_back - 0.5).circle(hub_d / 2).extrude(hub_len + 0.5))
    zmin = g.val().BoundingBox().zmin
    zmax = g.val().BoundingBox().zmax
    g = g.cut(cq.Workplane("XY").workplane(offset=zmin - 1).circle(bore_d / 2).extrude(zmax - zmin + 2))
    if d_flat:   # put back a chord so the bore is a 'D' matching a filed shaft flat
        chord = (cq.Workplane("XY").workplane(offset=zmin - 1).circle(bore_d / 2).extrude(zmax - zmin + 2)
                 .intersect(cq.Workplane("XY").center(bore_d / 2 + d_flat, 0).rect(bore_d, bore_d * 2)
                            .extrude(zmax - zmin + 2).translate((0, 0, zmin - 1))))
        g = g.union(chord)
    if setscrew and hub_d:
        zc = (flat_back + zmax) / 2
        g = g.cut(cq.Workplane("YZ").circle(2.0).extrude(hub_d).translate((0, 0, zc)))  # M3 heat-set insert
    info = dict(delta=math.degrees(delta), rp=rp, A=A, zp=zp, back_z=zmax, front_z=zmin,
                flat_back=flat_back, tip_r=(rv + m) * math.cos(delta))
    return g, info


def cylY(r, y0, y1):
    return cq.Workplane("XY").circle(r).extrude(y1 - y0).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, y0, 0))


def cylX(r, x0, x1):
    return cq.Workplane("XY").circle(r).extrude(x1 - x0).rotate((0, 0, 0), (0, 1, 0), 90).translate((x0, 0, 0))


# ---------------------------------------------------------------- hardware models (visual)
def spinner(d=38.1, h=29.0):
    """Solid brass mushroom knob, 8-32 tapped (bought part). Axis +Z."""
    R = d / 2
    prof = [(0, 0), (R, 0), (R, 3)] + [(R * math.cos(t), 3 + (h - 3) * math.sin(t))
                                       for t in [math.pi / 2 * i / 12 for i in range(1, 12)]] + [(0, h)]
    k = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return k   # axis +Z (revolved about sketch Y = world Z)


def shaft(L, d=8.0):
    return cq.Workplane("XY").circle(d / 2).extrude(L)


def collar():
    return cq.Workplane("XY").circle(8).circle(4).extrude(8)


def button_bolt(L, d=4.0, head_d=7.6, head_h=2.2):
    return (cq.Workplane("XY").circle(d / 2).extrude(-L)
            .union(cq.Workplane("XY").sphere(head_d / 2).intersect(
                cq.Workplane("XY").box(head_d, head_d, head_h, centered=(True, True, False)))))


def acorn_nut(d=4.0, s=7.0, h=7.0):
    hexn = cq.Workplane("XY").polygon(6, s / math.cos(math.radians(30))).extrude(h * 0.55)
    dome = cq.Workplane("XY").sphere(s / 2).translate((0, 0, h * 0.55)).intersect(
        cq.Workplane("XY").box(s * 2, s * 2, s, centered=(True, True, False)).translate((0, 0, h * 0.55)))
    return hexn.union(dome)


HANDLE_PROFILE = [(3.3, 0), (6.5, 0), (8.0, 3), (8.6, 12), (9.0, 26), (8.3, 38), (7.2, 42), (5.5, 44)]
HANDLE_L, HANDLE_D = 44.0, 18.0


def handle():
    """Turned walnut crank handle (or print in wood-fill PLA). Axis +Z."""
    prof = HANDLE_PROFILE + [(3.3, HANDLE_L)]
    return cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))


def to_axis(wp, axis):
    """part built along +Z -> along given world axis ('+X','-Y','+Y')."""
    if axis == "+X":
        return wp.rotate((0, 0, 0), (0, 1, 0), 90)
    if axis == "-X":
        return wp.rotate((0, 0, 0), (0, 1, 0), -90)
    if axis == "+Y":
        return wp.rotate((0, 0, 0), (1, 0, 0), -90)
    if axis == "-Y":
        return wp.rotate((0, 0, 0), (1, 0, 0), 90)
    return wp


# ---------------------------------------------------------------- export helpers
def d_profile(wp: cq.Workplane, d=8.1, flat=3.55):
    """2D 'D' hole (round bore with one flat 'flat' mm from centre) on a workplane."""
    a = math.acos(flat / (d / 2))
    pts = []
    for i in range(41):
        t = a + (2 * math.pi - 2 * a) * i / 40
        pts.append((d / 2 * math.cos(t), d / 2 * math.sin(t)))
    return wp.polyline(pts).close()


def ring(od, id_, w):
    return cq.Workplane("XY").circle(od / 2).circle(id_ / 2).extrude(w)


def bearing_608():
    b = (cq.Workplane("XY").circle(11).circle(9.0).extrude(7)
         .union(cq.Workplane("XY").circle(6.1).circle(4).extrude(7))
         .union(cq.Workplane("XY").circle(9.0).circle(6.1).extrude(5.6).translate((0, 0, 0.7))))
    return b


def ensure(*dirs):
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def export_part(wp, name, stl_dir=None, step_dir=None, tol=0.02, ang=0.15):
    shape = wp.val() if isinstance(wp, cq.Workplane) else wp
    if isinstance(wp, cq.Workplane) and len(wp.vals()) > 1:
        shape = cq.Compound.makeCompound(wp.vals())
    if stl_dir:
        cq.exporters.export(cq.Workplane().add(shape), os.path.join(stl_dir, name + ".stl"),
                            tolerance=tol, angularTolerance=ang)
    if step_dir:
        cq.exporters.export(cq.Workplane().add(shape), os.path.join(step_dir, name + ".step"))
    return shape


def dxf_from_profile(wp: cq.Workplane, path: str, thickness_note=""):
    """Section the flat part at mid-thickness and write a 1:1 DXF (mm)."""
    bb = wp.val().BoundingBox()
    zc = (bb.zmin + bb.zmax) / 2
    sec = wp.section(zc)
    cq.exporters.export(sec.translate((0, 0, -zc)), path, cq.exporters.ExportTypes.DXF)


# ---------------------------------------------------------------- colours (renders)
COL = {
    "walnut": (0.36, 0.22, 0.13),
    "walnut_lt": (0.50, 0.31, 0.18),
    "brass": (0.80, 0.63, 0.32),
    "brass_dk": (0.66, 0.50, 0.24),
    "gold": (0.86, 0.70, 0.36),
    "black": (0.10, 0.10, 0.11),
    "steel": (0.62, 0.64, 0.66),
}


# ---------------------------------------------------------------- shop templates
def svg_doc(w, h, body, note=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" '
            f'viewBox="0 0 {w:.3f} {h:.3f}">\n<!-- {note} -->\n{body}\n</svg>\n')


def svg_poly(pts, tx, ty, stroke="black", sw=0.3, fill="none", close=True, extra=""):
    d = "M " + " L ".join(f"{tx(x):.3f},{ty(y):.3f}" for x, y in pts) + (" Z" if close else "")
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def svg_text(x, y, s, size=3.5, anchor="start", color="black"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="DejaVu Sans" font-size="{size}" '
            f'text-anchor="{anchor}" fill="{color}">{s}</text>')


def svg_scale_bar(x, y, L=50):
    return (f'<rect x="{x}" y="{y}" width="{L}" height="2" fill="black"/>'
            + svg_text(x, y - 1.5, f"{L} mm check bar - print at 100 %", 3))
