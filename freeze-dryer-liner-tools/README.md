# Freeze-Dryer Tray Liner Tools: prototype v1

**Problem:** With liquids (milk, soup, juice, purées, candy mixes), the liquid gets under flat parchment and freezes the paper to the stainless tray. Pressing paper up the walls by hand is fiddly: it springs back, tears at the corners, or wrinkles.

**Root cause (this drives every decision below):** a flat sheet in a tray with walls has three failure modes.
1. **Springback.** Uncreased parchment relaxes away from the floor-to-wall bend, so the paper edge drops below the fill line.
2. **Corner excess.** Each corner has a square of extra paper (about 16 × 16 mm on the Small tray) that has to go somewhere. Unmanaged, it bunches, wrinkles, or tears.
3. **Edge height.** Anywhere the paper edge sits below the liquid, liquid gets under it.

A press tool alone fixes only part of #1. A creased, pre-folded liner fixes all three.

> **Status:** every dimension is NOMINAL from the brief plus my assumptions (listed below). The photo of the other press ring was **not visible to me**, so nothing here is based on it. These designs come from tray geometry alone.

---

## 1. Comparison

| | **A: Press Plug** | **B: Tray Shoe** (ring on an empty tray) | **C: Liner Forming Jig** (punch = A, die = the real tray) |
|---|---|---|---|
| **Function** | Presses the floor band, floor fillet, plan corners and walls to within the design clearance (0.45 mm). A flat sheet still has to bunch its corner excess. | Presses the floor fillet and the bottom of the walls, using the empty tray's own weight. Corners are pressed by the ring's arcs. Fit depends on the nesting gap (**not measured yet**). | The paper is creased with gusset corners **before** it goes in, so there is no springback and no corner bunching. The edge is held above the fill line. N liners form in one press. |
| **Print time (Small)** | 2 halves, ~3–5 h each | Ring: 2 halves, ~1–1.5 h each. Corner-shoe test set: ~1 h | Same part as A. The die is the tray you own. |
| **Material cost** | ~230 cm³, about 290 g PETG ≈ **$6** | ~115 cm³ solid (≈60–90 g sliced) ≈ **$2** | **$6** once, plus parchment ≈ **$0.03–0.06 per liner** (cut from a 15" roll) |
| **Ease of use** | Drop in, press the rails, lift: **~10 s**. You still tuck the corners. | Snap the ring on once. Then set the tray in, press, lift: **~5 s**. Needs a spare empty tray. | Fold a blank: ~30–45 s by hand (0 s if bought pre-formed). Press: ~10 s, or one press for a stack of N. |
| **Release risk** | Low–med: 5° draft, vent grooves, open centre (no suction possible), corners kept smooth | Med: steel walls on paper release fine, but a ring that comes loose stays behind in the lined tray | **Lowest:** creased paper stays where it is folded |
| **Scale-up** | Injection-moldable as is (open shell, ribs, draft built in). **Or thermoform it.** A vacuum-formed PETG/HIPS shell of the tray interior is cheap tooling. | Simple ring, easy to mold. But it must match each tray's nesting geometry, and a tray revision breaks it. | **Best.** Pleat-pressed paper liners (cupcake / air-fryer style) are a commodity process: matched heated dies form stacks. A recurring consumable product. |

## 2. Recommendation: **C, built around A's plug. Print the plug this week.**

- **It is the only concept that fixes all three failure modes.** A and B press a flat sheet. The corner excess still has to bunch somewhere, and the paper relaxes once the tool comes out. A liner with creased gusset corners holds its shape before liquid touches it, and the corner ears tuck **outside** the liner wall. There are **no cuts in the wet zone**, so there is no seam for liquid to find.
- **One print does three jobs.** The plug is:
  - the hand press, for people who keep using flat sheets (Concept A);
  - the folding block (fold the blank's walls up around it on the counter);
  - the forming punch, with the tray as the die. Set `liner_stack = N` to form N nested liners in one press (Concept C).
- **It is the retail product.** Customers buy liners again and again. The plug can be the starter-kit accessory, and the liners are a standard paper-converting job, not custom injection tooling for each tray brand.
- **Runner-up: B (Tray Shoe).** It is cheap, uses the tray as the press, and it's your favourite, so it's fully modelled with STLs. Its weak point is physics, not effort. Identical drafted trays nest wall-to-wall, so **any clip on the outside of the wall lifts the tray by thickness ÷ tan(draft)**. At 5°, a 2 mm clip means 23 mm of lift, and the trays no longer nest. The only free space is the floor gap the nesting leaves (calculated at ~9 mm). So B is a ring that lives in that gap and holds on by press fit on the tray's outer floor bend. Measure the nest gap first (item 9 below). If it is much smaller than 9 mm, B can't be built as specified.
- **B and the pre-freeze lid bonus:** once liquid is poured, a nested tray's floor and ring would sit **in the food**. So B can't double as a lid. A small rim-corner riser clip (trays stack without nesting) would do that job. It's on the v2 list, and it needs the rim profile.

### How it beats a flat press ring
- **Full-depth contact band.** It matches the tray's floor fillet (R − clearance), the plan corner radius, and the 5° wall draft, so pressure reaches the floor-to-wall corner, where leaks start. A flat frame only pushes down.
- **Lands on the paper, not on the rim.** The design clearance is 0.45 mm, but the plug's weight rests on the paper. So the floor and the lower half of the fillet get full contact, and the walls are guided to within about 0.4 mm. Nothing touches the rim.
- **Release by design:**
  - 5° draft. The gap opens as soon as you lift.
  - Open centre, so no suction can form under the floor.
  - 1.2 × 0.5 mm vent grooves every 12 mm on the straight floor and wall faces carry air to the corners.
  - **Corners left smooth.** They press tightest, and a smooth corner has no edges to tear the paper.
  - Print on a textured PEI sheet so the paper-contact face gets a matte micro-texture.
- **Faster:** two rails with finger holes. Their flat tops let a second tray sit on top, so a stack of lined trays + plugs presses itself.

---

## 3. Files

```
cad/tray_params.scad   <- ALL tray dims, clearance, bed size, groove settings (edit here)
cad/lib.scad           shared profile/sweep/split/dovetail helpers
cad/liner_punch.scad   Concept A + C plug (recommended)
cad/tray_shoe.scad     Concept B ring / corner shoes (runner-up)
cad/build.sh           exports print-ready STLs:  ./build.sh small   (or medium|large|xlarge)
stl/small/             print-ready STLs, already split for a 256 x 256 bed
blank/make_blank.py    parametric parchment blank -> SVG + DXF
blank/liner_blank_small_gusset.svg/.dxf   recommended blank (Small tray)
blank/liner_blank_small_fan.svg/.dxf      experimental pleated-corner variant
previews/              renders and cross-sections
TEST_PLAN.md           one-page test plan with pass/fail criteria
```
The CAD is OpenSCAD (tested on 2021.01). Switch tray size with `tray_size` or `./build.sh large`. Pieces, splits and joints recompute from `bed_x`/`bed_y`: Small and Medium print as 2 pieces, Large as 3, X-Large as 2 × 4. To change one value without editing the file: `./build.sh small -D clearance=0.35`.

### STLs for the Small tray (all watertight, all fit 256 × 256)
| File | Size (mm) | Notes |
|---|---|---|
| `A-C_press-plug_small_piece-0-0.stl` / `-0-1.stl` | 188 × 180 × 46 / 188 × 184 × 46 | Print floor-down. They join on the centre bulkhead with 4 vertical dovetails. |
| `B_tray-shoe-ring_small_piece-0-0.stl` / `-0-1.stl` | 187 × 173 × 11 / 187 × 176 × 11 | Print flat. They join with 2 dovetails into a closed ring. |
| `B_tray-shoe-corner_small_0..3.stl` | 50 × 50 × 11 | Loose corner shoes for a 1-hour test of B's corner geometry. No grip. |

![plug in tray](previews/A-C_plug_in_tray.png)
Plug section at a long wall: orange is the plug, grey is the tray. Shown: clearance, matching fillet, 45° printable chamfer at the bed edge, and the wall going vertical above the rim.
![plug section](previews/A-C_plug_section.png)
Shoe section: the ring fills the floor gap between nested trays and grips the upper tray's bend. Nothing rides up the wall.
![shoe section](previews/B_shoe_section.png)

### Print settings
- **PETG** (natural/unpigmented if you can). PLA is fine for fit tests, but it isn't dishwasher-safe and gets brittle in the freezer.
- 0.4 mm nozzle, 0.2 mm layers, **4+ walls**, 15–20% gyroid, **no supports**.
- **Textured PEI plate.** The bed face is the paper-contact face.
- **Elephant-foot compensation 0.15–0.2 mm.** The bed edge is the corner-pressing edge, so don't skip it.
- Brim 3–5 mm only if the PETG lifts. Remove it cleanly so no lip is left on the pressing edge.
- **Joining:** dry-fit the dovetails (slide together top-down), then glue with 2-part epoxy or CA. Sand the floor seam flush (400 grit) so it doesn't mark the paper.
- **Dishwasher:** top rack, heated dry OFF (PETG softens around 75–80 °C). No pockets hold water: the open centre drains, and the shell drains when stored rails-down.

### How to use
**Concept C, recommended.** Print the blank SVG at 100% and check the 100 mm scale box. Cut parchment to the outline (on Small, 216.5 × 375 mm: one blank per 8.5" of a 15" roll).
1. Lay the blank food-side up. Set the plug floor-down on it, centred on the crease rectangle.
2. Fold the four walls up against the plug walls. This creases the floor/wall lines.
3. At each corner, the square pops out as an "ear" along the red diagonal. Fold each ear flat against the **outside** of the end wall.
4. Lift the plug and liner together into the tray. Press the rails firmly, rock end to end, then lift straight up.
5. For batches, stack N blanks before step 1 and set `liner_stack = N`. The clearance grows automatically; the default 0.45 mm covers up to 4 sheets.

**Concept A, flat sheet.** Lay the sheet, drop the plug in, press, push the corner excess flat against the outside of the plug wall with a thumb, and lift.

**Concept B.** Push the ring up onto the bottom of an **empty** tray until it seats against the floor. Set that tray into the lined tray and press or stack. Pull the ring off by hand.

---

## 4. Assumptions (flagged)
| Parameter | Value used | Why it matters |
|---|---|---|
| Sheet thickness | 0.8 mm | Sets the nesting gap (B) |
| Rim overhang (outside of rim → inside of wall) | 4.0 mm per side | Sets the inside top dims, so it sets everything |
| Wall draft | 5° | Release, nesting gap (B) and the blank flap shape |
| Inside floor fillet | R 4.0 | The corner where leaks start: the most critical dimension |
| Inside plan corner radius at the floor | R 15 | Corner fit (A/B), ear bulk (C) |
| Inside depth | 18.25 mm (0.75" − sheet) | Plug and liner height |
| Nest gap (B) | 9.2 mm, calculated assuming the walls (not the rims) stop the stack | B is only feasible if this is about 3 mm or more |
| Paper | 0.05 mm; clearance 0.45 mm | Per the brief |
| Derived Small inside top | 188.9 × 347.6 mm | Check this first |

## 5. Measurements I need before v2
Calipers plus a steel rule. A radius gauge set is ideal; drill-bit shanks work as radius gauges in a pinch. Measure **two trays** if you can, since they vary.
1. **Inside width and length at the top of the wall**, just below the rim curl. Measure at the middle of each side.
2. **Inside depth.** Straightedge across the rim, depth rod down to the floor, at the centre and near a corner (tells us whether the floor bows).
3. **Inside width and length across the flat floor**, between where the fillets start. Together with #1 and #2 this gives the true draft.
4. **Inside floor-to-wall fillet radius.** Radius gauge, or press a ball of modelling clay into the corner, slice it, and measure.
5. **Inside plan corner radius at the floor and at the top.** Gauge, or trace the inside corner onto paper.
6. **Outside bottom bend radius** (the edge the B ring grips).
7. **Rim profile:** curl diameter, how far it sticks out past the wall, and its height above the wall top. An end-on photo next to a ruler is ideal.
8. **Sheet thickness** (calipers at a cut edge or the rim lip).
9. **Nest gap.** On a flat table, measure the height of ONE tray, then of TWO empty trays nested. Gap = (stacked height − single height) − sheet thickness. Also tell me whether the **rims or the walls** touch when nested (wiggle test: if the upper tray rocks, the rims are touching).
10. **Floor flatness:** straightedge plus feeler gauges, centre and diagonals.
11. **Tray weight**, empty. That's the press force for B.
12. **Any floor embossing**, ridges or logos, and the tray brand/generation.
13. **Parchment** you or your customers use: brand, measured thickness, and precut size vs roll width.
14. **Typical liquid fill depth**, and the clearance from the tray rim to the shelf above in the dryer. These set the liner wall height (`--below-rim`).
