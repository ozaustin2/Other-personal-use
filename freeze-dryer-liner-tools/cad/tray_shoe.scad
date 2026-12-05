// =====================================================================
//  CONCEPT B :  TRAY SHOE  (runner-up)
//  A thin perimeter ring that push-fits onto the outside floor bend of an
//  EMPTY tray. Set that tray into a lined tray: the ring presses the paper
//  into the lower tray's floor fillet and plan corners, the tray's own
//  weight (plus your hands, or a stack) supplies the force.
//
//  WHY A RING UNDER THE FLOOR (and not clips up the walls):
//  identical drafted trays nest wall-to-wall. Anything added to the OUTSIDE
//  of the wall lifts the upper tray by  thickness / tan(draft)  (2 mm of
//  clip at 5 deg = 23 mm of lift = no nesting). The only free space is the
//  floor gap left by nesting (~9 mm if the walls stop the stack) plus the
//  crescent between the upper tray's outer bend (R+t) and the lower tray's
//  inner bend (R). The ring lives exactly there, and grips by hoop tension
//  on the convex bend (taper/press fit), so no part of it rides up the wall.
//
//  Export:  openscad -D part="piece" -D pi=0 -D pj=0 -o s.stl tray_shoe.scad
// =====================================================================
include <lib.scad>

part       = "assembly";  // "assembly" | "piece" | "preview" | "profile"
shoe_style = "ring";      // "ring" (closed, grips) | "corners" (4 loose corner shoes for a quick test)
pi = 0;  pj = 0;

// ---------------- SHOE PARAMETERS -----------------------------------
band_b       = min(12, Rp - 1);   // width under the upper tray's floor
ring_extra   = 0.3;   // ring is this much taller than the nest gap, so the RING
                      // bottoms out on the paper before the walls bind
grip_interf  = 0.15;  // radial interference on the tray bend (press fit)
corner_leg   = 35;    // straight leg length for shoe_style = "corners"
min_feature  = 1.2;   // slivers thinner than this are removed

c = clearance;
T = nest_gap + ring_extra;               // ring thickness under the upper floor
z_upper_floor = c + T;                   // upper tray outside floor, lower-tray frame
echo(str("SHOE ring thickness under floor T = ", T));
assert(T >= 2, "Nest gap too small for a 2 mm ring: the shoe would lift the tray. Measure meas_nest_floor_gap.");

// ---------------- PROFILE --------------------------------------------
// upper (empty) tray metal + interior, placed where the ring holds it
module upper_tray2d() {
  translate([0, z_upper_floor + sheet_t]) offset(delta = sheet_t - grip_interf) cavity2d(40);
}
module ring2d() {
  offset(r = min_feature/2) offset(delta = -min_feature/2)
  intersection() {
    difference() { tool_env2d(c, 40); upper_tray2d(); }
    translate([-band_b, -1]) square([BIG, z_upper_floor + Rf + sheet_t + 3]);
  }
}

// ---------------- BODY -----------------------------------------------
FW = W_ref + 2*(T + Rf)*ta + 2;
FL = L_ref + 2*(T + Rf)*ta + 2;
nx = shoe_style == "ring" ? ceil(FW / (bed_x - 2*bed_margin)) : 1;
ny = shoe_style == "ring" ? ceil(FL / (bed_y - 2*bed_margin)) : 1;
echo(str("SHOE split ", nx, " x ", ny));

module ring_full() {
  difference() {
    psweep() ring2d();
    groove_cuts() intersection() {
      skin2d(groove_d) tool_env2d(c, 40);
      translate([-band_b - 1, -1]) square([BIG, z_upper_floor]);
    }
  }
}

// ---------------- JOINTS ---------------------------------------------
neck = 4; tip = 6.5; tlen = 3.5;
u_mid = -(band_b + Rf)/2 - 0.5;           // tongue centre inside the band
tongue_h = T - 0.3;
module tongues(i, j, tol = 0, extra_h = 0) {
  if (j > 0) { ys = split_y(ny, FL, j);
    for (s = [-1, 1]) { x = s*(W_ref/2 + u_mid);
      if (x > (i == 0 ? -1e3 : split_x(nx, FW, i)) && x < (i == nx - 1 ? 1e3 : split_x(nx, FW, i + 1)))
        translate([x, ys, c - extra_h]) rotate([0, 0, 180])
          linear_extrude(tongue_h + 2*extra_h) dovetail2d(neck, tip, tlen, tol); } }
  if (i > 0) { xs = split_x(nx, FW, i);
    for (s = [-1, 1]) { y = s*(L_ref/2 + u_mid);
      if (y > (j == 0 ? -1e3 : split_y(ny, FL, j)) && y < (j == ny - 1 ? 1e3 : split_y(ny, FL, j + 1)))
        translate([xs, y, c - extra_h]) rotate([0, 0, 90])
          linear_extrude(tongue_h + 2*extra_h) dovetail2d(neck, tip, tlen, tol); } }
}
module piece(i, j) {
  difference() {
    union() { intersection() { ring_full(); cell_box(nx, ny, FW, FL, i, j); } tongues(i, j); }
    if (j < ny - 1) tongues(i, j + 1, joint_tol, 1);
    if (i < nx - 1) tongues(i + 1, j, joint_tol, 1);
  }
}
module corner_shoe(k) {   // k = 0..3, loose corner shoe for quick tests
  sx = (k == 0 || k == 3) ? 1 : -1;  sy = k < 2 ? 1 : -1;
  intersection() {
    ring_full();
    translate([sx > 0 ? W_ref/2 - Rp - corner_leg : -1000,
               sy > 0 ? L_ref/2 - Rp - corner_leg : -1000, -1])
      cube([1000 - (W_ref/2 - Rp - corner_leg), 1000 - (L_ref/2 - Rp - corner_leg), 60]);
  }
}

// ---------------- OUTPUT ---------------------------------------------
module tray_ghost(dz = 0) {
  translate([0, 0, dz]) {
    psweep() intersection() {
      difference() { offset(delta = sheet_t) cavity2d(H_in); cavity2d(H_in + 1); }
      translate([-(Rp - 0.5), -sheet_t]) square([BIG, H_in + sheet_t]);
    }
    translate([0, 0, -sheet_t]) linear_extrude(sheet_t) rr2d(W_ref - 2*(Rp - 1), L_ref - 2*(Rp - 1), 1);
  }
}

if (part == "profile") {          // 2D section for checking the fit
  color("dimgray") linear_extrude(2) difference() { offset(delta = sheet_t) cavity2d(H_in); cavity2d(H_in + 1); }
  color("gray") linear_extrude(2) difference() { translate([0, z_upper_floor + sheet_t]) offset(delta = sheet_t) cavity2d(40); translate([0, z_upper_floor + sheet_t]) cavity2d(41); }
  color("orange") linear_extrude(1) ring2d();
} else if (part == "piece") {
  translate([0, 0, -c])
    if (shoe_style == "ring") piece(pi, pj); else corner_shoe(pi);
} else if (part == "preview") {
  color("silver") tray_ghost();
  color("orange") ring_full();
  %tray_ghost(z_upper_floor + sheet_t);
} else {
  for (i = [0:nx - 1], j = [0:ny - 1])
    translate([(i - (nx - 1)/2)*12, (j - (ny - 1)/2)*12, 0]) piece(i, j);
}
