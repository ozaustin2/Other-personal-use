#!/usr/bin/env python3
"""
Flat parchment blank for a pre-formed tray liner (Concept C).

Writes an SVG (1:1, mm) and an R12 DXF (layers CUT / VALLEY / MOUNTAIN /
NOTES) for a tray size. Tray numbers mirror cad/tray_params.scad; pass
measured values on the command line once you have them, e.g.

    python3 make_blank.py --size small --inside-top-w 189.2 --inside-top-l 347.9 \
        --depth 18.4 --draft 4 --floor-fillet 3.5

Fold language (viewed from the FOOD side, the side that faces up):
  VALLEY   (blue dashed)   folds up toward you      -> floor/wall creases, corner edges
  MOUNTAIN (red dash-dot)  folds away from you      -> corner gusset diagonals
  CUT      (black solid)   outline only. There are NO cuts inside the wet zone,
           so the liner has no seams that liquid can get under.
"""
import argparse, math, os

INCH = 25.4
SIZES = {  # outside W, L, H (Harvest Right nominal)
    "small": (7.75, 14.0, 0.75), "medium": (7.5, 18.0, 0.75),
    "large": (9.0, 20.5, 0.75), "xlarge": (10.9, 29.5, 0.75)}

ap = argparse.ArgumentParser()
ap.add_argument("--size", default="small", choices=SIZES)
ap.add_argument("--sheet-t", type=float, default=0.8)
ap.add_argument("--rim-overhang", type=float, default=4.0)
ap.add_argument("--draft", type=float, default=5.0)
ap.add_argument("--floor-fillet", type=float, default=4.0)
ap.add_argument("--inside-top-w", type=float, default=0)
ap.add_argument("--inside-top-l", type=float, default=0)
ap.add_argument("--depth", type=float, default=0, help="inside depth")
ap.add_argument("--below-rim", type=float, default=1.5, help="liner top this far below the wall top")
ap.add_argument("--tip-relief", type=float, default=0.35, help="corner tip trim, fraction of flap height")
ap.add_argument("--corner", default="gusset", choices=["gusset", "fan"])
ap.add_argument("--out", default=None)
a = ap.parse_args()

W_out, L_out, H_out = (v*INCH for v in SIZES[a.size])
H_in = a.depth or (H_out - a.sheet_t)
ta = math.tan(math.radians(a.draft)); al = math.radians(a.draft)
W_top = a.inside_top_w or (W_out - 2*a.rim_overhang)
L_top = a.inside_top_l or (L_out - 2*a.rim_overhang)
W_ref, L_ref = W_top - 2*H_in*ta, L_top - 2*H_in*ta
Rf = a.floor_fillet

# developed geometry of the floor-to-wall bend (paper follows the fillet)
u0 = -Rf*(1 - math.sin(al))/math.cos(al)          # fillet centre, from wall line
arc = Rf*(math.pi/2 - al)                          # fillet arc length
z_t = Rf*(1 - math.sin(al))                        # wall tangent height
H_liner = H_in - a.below_rim
slant = (H_liner - z_t)/math.cos(al)
Wf = 2*(W_ref/2 + u0 + arc/2)                      # crease rectangle (mid-arc)
Lf = 2*(L_ref/2 + u0 + arc/2)
h = arc/2 + slant                                  # wall flap height from crease
BW, BL = Wf + 2*h, Lf + 2*h

# ---------------------------------------------------------------- geometry
cut, valley, mountain, notes = [], [], [], []
x0, y0 = -BW/2, -BL/2
r = a.tip_relief*h
# outline with 45-degree tip reliefs at the four outer corners
pts = [(x0 + r, y0), (x0 + BW - r, y0), (x0 + BW, y0 + r), (x0 + BW, y0 + BL - r),
       (x0 + BW - r, y0 + BL), (x0 + r, y0 + BL), (x0, y0 + BL - r), (x0, y0 + r)]
for i in range(len(pts)):
    cut.append((pts[i], pts[(i + 1) % len(pts)]))
fx, fy = Wf/2, Lf/2
# floor creases (full length between corner squares)
valley += [((-fx, -fy), (fx, -fy)), ((-fx, fy), (fx, fy)),
           ((-fx, -fy), (-fx, fy)), ((fx, -fy), (fx, fy))]
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx*fx, sy*fy                 # floor corner
        ox, oy = sx*(fx + h), sy*(fy + h)     # outer corner of the corner square
        # corner-square edges against the wall flaps = vertical box edges
        valley += [((cx, cy), (ox, cy)), ((cx, cy), (cx, oy))]
        if a.corner == "gusset":
            # diagonal ends where the tip relief cut starts
            d = h - r/2
            mountain.append(((cx, cy), (cx + sx*d, cy + sy*d)))
        else:  # fan: alternating pleats for round tray corners (experimental)
            for k, ang in enumerate((18, 36, 54, 72)):
                t = math.radians(ang)
                L = min(h/math.cos(t), h/math.sin(t), (2*h - r)/(math.cos(t) + math.sin(t))) * 0.97
                seg = ((cx, cy), (cx + sx*L*math.cos(t), cy + sy*L*math.sin(t)))
                (mountain if k % 2 == 0 else valley).append(seg)

# --------------------------------------------------------------- outputs
base = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             f"liner_blank_{a.size}_{a.corner}")
pad = 12
VW, VH = BW + 2*pad, BL + 2*pad + 26

def X(p): return p[0] + VW/2
def Y(p): return pad + 20 + BL/2 - p[1]   # SVG y down; title band at top

def svg_lines(segs, style):
    return "\n".join(f'<line x1="{X(p):.3f}" y1="{Y(p):.3f}" x2="{X(q):.3f}" y2="{Y(q):.3f}" {style}/>'
                     for p, q in segs)

title = (f"Liner blank - {a.size.upper()} tray - {BW:.1f} x {BL:.1f} mm "
         f"({BW/INCH:.2f} x {BL/INCH:.2f} in) - PRINT AT 100% / ACTUAL SIZE")
sub = (f"floor creases {Wf:.1f} x {Lf:.1f} mm, wall flap {h:.1f} mm, draft {a.draft} deg, "
       f"floor fillet R{Rf}, corner = {a.corner}. NOMINAL DIMS - verify on a real tray.")
legend_y = VH - 6
svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{VW:.2f}mm" height="{VH:.2f}mm" viewBox="0 0 {VW:.2f} {VH:.2f}">
<rect x="0" y="0" width="{VW:.2f}" height="{VH:.2f}" fill="white"/>
<text x="{pad}" y="7" font-family="Arial" font-size="4.2" font-weight="bold">{title}</text>
<text x="{pad}" y="12.5" font-family="Arial" font-size="3">{sub}</text>
{svg_lines(cut, 'stroke="black" stroke-width="0.35"')}
{svg_lines(valley, 'stroke="#1f5fbf" stroke-width="0.35" stroke-dasharray="3 2"')}
{svg_lines(mountain, 'stroke="#c0282d" stroke-width="0.35" stroke-dasharray="5 1.5 1 1.5"')}
<line x1="{X((-6,0)):.2f}" y1="{Y((0,0)):.2f}" x2="{X((6,0)):.2f}" y2="{Y((0,0)):.2f}" stroke="#888" stroke-width="0.25"/>
<line x1="{X((0,-6)):.2f}" y1="{Y((0,-6)):.2f}" x2="{X((0,6)):.2f}" y2="{Y((0,6)):.2f}" stroke="#888" stroke-width="0.25"/>
<text x="{X((0,-14)):.2f}" y="{Y((0,-14)):.2f}" font-family="Arial" font-size="3.5" text-anchor="middle" fill="#888">FLOOR (food side up)</text>
<rect x="{X((-50,0)):.2f}" y="{Y((0,60)):.2f}" width="100" height="10" fill="none" stroke="#888" stroke-width="0.25"/>
<text x="{X((0,0)):.2f}" y="{Y((0,53)):.2f}" font-family="Arial" font-size="3" text-anchor="middle" fill="#888">100 mm scale check - measure after printing</text>
<text x="{pad}" y="{legend_y:.2f}" font-family="Arial" font-size="3">
<tspan>CUT: black solid (outline only, no cuts in the wet zone)   </tspan><tspan fill="#1f5fbf">VALLEY: blue dashed (fold up toward you)   </tspan><tspan fill="#c0282d">MOUNTAIN: red dash-dot (fold away)</tspan></text>
</svg>
'''
open(base + ".svg", "w").write(svg)

# minimal AutoCAD R12 DXF, mm, origin at blank centre
def dxf_line(layer, p, q):
    return ("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n30\n0.0\n11\n%.4f\n21\n%.4f\n31\n0.0\n"
            % (layer, p[0], p[1], q[0], q[1]))
layers = [("CUT", 7), ("VALLEY", 5), ("MOUNTAIN", 1)]
d = ["0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n",
     "0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n%d\n" % len(layers)]
for n, col in layers:
    d.append("0\nLAYER\n2\n%s\n70\n0\n62\n%d\n6\nCONTINUOUS\n" % (n, col))
d.append("0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n")
for layer, segs in (("CUT", cut), ("VALLEY", valley), ("MOUNTAIN", mountain)):
    d += [dxf_line(layer, p, q) for p, q in segs]
d.append("0\nENDSEC\n0\nEOF\n")
open(base + ".dxf", "w").write("".join(d))

print(f"{a.size}/{a.corner}: blank {BW:.1f} x {BL:.1f} mm ({BW/INCH:.2f} x {BL/INCH:.2f} in); "
      f"floor creases {Wf:.1f} x {Lf:.1f}; flap {h:.2f} mm -> {base}.svg/.dxf")
