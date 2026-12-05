// =====================================================================
//  CONCEPT A + C :  PRESS PLUG  =  LINER FORMING PUNCH
//  One part does both jobs:
//    A) hand press: lay parchment (or a pre-folded blank) in the tray,
//       drop the plug in, press, lift.
//    C) forming punch: the real tray is the die. Stack N creased blanks,
//       set liner_stack = N, press once -> N nested pre-formed liners.
//
//  Open-centre "window" design: a full-depth contact band that matches the
//  tray's floor fillet + plan corners + drafted walls, two stack-ready
//  handle rails with finger holes, a cross bulkhead that doubles as the
//  bed-split joint, and lift tabs at the ends.
//
//  Export pieces:  openscad -D part="piece" -D pi=0 -D pj=0 -o p.stl liner_punch.scad
// =====================================================================
include <lib.scad>

part = "assembly";     // "assembly" | "piece" | "preview"
pi = 0;  pj = 0;       // piece index when part == "piece"

// ---------------- PLUG PARAMETERS -----------------------------------
wall_t   = 2.4;               // contact band wall / floor thickness (>= 2)
band_w   = 18;                // width of floor contact band, from wall line inward
H_wall   = H_in + 14;         // plug wall top (above floor)
H_handle = H_in + 28;         // rail (handle) top - flat, a tray can rest on it
rail_t   = 3.2;
rail_x   = W_ref/4;           // rails at +/- this x
bh       = 5;                 // half-thickness of split bulkhead
tab_out  = 7;   tab_w = 50;  tab_t = 3;   // lift tabs at the short ends
hole_h   = 20;                // finger-hole height (pointed top/bottom = no supports)

c = c_eff;

// ---------------- SPLIT PLAN ----------------------------------------
FW = W_ref + 2*H_in*ta;
FL = L_ref + 2*H_in*ta + 2*tab_out;
nx = ceil(FW / (bed_x - 2*bed_margin));
ny = ceil(FL / (bed_y - 2*bed_margin));
echo(str("PLUG split ", nx, " x ", ny, " pieces; footprint ", FW, " x ", FL));

// ---------------- PROFILES -------------------------------------------
module env2d() { tool_env2d(c, H_handle + 5); }

module wall_profile() {
  intersection() {
    skin2d(wall_t) env2d();
    translate([-(Rp - 0.5), -1]) square([BIG, H_wall + 1]);
  }
}
module envelope_solid() {
  union() {
    psweep() intersection() { env2d(); translate([-(Rp - 0.5), -1]) square([BIG, H_handle + 1]); }
    translate([0, 0, c]) linear_extrude(H_handle - c)
      rr2d(W_ref - 2*(Rp - 1.5), L_ref - 2*(Rp - 1.5), 1.5);
  }
}

// ---------------- BODY -----------------------------------------------
module floor_band() {
  translate([0, 0, c]) linear_extrude(wall_t)
    difference() {
      rr2d(W_ref - 2*(Rp - 1.5), L_ref - 2*(Rp - 1.5), 1.5);
      rr2d(W_ref - 2*band_w, L_ref - 2*band_w, max(Rp - band_w, 0.01));
    }
}

module rail(xc) {
  difference() {
    translate([xc - rail_t/2, -L_ref/2 - 20, c]) cube([rail_t, L_ref + 40, H_handle - c]);
    for (j = [0:ny - 1]) {
      y0 = split_y(ny, FL, j); y1 = split_y(ny, FL, j + 1);
      yc = (y0 + y1)/2;
      hl = min(70, (y1 - y0) - 60);
      zc = H_handle - 6 - hole_h/2;
      translate([xc, yc, zc]) rotate([0, 90, 0])
        linear_extrude(rail_t + 2, center = true)
          polygon([[0, -hl/2], [hole_h/2, -hl/2 + hole_h/2], [hole_h/2, hl/2 - hole_h/2],
                   [0, hl/2], [-hole_h/2, hl/2 - hole_h/2], [-hole_h/2, -hl/2 + hole_h/2]]);
    }
  }
}

module bulkheads() {
  // cross bulkheads at the y-splits (or one centre brace if unsplit)
  ys = ny > 1 ? [for (j = [1:ny - 1]) split_y(ny, FL, j)] : [0];
  for (y = ys) translate([-W_ref, y - (ny > 1 ? bh : 2), c])
    cube([2*W_ref, ny > 1 ? 2*bh : 4, H_in]);
  if (nx > 1) for (i = [1:nx - 1]) translate([split_x(nx, FW, i) - bh, -L_ref, c])
    cube([2*bh, 2*L_ref, H_in]);
}

module tabs() {
  yw = L_ref/2 + H_in*ta - c;        // plug wall outer face above the rim
  for (s = [-1, 1]) mirror([0, s < 0 ? 1 : 0, 0])
    translate([0, yw, 0]) rotate([90, 0, 90])
      linear_extrude(tab_w, center = true)
        polygon([[-wall_t, H_wall], [tab_out, H_wall], [tab_out, H_wall - tab_t],
                 [0, H_wall - tab_t - tab_out], [-wall_t, H_wall - tab_t - tab_out]]);
}

module plug_full() {
  difference() {
    union() {
      psweep() wall_profile();
      floor_band();
      intersection() {
        envelope_solid();
        union() { rail(rail_x); rail(-rail_x); bulkheads(); }
      }
      tabs();
    }
    // vent grooves on the paper-contact faces (straight runs only)
    groove_cuts() intersection() {
      skin2d(groove_d) env2d();
      translate([-band_w + 1, -1]) square([BIG, H_in + 3]);
    }
  }
}

// ---------------- DOVETAILS ------------------------------------------
neck = 7; tip = 9.5; tlen = 3.5;
tongue_h = H_in - 0.5;
function tongue_xs() = [for (f = [-0.8, -0.2, 0.2, 0.8]) f*W_ref/2];
function tongue_ys() = [for (f = [-0.8, -0.45, 0.45, 0.8]) f*L_ref/2];

// tongues owned by piece (i,j) pointing into its lower neighbours
module tongues(i, j, tol = 0, extra_h = 0) {
  if (j > 0) {
    ys = split_y(ny, FL, j);
    x0 = i == 0 ? -1e3 : split_x(nx, FW, i) + bh;
    x1 = i == nx - 1 ? 1e3 : split_x(nx, FW, i + 1) - bh;
    for (x = tongue_xs()) if (x > x0 && x < x1)
      translate([x, ys, c - extra_h]) rotate([0, 0, 180])
        linear_extrude(tongue_h + 2*extra_h) dovetail2d(neck, tip, tlen, tol);
  }
  if (i > 0) {
    xs = split_x(nx, FW, i);
    y0 = j == 0 ? -1e3 : split_y(ny, FL, j) + bh;
    y1 = j == ny - 1 ? 1e3 : split_y(ny, FL, j + 1) - bh;
    for (y = tongue_ys()) if (y > y0 && y < y1)
      translate([xs, y, c - extra_h]) rotate([0, 0, 90])
        linear_extrude(tongue_h + 2*extra_h) dovetail2d(neck, tip, tlen, tol);
  }
}

module piece(i, j) {
  difference() {
    union() {
      intersection() { plug_full(); cell_box(nx, ny, FW, FL, i, j); }
      tongues(i, j);
    }
    // sockets for the tongues of the upper neighbours
    if (j < ny - 1) tongues(i, j + 1, joint_tol, 1);
    if (i < nx - 1) tongues(i + 1, j, joint_tol, 1);
  }
}

// ---------------- TRAY GHOST (previews only) ------------------------
module tray_ghost() {
  psweep() intersection() {
    difference() { offset(delta = sheet_t) cavity2d(H_in); cavity2d(H_in + 1); }
    translate([-(Rp - 0.5), -sheet_t]) square([BIG, H_in + sheet_t]);
  }
  translate([0, 0, -sheet_t]) linear_extrude(sheet_t)
    rr2d(W_ref - 2*(Rp - 1), L_ref - 2*(Rp - 1), 1);
}

// ---------------- OUTPUT ---------------------------------------------
if (part == "piece") {
  translate([0, 0, -c]) piece(pi, pj);       // sits on z = 0, bed-down
} else if (part == "profile") {          // 2D section through a long side
  color("dimgray") linear_extrude(2) difference() { offset(delta = sheet_t) cavity2d(H_in); cavity2d(H_in + 1); }
  color("orange") linear_extrude(1) intersection() { skin2d(wall_t) env2d(); translate([-band_w, -1]) square([BIG, H_wall + 1]); }
} else if (part == "preview") {
  color("silver") tray_ghost();
  color("orange") plug_full();
} else {
  for (i = [0:nx - 1], j = [0:ny - 1])
    translate([(i - (nx - 1)/2)*12, (j - (ny - 1)/2)*12, 0]) piece(i, j);
}
