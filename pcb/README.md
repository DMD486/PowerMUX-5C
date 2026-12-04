# PCB layout: PowerMUX 5C Solid State ATS, rev B

![top](render_top.png)

## Status

**Rev B. Built and working as rev A.** Rev A boards were built and the power failover has been tested extensively in
real use. Rev B (2026-12-04) changes only the LED resistor values and the silkscreen, applied to the routed rev A board by
`rev_b_update.py`; its copper, mask, paste, drill and outline Gerbers and its placement file are identical to rev A's.
Design checks: `powermux5c.kicad_pcb` is the finished board: `kicad-cli pcb drc
--severity-all --refill-zones` reports 0 violations, 0 warnings and 0 unconnected items (`drc.json`). Every part except the
four connectors is at least 2.5 mm from every edge. `fab/` holds the Gerbers/drill zip and the placement file (65 parts,
matching `../BOM_JLCPCB_SMT.csv`). JLC's DFM review and placement preview have been checked (including the `TDSON-8-1`
rotation offset for Q1/Q2, folded back into `export_jlc.py` and `fab/powermux5c_CPL.csv`).

## What's here

| File | What it is |
|---|---|
| `powermux5c.kicad_pcb` | KiCad 10 board (see Status). |
| `powermux5c.dsn` | Specctra export for the autorouter, written by `route_prep.py`. |
| `build_board.py` | Generates the unrouted board: placement, nets, outline, holes, power pours and silkscreen. |
| `route_prep.py` | Hand-routes everything that carries power or needs a set path, adds GND fan-out vias and temporary keep-outs, and exports the Specctra DSN. |
| `powermux5c.ses` | The Freerouting session the finished board was built from. |
| `drc.json` | The final DRC report. |
| `route_import.py` | Imports the autorouted session, removes the temporary keep-outs and refills the pours. |
| `route_finish.py` | Removes dangling autorouter stubs, adds GND stitching vias and makes sure every ground island is joined. |
| `export_jlc.py` | Writes `fab/` (Gerbers, drill, CPL) and refreshes the three renders (top, angled, bottom). |
| `make_logo_footprints.py` | Converts `../PowerMUX-5C-logo.png` and `../oshw-logo.webp` into silkscreen-only footprints in `ucg_parts.pretty/`. Run it with normal Python (needs Pillow) whenever a logo changes. |
| `rev_b_update.py` | Turns the routed rev A board into rev B without touching copper: LED resistor values, larger open-source-hardware logo, title moved down, back-side legend. Run with KiCad's Python; re-running it refreshes the silkscreen from `back_silk.py`. |
| `back_silk.py` | The rev B silkscreen (front title position, logo position, back-side legend), shared by `build_board.py` and `rev_b_update.py`. |
| `drcsum.py` | Prints a one-screen summary of a `kicad-cli pcb drc --format json` report. |
| `ucg_parts.pretty/` | Custom footprints: `TerminalBlock_2060-452_1x02_P4.00mm_SMD` (alarm terminal, from the HDGC drawing's PCB layout; origin at the body centre), `SOP-4_SL_4.4x3.9mm_P2.54mm` (ICPL-356, from its datasheet's recommended land) and the two logos. |

## Board

- **Size:** 60 × 50 mm, 2 layers, 1.6 mm, 1 oz copper, 3 mm corner radius.
- **Mounting:** 4 × M3 (3.2 mm) holes, 3.5 mm in from each corner.
- **Tallest part:** the 2060-452 push-in terminal at about 4.5 mm. The USB-C receptacles are 3.26 mm tall; nothing else is taller than about 2 mm.
- **Assembly:** every part is SMD on the top side, so JLC assembles the whole board.
- **Edge clearance:** JLC's assembly terms ask for 2.5 mm between a part's body and the board edge, so the conveyor can grip
  the board. Every part except the four connectors is at least 2.5 mm from every edge, so the board can ride on its **left and right**
  edges without rails.
  The **front and rear** edges carry the connectors, which overhang (USB-C) or reach (J4) the edge on purpose. If JLC's
  review asks for rails anyway, they must go on the left and right edges only.

| Edge | What's there |
|---|---|
| **Rear** (y = 0) | J1 IN A (x 13) and J2 IN B (x 47), USB-C. Per the HRO drawing, the PCB edge is 5.79 mm in front of the rear shell legs, so each receptacle's nose overhangs the edge by 0.99 mm. |
| **Front** (y = 50) | J3 OUT (USB-C, x 20), the LED row (A OK, B OK, OUT, red ALM, x 27.6–39.3), J4 push-in alarm terminal (poles at x 46.5 and 50.5, wire entries at the front edge). |
| **Left, near the front** | SW1 TEST, under the case's paperclip hole. |
| **Test pads** | TP1 VOUT and TP2 REF in the middle of the board, TP3 GND to the right of them (beside the optocoupler): 1.5 mm copper pads, labelled. |

**Power path**
- **Inputs:** each receptacle's VBUS pads open straight into a top-layer input pour (VIN_A, VIN_B) that runs to the MOSFET's source pins. The GND pads are tied to the receptacle's plated shell legs, which reach the bottom GND pour.
- **MOSFETs:** turned so the source pins face the input and the drain tab faces the front. Each MX74700T sits beside its MOSFET: the gate drive is a 0.4 mm trace about 2 mm long; ANODE runs to source pin 3 and CATHODE to the drain tab's corner as their own 0.3 mm sense traces.
- **Drain band:** a top-layer VOUT band (40 × 7.4 mm) joins both drains. It is the MOSFETs' heatsink and carries C3 and the logo.
- **To the output:** a solid 9 mm-wide VOUT strip on the **bottom** layer runs from under the drain band to just past J3's top-layer VOUT island (it ends at y 41, leaving the bottom layer near J3 free for signals). It is joined to the band by 14 vias (0.4 mm drill) and to the island by 14 more. Signals cross the strip on the top layer only.
- **USB-C CC pins:** each input CC pin drops through its own via to the bottom layer and on to its 5.1 kΩ Rd resistor near the rear edge. J3's CC pins run straight up to their 10 kΩ Rp resistors in the VOUT island.
- **Ground:** both layers are GND fill wherever there is no power copper. Every SMD GND pad has a fan-out via beside it (29 of them), and `route_finish.py` adds stitching vias.
- **Isolation:** a keep-out around J4 and the optocoupler's output side (everything right of x 41 and in front of y 30.1) keeps the alarm contact at least 2.7 mm from everything else. No vias are allowed inside it. Each pole's rear and front pads are joined by a 0.5 mm track under the terminal body.
- **Clearances:** 0.2 mm signal and power tracks; pours keep 0.4 mm from other nets.

**Silkscreen**
- Every component has a designator at 0.8 mm text height. `build_board.py` places them automatically, clear of pads, other silkscreen and every part body.
- The PowerMUX 5C logo is 18 × 2.6 mm on the drain band; the open-source-hardware logo is 6.6 × 7.0 mm at the rear centre
  (4.6 mm wide in rev A), with "Solid State ATS" and the revision line below it. Stitching vias stay off both logos.
- **Back (rev B):** a left-justified legend in 0.9–1.5 mm text: the title and revision, what each LED means, how the
  alarm contact works, and the licence (CERN-OHL-W v2, weakly reciprocal). The bottom has no parts; the legend runs over
  the ground and VOUT pours. Its position and line spacing keep every letter clear of the via holes, since a hole through
  a stroke breaks the letter.
- **Ratings:** IN A / IN B are marked 5V 5A at the rear corners, OUT 5V 5A at the front, and a block right of Q2 reads
  "5V ONLY / NO USB PD / IN: 5V 5A / OUT: 5V 5A / USE 5A CABLES". `route_finish.py` keeps stitching vias off it.
- The USB-C receptacles' outline lines that would run off the board edge are moved to the fab layer.

## Rebuilding the board

The board comes from scripts, so a placement change is made in `build_board.py` and the whole chain is re-run. **Re-running `build_board.py` discards all routing.** Use KiCad's Python (`%LOCALAPPDATA%\Programs\KiCad\10.0\bin\python.exe`) for the first five steps:

1. `python.exe build_board.py`
2. `python.exe route_prep.py powermux5c.dsn`
3. Autoroute with [Freerouting](https://github.com/freerouting/freerouting) 1.9 (Java 17):
   `java -jar freerouting-1.9.0.jar -de powermux5c.dsn -do powermux5c.ses -mp 100 -dct 0` (single-threaded: leave out `-mt`)
4. `python.exe route_import.py powermux5c.ses`
5. `python.exe route_finish.py`
6. `kicad-cli pcb drc --format json -o drc.json powermux5c.kicad_pcb`, then `python drcsum.py drc.json`. It should show 0 violations and 0 unconnected items.
7. `python export_jlc.py` (any Python 3)

With these exact scripts and settings Freerouting gives the same result every run, and the chain ends at 0 violations and 0
unconnected. Any change to placement or to `route_prep.py` changes what Freerouting does, so check the DRC every time.

**What `route_prep.py` lays by hand, and why.** Freerouting struggled on this board, so a few things are fixed before it runs:
- **Feeds from the power pours to the diagnostics** (VIN_A to R19, VIN_B to R23, and the VOUT links between the
  diagnostic parts). Freerouting treats the pours as planes and assumes everything of the same net is already joined
  through them, so it silently skips these.
- **Two GND links** (R24 and U3's GND pins to the main ground on the bottom layer). The autorouter's bottom-layer tracks
  tended to wall these pads' ground into small pockets. A GND track can't split the GND pour, so these links always hold.
- **OUTA from R14 to D8**, which Freerouting consistently failed.
- **Keep-outs:** 0.9 mm along every board edge (Freerouting doesn't see KiCad's 0.5 mm copper-to-edge rule) and under the
  three USB-C receptacles' metal shells.

`route_finish.py` joins any ground pocket left over: top islands with vias or pad stubs, bottom pockets with a via to a
top island of the main ground. It only adds a stitching via where it joins the main ground.

## Before ordering

- **Check JLC's placement preview.** The main README's ordering section lists each polarised part's orientation.
- **Check on the first board:** that USB-C plugs seat fully through the case walls.
- **JLC order number:** none. Choose "Remove Mark" (JLC's free default) when ordering.
