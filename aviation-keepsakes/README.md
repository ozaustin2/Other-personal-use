# Aviation keepsakes: kinetic propeller (24R) & radial engine (09R)

These are two hand-cranked desk pieces built on a shared walnut "runway" base. They were designed from the handoff brief and the reference photos (`02_top1_kinetic_propeller_runway_24R.jpg`, `04_top3_radial_engine_runway_09R.jpg`). Each design favors the cheapest production route:

- **brass** is laser-cut sheet (C260)
- **walnut** comes from table-saw, bandsaw and diode-laser work
- **3D printing** covers the hidden or complex parts
- everything else is **off-the-shelf hardware**

`previews/00_reference_vs_cad.png` in each product folder puts the photo beside the CAD render.

| | Propeller FA-PROP | Radial FA-RAD |
|---|---|---|
| Action | crank → 2:1 bevel step-up → 3-blade walnut prop | crank → 5 pistons on a master/link rod set + 2-blade prop |
| Envelope (W × D × H) | 228 × 305 × 343 mm | 262 × 324 × 335 mm |
| Runway | 24R, forced-perspective engraving, gold fill, 26 brass edge lights | 09R, same |
| Aircraft | airliner on short final, on a 3/32 in brass rod | GA single on short final |

## Folder map (identical for each product)

```
<product>/
  cad/*.py                      CadQuery source; parametric. Re-run: python3 cad/<product>.py
  step/<ID>_full_assembly.step  full assembly with colors (open in Onshape, Fusion, FreeCAD)
  step/<ID>_SA*.step            one STEP per sub-assembly
  step/parts/*.step             every individual part
  stl/print/*.stl               3D-print parts, already in print orientation
  stl/reference/*.stl           wood parts as STL (for visualizing or CNC, not printing)
  dxf/*.dxf                     laser-cut files, 1:1 mm; the name carries the gauge and qty per unit
  svg/*.svg                     1:1 templates: runway engraving, nameplate, blade/prop template,
                                handle turning drawing, nested walnut ring sheets (radial)
  previews/*.png                renders: reference comparison, hero, close-ups, exploded view
  BOM.csv                       full bill of materials with links
common/cad/                     shared base, runway, gears, hardware models, renderer
BOM_and_sourcing.md             shopping list grouped by vendor, with estimates
```

Part numbers follow `FA-P-` (propeller) or `FA-R-` (radial), then:

| Prefix | Meaning |
|---|---|
| `B` | laser brass |
| `P` | printed |
| `W` | wood |
| `H` | hardware |
| `X` | finish/inlay |

## Sub-assemblies

**Propeller (FA-PROP):**

| SA | Contents |
|---|---|
| SA1 | runway base: walnut, gold runway, edge-light pins, plaque, feet |
| SA2 | pylon: 1/4 in brass fin + 1/8 in foot plate, 4 brass wood screws |
| SA3 | gearbox: printed housing, 15T/30T m1.5 bevel gears, 3 × 608ZZ, 8 mm D-shafts, brass side wheels, AN3 saddle bolts |
| SA4 | propeller: 3 walnut blades, 2 brass hub plates, 6 × M4, brass tip caps, collar, spinner |
| SA5 | hand crank: 1/4 in brass arm, turned walnut handle, M5 axle, collar, spacer |
| SA6 | airliner on final + display rod |

**Radial (FA-RAD):**

| SA | Contents |
|---|---|
| SA1 | runway base |
| SA2 | engine mount: 2 × 1/2 in brass tube posts with M6 tie rods |
| SA3 | power section: printed crankcase/accessory case/nose case, 3 × 608ZZ, brass spider |
| SA4 | 5 cylinders: stacked 1/8 in walnut fin rings on 4 M3 brass studs, brass base flange + band, acorn nuts |
| SA5 | crank train: brass webs, 8 mm crankpin, 1/4 in master rod on a 608ZZ, 4 link rods, 5 printed pistons |
| SA6 | 2-blade walnut prop, hub plates, spinner |
| SA7 | rear hand crank |
| SA8 | GA aircraft on final |

## How each part is made

**Walnut base (both products, same part)**
1. Mill 8/4 walnut to 44 mm. Rip to 135 mm and crosscut to 280 mm.
2. Table saw: tilt the blade 12° for both sides and the back; cut 45° for the front plaque bevel. The top face ends up 226 × 116 mm.
3. Rout a 2 mm chamfer on the top edge (or sand it).
4. Laser-engrave `svg/*_runway_*_engrave_1to1.svg` 0.8 mm deep. A diode laser is fine.
5. Fill the engraving with gold epoxy or Rub 'n Buff, then scrape and sand flush before finishing.
6. Drill 1.2 mm holes for the escutcheon-pin edge lights and tap the pins in.
7. Cut the mortises:
   - Propeller: fin-tab mortises 8 mm deep at the pylon location.
   - Radial: 12.9 mm post sockets 6 mm deep, plus M6 through holes counterbored from below for the nut.
8. Oil the base, then fit the plaque (epoxy or double-sided VHB) and the feet.

**Laser brass**
1. Upload the DXFs (gauge is in the file name) to OSH Cut or SendCutSend.
2. Order deburring, plus tapping where noted (M3 master-rod link holes, M5 crank-arm handle hole).
3. File a 0.5 mm flat on each 8 mm shaft where it passes through a D-hole.
4. Polish, then lacquer.

**Prints**
- The STLs are already oriented. Use 0.12 mm layers for the gears and pistons, 0.2 mm for everything else, with 3–4 walls.
- Bearing seats print at 22.2 mm. If a 608 is loose, add a drop of Loctite 641.
- Install M3 heat-set inserts with a soldering iron: propeller housing 12, plus 2 in the gear hubs for set screws; radial crankcase 30.

**Blades and props**
1. Print the 1:1 template SVG, spray-glue it to 1/2 in walnut, and bandsaw.
2. Sand in the taper: 12.7 mm at the root down to 6.5 mm by R105.
3. Drill the hub holes (4.2 mm).
4. Glue on the 0.040 in brass tip caps. A gold leading-edge line (paint pen or gold-leaf tape) completes the reference look.

**Radial cylinders**
1. Cut the 11 nested `FA-RAD_walnut_cylinder_rings_sheetNN_6x12in.svg` sheets from 1/8 in walnut.
2. Per cylinder, slide onto the 4 studs: brass base flange, 8 fin/spacer pairs (16 layers), brass band, then 9 head layers.
3. Cap with M3 brass acorn nuts.
4. The pistons run in the 28.6 mm bore of the spacer rings. The fins are cosmetic.

## Assembly order

**Propeller**
1. SA1 base finished.
2. SA2: epoxy the fin tabs through the foot plate into the mortises; screw the foot down.
3. SA3:
   - Press in the bearings.
   - Fit the crank gear onto the crank shaft and the pinion onto the prop shaft, set screws on the flats.
   - Shim for slight backlash (DIN 988).
   - Close with the side wheels.
   - Drop the housing onto the fin and fit the AN3 bolts, washers and nuts.
4. SA4:
   - Shim and collar onto the shaft.
   - Stack: rear hub plate → 3 blade roots → front hub plate → M4 bolts and acorns.
   - Thread the 8-32 stud and spinner into the tapped shaft end.
5. SA5: spacer, crank arm onto the shaft flat, collar, then the handle on the M5 axle bolt.
6. SA6: drill the base and the aircraft 2.4 mm, bend the rod to the preview, glue.

**Radial**
1. Fit the inserts into the crankcase. Press the bearings into the crankcase and nose case.
2. SA5 on the bench:
   - Webs + crankpin + master rod bearing.
   - Link rods with sleeves and M3 pins.
   - Pistons with 3 mm wrist pins.
3. Feed the pistons out through the cylinder pads, slide the crank train into the case and add the shafts and spacers.
4. Fit the nose case and the brass spider (M3 × 8).
5. SA4: screw the 20 studs into the inserts, stack each cylinder, cap with acorn nuts.
6. SA2: posts into the base sockets. Run the M6 rods up through the posts into the crankcase nut traps and tighten from below.
7. SA6 prop and spinner, SA7 rear crank, SA8 aircraft.

## Design checks (from `cad/*.py`)

**Propeller**
- Bevel gears mesh with 0.000 mm³ interference.
- Housing clears both gears.
- Crank handle clears the blades by +8.1 mm.
- Crank arm clears the hub-nut sweep by +3.0 mm.
- Blade tips pass 26 mm above the base.

**Radial**
- All 5 pistons stroke 49 → 67 mm (link rod 38.2 mm equalizes them).
- Rods clear the bore by +3.4 mm.
- Master-rod flange clears the case by +2.4 mm.
- Link-pin heads clear the web by +0.75 mm.
- The lowest cylinder sits 26 mm above the base and the prop tip passes 21 mm above it.
- Posts are 2 × 120 mm of 1/2 in tube; tie rods are 2 × 166 mm of M6; studs are 20 × 92 mm of M3.

## Known differences from the photos

- The propeller gearbox is a closed bronze drum with brass side wheels. The photo shows an open gear cage, which would be costly to laser-cut and fragile to print.
- The radial's crankcase is printed in wood-fill PLA instead of carved walnut, for cost.
- Swap in solid walnut later if a premium version is wanted.
