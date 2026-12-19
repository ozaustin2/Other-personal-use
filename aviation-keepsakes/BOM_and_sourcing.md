# Aviation keepsakes: bill of materials & sourcing guide

There is a line-by-line BOM for each product, with part number, size, quantity, cut length, supplier and link:

- `propeller/BOM.csv`: FA-PROP "24R" kinetic propeller
- `radial-engine/BOM.csv`: FA-RAD "09R" kinetic radial engine

Open either one in Excel or Google Sheets. This page is the shopping list. It groups everything by vendor so you can place one order per site. **Prices are estimates from Dec 2026 search results. Check them before you order.** Laser-cut brass has no estimate: upload the DXFs for an instant quote.

---

## 1. Laser-cut brass (C260 cartridge brass)

The files are in `propeller/dxf/` and `radial-engine/dxf/`. Every file name carries the gauge and the per-unit quantity, e.g. `FA-R-B02_link_rod__brass_0.125in_qty4.dxf`. All DXFs are 1:1, in mm, and closed outlines only.

| Gauge | Propeller parts (qty) | Radial parts (qty) |
|---|---|---|
| 0.250 in | pylon fin (1), crank arm (1) | master rod (1), crank webs (2), crank arm (1) |
| 0.125 in | pylon foot (1), side wheels (2), hub plates (2) | link rods (4), front spider (1), hub plates (2) |
| 0.063 in | none | cylinder base flanges (5), cylinder bands (5) |
| 0.040 in | blade tip caps (6) | prop tip caps (4) |

**Where to order (quote both; the cheaper one changes with quantity):**

| Vendor | Brass offered | Notes |
|---|---|---|
| **OSH Cut** (oshcut.com) | brass 0.020 in to 1/4 in | Often cheapest on thick (1/4 in) brass. Instant quote; it can tap holes and deburr. |
| **SendCutSend** (sendcutsend.com) | C260 0.040 / 0.063 / 0.125 / 0.250 in, ±0.005 in | Free shipping over the minimum. Add **tapping** (M3 on the master rod, M5 on the crank arms) and **deburring/tumbling** so you don't hand-finish. |
| Ponoko / Xometry / Fabworks | yes | Worth a quote at volume (25+ sets). |

Tips:
- **Batch 10–20 sets.** The per-part price drops steeply after the first few, and setup cost is spread out.
- Order the tumbled or deburred finish, then polish and lacquer yourself (Brasso, then Everbrite or Permalac) so the brass stays bright.
- Holes marked "tap" are drawn at tap-drill size: 2.5 mm for M3, 4.2 mm for M5. D-holes are sized for an 8 mm shaft with a 0.5 mm flat filed on it.
- I found no off-the-shelf pre-cut brass pieces that match these shapes, so custom laser cutting is the cheapest route.

## 2. Aircraft hardware: Aircraft Spruce (aircraftspruce.com)

Only the propeller gearbox saddle uses AN hardware. It is the mechanic's detail on the piece.

| Qty/unit | Part | Use | Est. |
|---|---|---|---|
| 2 | **AN3-13A** bolt (10-32 × 1-3/8 in; "A" = undrilled shank) | saddle cross bolts (24 mm grip) | ~$0.60 |
| 2 | **AN365-1032A** elastic stop nut | saddle | ~$0.36 |
| 4 | **AN960-10** washer | saddle | ~$0.10 |
| opt. | MS20995C32 safety wire | decorative safety-wired look | ~$12/lb (SkyGeek) |

Links: `aircraftspruce.com/catalog/pnpages/AN3-13A.php`, `…/AN365-1032A.php`, `…/AN960-10.php`. SkyGeek and Wicks carry the same parts if one site is out of stock. If you'd rather the brass look, swap the AN365 nuts for 10-32 brass acorn nuts.

## 3. Standard hardware (cheapest sources)

One set of packs below covers **10+ units of both products**.

| Pack | Covers | Where | Est. pack |
|---|---|---|---|
| 608ZZ bearings, 10 pk | prop 3 + radial 4 per unit | Amazon B002BBICBK | $8 |
| 8 mm × 300 mm 304 SS rod, 10 pk | prop shafts 106 + 43 mm; radial 51 + 64 + 26 mm | Amazon uxcell B082ZNS5DD | $15 |
| 8 mm shaft collars, 10 pk | 2 per unit | Amazon uxcell / VXB | $8 |
| DIN 988 shim kit 8×14 | gear end play | Amazon | $8 |
| M3 brass threaded rod 250 mm, 2 pk | radial studs, 20 × 92 mm (8 rods per unit, so 4 packs) | Amazon uxcell B01LJPUMHK | $6 |
| M3 / M4 brass acorn nut kit | 20 × M3 (radial), 6 + 4 × M4 | Amazon | $10 |
| M4 × 25 brass round-head screws | 6 (prop) / 4 (radial) | Amazon | $8/25 |
| M3 × 6 / × 8 brass pan-head screws | 12 (prop wheels) / 10 (radial spider) | Amazon | $8/50 |
| M3 × 10 button head | 4 link pins | Amazon | $6/50 |
| M3 × 6 set screws | 2 (prop gears) | Amazon | $5 |
| M5 × 50 button head (SS or brass) | 1 handle axle each | Amazon | $8/10 |
| M3 heat-set inserts, 100 pk (CNC Kitchen) | 14 (prop) / 30 (radial) | Prusa store | $12 |
| 3 × 25 mm SS dowel pins | 5 wrist pins (radial) | Amazon kit | $8 |
| M6 × 300 mm SS threaded rod + nuts and washers | 2 × 166 mm (radial) | Lowe's (Linder) / Amazon | $6 |
| #16 × 1/2 in solid brass escutcheon pins, 100 pk | 26 runway lights per base | Amazon / eBay | $6 |
| #4 × 1/2 in brass flat-head wood screws | 4 (prop foot) | Amazon / Home Depot | $5 |
| 3/4 in brass dome upholstery nails (or felt pads) | 4 feet per base | Amazon | $7/50 |
| 8-32 brass threaded rod + brass nuts | spinner studs | nutty.com / Amazon | $5 |

**Spinners (solid brass mushroom knobs, 8-32):**
- Propeller: 1-1/2 in (Baldwin 4494 or Sumner Street, Lowe's)
- Radial: 1-1/4 in (Hickory P3053-PB, Home Depot)
- Both screw onto a short 8-32 stud threaded into the tapped shaft end.

**Brass tube and rod (K&S Metals, ksmetals.com; also hobby shops and Amazon):**
- 1/2 in OD × 0.014 in tube (#8139), 12 in: the radial posts, 2 × 120 mm
- 1/4 in tube (#8131): the propeller fin bushing
- 4 mm tube (#9822): radial link-pin sleeves
- 3/32 in rod (#8163): display rods, 123 / 116 mm

**Nameplate:** 2 × 4 in black/gold engraved brass plate (Amazon B09DCQYTGV), or engrave blanks yourself with `svg/*_nameplate_2x4_engrave.svg`.

**Finish and consumables:**
- Rub 'n Buff Gold Leaf or gold-tinted epoxy, for the runway markings
- 5-min epoxy
- Titebond
- Loctite 641 (bearings), 243 (threads), 222 (link pins)
- Danish oil or wipe-on poly
- Brass lacquer

## 4. Wood

| Item | Use | Supplier | Est. |
|---|---|---|---|
| 8/4 black walnut | base 280 × 135 × 44 mm (blank 12 × 6 in, ~0.6 bf each) | Bell Forest Products (~$16/bf) or a local hardwood yard (usually cheaper) | ~$10/base |
| 4/4 walnut, planed to 1/2 in | 3 blades (prop) / 2-blade prop (radial) | Bell Forest / Ocooch / Woodcraft | ~$5/unit |
| 1/8 in walnut sheet, 6 × 12 in | radial cylinder rings: **11 sheets per engine** (nested SVGs supplied) | Ocooch Hardwoods (~$3.36/sheet, item 18612WAL) | ~$37/engine |
| 1 in walnut turning square | crank handles (or print them) | any | ~$1 |

Cheaper production options:
- **Base:** rip 8/4 stock to 135 mm wide, crosscut to 280 mm, then cut the tapers and bevel in two table-saw passes with a sled. Batch-cut 10 at once.
- **Base, alternative:** glue up two pieces of 4/4 walnut if 8/4 is scarce. Put the seam at the centerline, under the runway.
- **Blades and props:** trace the 1:1 template, bandsaw, then sand. A spindle sander and a drum on the drill press handle the twist and taper.
- **Cylinder rings:** a 10 W+ diode laser cuts 1/8 in walnut in 2–3 passes. A local maker space or Ponoko can also cut the sheet SVGs.

## 5. Filament

| Use | Filament | Est. |
|---|---|---|
| Propeller gearbox housing, spacers | PETG or PLA, dark bronze or black | $16–20/kg |
| Gears, radial pistons | Bambu PLA Silk+ Gold (or PETG for wear) | $20–25/kg |
| Radial crankcase + nose case | Bambu PLA Wood, Black Walnut | $16–25/kg |
| Aircraft | resin (best detail) or PLA, then Rub 'n Buff gold | small |

---

## Rough material cost per unit (estimates)

These assume batch buying of 10 units and **exclude laser-cut brass** (get a quote):

| | Propeller | Radial |
|---|---|---|
| Wood | ~$15 | ~$55 (includes 11 ring sheets) |
| Hardware + tube + knob + plaque | ~$30 | ~$40 |
| Filament + consumables | ~$5 | ~$8 |
| **Subtotal before brass** | **~$50** | **~$100** |
