# Test Plan: Tray Liner Tools v1 (Small tray)

**Units under test:** Plug (A, used flat-sheet), Plug + pre-folded gusset liner (C), Tray Shoe ring (B), and **Control** (current method, by hand).
**Setup:** 3 Small trays, same parchment roll, a kitchen scale, a stopwatch, food colouring, whole milk, a freezer at −18 °C or colder, and a phone camera. Run each test on **3 trays per method** unless noted. Record everything in the log table below.

| # | Test | Procedure | PASS if |
|---|---|---|---|
| 1 | **Dry fit** | Tool in an empty tray, no paper. Check it seats on the floor without rocking, and look at the gap at all 4 corners and both long walls. B: ring on an empty tray; nest that tray into another. | A/C: sits flat (rock ≤ 0.5 mm at the ends), touches **nothing** on the rim, corner gap looks even all round. B: the upper tray sits **on the ring** (rock it: there must be a little play at the walls), and the ring does not pop off. |
| 2 | **Corner fit photos** | Form a liner, lift the tool, then photograph each corner straight down and at 45° with a ruler in frame. | Paper is within **1 mm** of the tray at the floor fillet along all 4 walls. No tears. No wrinkle or fold taller than 3 mm on the floor. Paper edge at least **2 mm above the planned fill line** all the way round. |
| 3 | **Release** | 10 presses per method. Lift the tool straight up at normal speed. | Paper never lifts more than **3 mm** with the tool. C: **0 of 10** events. A and B: **≤ 1 of 10**. No paper fibres or shiny spots on the tool. |
| 4 | **Water leak** | Fill to 12 mm with water plus a few drops of food colouring. Wait 15 min, gently tilt the tray 10° each way, then pour off and lift the liner. | **No dye** under the liner and none on the tray, 3 of 3 trays. Control expected to fail. |
| 5 | **Milk leak + freeze release** | Fill to 12 mm with whole milk. Freeze overnight. Then pull the frozen slab out by the liner. | Liner + slab come out by hand with **no milk frozen to the tray** and **no paper left stuck to the steel**, 3 of 3 trays. |
| 6 | **Time per tray** | Stopwatch from "paper in hand" to "tray ready to fill", 5 trays each: Control, A, C (count fold time separately), B, and B as a stack of 3. | The chosen method is **≥ 40% faster than Control** *and* passes tests 2, 4 and 5. Stretch goal: ≤ 15 s per tray, not counting C's fold time. |
| 7 | **10-cycle durability** | 10 cycles of: press with about 10 kg (lean on it over a bathroom scale) → freezer 1 h → dishwasher top rack, heated dry off (or a 60 °C hand wash) → dry. Measure before and after: overall length, width and diagonals, plus seam flatness. | No cracks, glue-joint failure or layer splits. Dimensions change **≤ 0.3 mm**. Still passes tests 1–3 afterwards. |
| 8 | **B only: retention and scratch** | 10 snap-on / pull-off cycles. Lift and set the tray 10 times with the ring on. Inspect the steel under a raking light at 30 cm. | Ring stays on through all 10 lifts and comes off **by hand, without tools**. No visible scratches on the steel. |

**Stop rule:** if a test fails, change one parameter before retesting (`clearance`, `floor_fillet_r`, `plan_corner_r`, `grip_interf`) and record the change. Most likely fixes: corners not reached → measure the fillet and plan radius; paper lifts with the tool → raise `clearance` to 0.55, deepen the grooves to 0.7 mm; ring falls off → raise `grip_interf` to 0.25.

## Log
| Date | Method | Tray # | Test | Result / measurement | Photo # | P/F | Notes / param change |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
