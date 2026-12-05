// =====================================================================
//  FREEZE-DRYER TRAY LINER TOOLS  -  shared tray parameters
//  All units mm. Every other file includes this one.
//
//  To switch tray size: change tray_size (or pass -D tray_size="large").
//  Values marked  [ASSUMED]  are placeholders until measured on a real
//  tray (see MEASUREMENTS_NEEDED in the README). Values marked [MEASURE]
//  override the assumption as soon as you set them > 0.
// =====================================================================

inch = 25.4;

// ---------------- TRAY SELECTION -------------------------------------
tray_size = "small";             // "small" | "medium" | "large" | "xlarge"

// Harvest Right nominal OUTSIDE dims  [W, L, H]  (from the brief)
SIZES = [
  ["small",   7.75*inch, 14.0*inch, 0.75*inch],
  ["medium",  7.50*inch, 18.0*inch, 0.75*inch],
  ["large",   9.00*inch, 20.5*inch, 0.75*inch],
  ["xlarge", 10.90*inch, 29.5*inch, 0.75*inch]
];
_idx = tray_size=="small" ? 0 : tray_size=="medium" ? 1 :
       tray_size=="large" ? 2 : 3;
tray_W_out = SIZES[_idx][1];
tray_L_out = SIZES[_idx][2];
tray_H_out = SIZES[_idx][3];

// ---------------- TRAY GEOMETRY (measure these!) ---------------------
sheet_t        = 0.8;    // [ASSUMED] stainless sheet thickness
rim_overhang   = 4.0;    // [ASSUMED] outside of rolled rim -> inside face of wall, per side
draft_deg      = 5.0;    // [ASSUMED] wall draft from vertical
floor_fillet_r = 4.0;    // [ASSUMED] INSIDE radius of the floor-to-wall bend
plan_corner_r  = 15.0;   // [ASSUMED] INSIDE plan-view corner radius measured AT THE FLOOR

meas_inside_top_W = 0;   // [MEASURE] inside width  at the top of the wall (just below rim curl)
meas_inside_top_L = 0;   // [MEASURE] inside length at the top of the wall
meas_inside_H     = 0;   // [MEASURE] inside depth, floor to top of wall (straightedge across rim)

// Nesting: put one EMPTY tray inside another and measure the vertical
// gap between the upper tray's outside floor and the lower tray's inside
// floor (feeler gauges / caliper depth rod through a corner).
meas_nest_floor_gap = 0; // [MEASURE] 0 = assume walls touch (computed below)

// ---------------- PAPER & CLEARANCE ----------------------------------
paper_t      = 0.05;     // parchment thickness
clearance    = 0.45;     // tool-to-tray design gap (0.3 - 0.6 per brief)
liner_stack  = 1;        // sheets formed at once (Concept C batch forming)
// clearance actually used: grows automatically for a stack of liners
c_eff = max(clearance, liner_stack*paper_t + 0.25);

// ---------------- PRINTER -------------------------------------------
bed_x      = 256;
bed_y      = 256;
bed_margin = 8;          // keep parts this far inside the bed edge (brim/skirt)
joint_tol  = 0.15;       // per-side gap in dovetail joints

// ---------------- RELEASE FEATURES ----------------------------------
groove_w     = 1.2;      // air-vent grooves on paper-contact faces
groove_d     = 0.5;
groove_pitch = 12;       // 0 disables grooves

// ---------------- DERIVED (don't edit) ------------------------------
ta   = tan(draft_deg);
H_in = meas_inside_H > 0 ? meas_inside_H : tray_H_out - sheet_t;
W_top_in = meas_inside_top_W > 0 ? meas_inside_top_W : tray_W_out - 2*rim_overhang;
L_top_in = meas_inside_top_L > 0 ? meas_inside_top_L : tray_L_out - 2*rim_overhang;
// "Reference rectangle": inside of tray at floor level, sharp virtual corner
// where the drafted wall line meets the floor plane.
W_ref = W_top_in - 2*H_in*ta;
L_ref = L_top_in - 2*H_in*ta;
Rp    = plan_corner_r;
Rf    = floor_fillet_r;
// Natural nesting gap if the walls (not the rims) stop the stack
nest_gap_calc = (sheet_t/cos(draft_deg)) / ta;
nest_gap = meas_nest_floor_gap > 0 ? meas_nest_floor_gap : nest_gap_calc;

echo(str("TRAY ", tray_size, ": inside top ", W_top_in, " x ", L_top_in,
         ", floor ref ", W_ref, " x ", L_ref, ", depth ", H_in,
         ", clearance used ", c_eff, ", nest gap ", nest_gap));
