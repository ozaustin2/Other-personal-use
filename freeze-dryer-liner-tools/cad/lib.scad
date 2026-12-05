// =====================================================================
//  Shared geometry helpers.
//  PROFILE SPACE: 2D (u, z).  u = outward distance from the tray's inside
//  wall line at floor level (u=0 is the virtual sharp floor/wall corner),
//  z = height above the tray's inside floor.  Profiles are swept around the
//  reference rectangle W_ref x L_ref with plan corner radius Rp.
// =====================================================================
include <tray_params.scad>

$fn = 48;
BIG = 80;

// Inside cavity of the tray in profile space (region the tray interior
// occupies). Above the rim it continues vertically (tools must not grow
// wider than the opening).
module cavity2d(z_top = 120) {
  offset(r = Rf) offset(delta = -Rf)
    polygon([[-BIG, 0], [0, 0], [H_in*ta, H_in], [H_in*ta, z_top], [-BIG, z_top]]);
}

// Tool envelope = cavity shrunk by the clearance, with the bottom part of
// the floor fillet replaced by a 45-degree tangent chamfer so it prints
// bed-down with no supports. (Overshoot of the chamfer corner vs. a true
// arc is 0.08*r, which stays inside the clearance for r <= ~5.5 mm.)
module tool_env2d(c, z_top = 120) {
  r  = max(Rf - c, 0.3);
  u0 = -Rf*(1 - sin(draft_deg))/cos(draft_deg);   // fillet centre (u)
  z0 = Rf;                                        // fillet centre (z)
  p  = [u0 + r*0.7071, z0 - r*0.7071];
  q  = [p[0] - (p[1] - c), c];
  union() {
    offset(delta = -c) cavity2d(z_top);
    polygon([[u0, c], q, p, [u0, z0]]);
  }
}

// Thin skin of a 2D region along its boundary (used to cut vent grooves).
module skin2d(d) { difference() { children(); offset(delta = -d) children(); } }

// Rounded rectangle (2D), centred.
module rr2d(W, L, R) {
  R2 = max(min(R, W/2 - 0.01, L/2 - 0.01), 0.01);
  offset(r = R2) square([W - 2*R2, L - 2*R2], center = true);
}

// Sweep a (u,z) profile around the reference rounded rectangle.
// Profile must satisfy u > -R.
module psweep(W = W_ref, L = L_ref, R = Rp) {
  for (s = [-1, 1]) {
    translate([s*W/2, 0, 0]) rotate([0, 0, s > 0 ? 0 : 180])
      rotate([90, 0, 0]) linear_extrude(L - 2*R + 0.02, center = true) children();
    translate([0, s*L/2, 0]) rotate([0, 0, s > 0 ? 90 : -90])
      rotate([90, 0, 0]) linear_extrude(W - 2*R + 0.02, center = true) children();
  }
  for (a = [0:3]) {
    sx = (a == 0 || a == 3) ? 1 : -1;
    sy = (a < 2) ? 1 : -1;
    translate([sx*(W/2 - R), sy*(L/2 - R), 0]) rotate([0, 0, 90*a])
      rotate_extrude(angle = 90, $fn = 96) translate([R, 0]) children();
  }
}

// Vent grooves: a 2D skin strip extruded as short slices at a pitch along
// the four STRAIGHT sides only (corners stay smooth = tightest press, no
// edges that could tear the paper).
module groove_cuts(W = W_ref, L = L_ref, R = Rp) {
  if (groove_pitch > 0) {
    for (s = [-1, 1]) {
      nl = floor((L - 2*R - 10) / groove_pitch);
      for (k = [0:nl]) {
        yy = -(nl*groove_pitch)/2 + k*groove_pitch;
        translate([s*W/2, yy, 0]) rotate([0, 0, s > 0 ? 0 : 180])
          rotate([90, 0, 0]) linear_extrude(groove_w, center = true) children();
      }
      nw = floor((W - 2*R - 10) / groove_pitch);
      for (k = [0:nw]) {
        xx = -(nw*groove_pitch)/2 + k*groove_pitch;
        translate([xx, s*L/2, 0]) rotate([0, 0, s > 0 ? 90 : -90])
          rotate([90, 0, 0]) linear_extrude(groove_w, center = true) children();
      }
    }
  }
}

// ---------------- SPLITTING FOR THE PRINT BED ------------------------
// Dovetail tongue, vertical prism (slides together top-down, prints with
// no supports). Neck sits on the split plane, flares into the neighbour.
module dovetail2d(neck, tip, len, tol = 0) {
  polygon([[-neck/2 - tol, -0.01], [neck/2 + tol, -0.01],
           [tip/2 + tol, len + tol], [-tip/2 - tol, len + tol]]);
}

// Cell bounds for an nx x ny split of a footprint FW x FL (centred).
function split_x(nx, FW, i) = -FW/2 + i*FW/nx;
function split_y(ny, FL, j) = -FL/2 + j*FL/ny;
module cell_box(nx, ny, FW, FL, i, j, zlo = -1, zhi = 200) {
  x0 = i == 0 ? -1000 : split_x(nx, FW, i);
  x1 = i == nx - 1 ? 1000 : split_x(nx, FW, i + 1);
  y0 = j == 0 ? -1000 : split_y(ny, FL, j);
  y1 = j == ny - 1 ? 1000 : split_y(ny, FL, j + 1);
  translate([x0, y0, zlo]) cube([x1 - x0, y1 - y0, zhi - zlo]);
}
