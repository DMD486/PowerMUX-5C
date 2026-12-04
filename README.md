# PowerMUX 5C: dual-input USB-C 5 V / 5 A redundant power board

![Assembled PowerMUX 5C board](photos/board_top.jpg)

**PowerMUX 5C** is a small open-hardware board (60 × 50 mm) that powers one **5 V USB-C** device from **two** USB-C power
bricks at once. If either brick fails, is unplugged or loses mains power, the other one carries the load with no
interruption. The device never reboots. LEDs, a flashing alarm light and an isolated alarm contact tell you which brick is
down.

It was designed for small network gear that runs from a fixed 5 V / 5 A USB-C supply, such as the UniFi Cloud Gateway Max
(rated 5 V / 5 A, 16.1 W maximum draw), but it works with any device that takes plain 5 V over USB-C without needing a USB
Power Delivery contract. Product names here only describe compatibility; this project is not affiliated with any of
those companies, and nothing on the board or the case carries a third-party brand.

> **Project status: built, tested and working.** Rev A boards have been built, and the power failover has been tested
> extensively in real use: losing either input switches the load to the other with no interruption. The 3D-printed case
> has been printed and fits. The files here are **rev B**, which changes only the four LED resistors' values and the silkscreen; the
> copper is identical to the tested rev A (see [Revision history](#revision-history)). Run the bring-up test below on each
> board you build.

**Contents:** [Photos](#photos) · [Why use it](#why-use-it) · [What the LEDs mean](#what-the-leds-and-the-alarm-contact-mean) ·
[How it works](#how-it-works) · [USB-C behaviour](#usb-c-behaviour-read-this-before-ordering) ·
[Having it made](#having-the-board-made) · [Cost](#cost-by-volume) · [Case](#3d-printed-case) ·
[Modifying it](#modifying-the-design) · [Files](#files) · [Revisions](#revision-history) · [Reference](#technical-reference) ·
[Licence](#licence)

## Photos

Rev A boards as built by JLCPCB, and the 3D-printed case.

| | |
|---|---|
| ![Assembled board, top view](photos/board_top.jpg) | ![Assembled board, angled view](photos/board_angle.jpg) |
| ![Board in the case base](photos/case_open.jpg) | ![Closed case, front: OUT and ALARM](photos/case_front.jpg) |
| ![Closed case, rear: IN A and IN B](photos/case_rear.jpg) | ![Case lid: LED windows, TEST and terminal release holes](photos/case_lid.jpg) |

The photos show rev A. Rev B looks the same except for the larger open-source-hardware logo, the title moved down below it,
and a printed legend on the back:

| Rev B top | Rev B back |
|---|---|
| ![Rev B top, rendered](pcb/render_top.png) | ![Rev B back with the LED, alarm and licence legend, rendered](pcb/render_bottom.png) |

## Why use it

A single power brick is the most common single point of failure in a small network rack. With PowerMUX 5C:

- **No downtime when a brick dies.** Each input has its own *ideal diode*: a controller chip that drives a MOSFET as a
  near-perfect one-way switch. The healthy brick takes over in microseconds and a dead or shorted brick can never pull the
  output down.
- **UPS plus mains.** Plug one brick into a UPS and the other straight into the wall, or into two different circuits.
  Either can drop out and the device stays up.
- **Almost no power loss.** The voltage drop across the board is about 40 mV at 3.2 A (a Schottky diode would lose about
  0.4 V and run hot). The MOSFETs dissipate at most 0.16 W at the full 5 A.
- **You can see and monitor what failed.** Green LEDs show each input's state, a red LED flashes when either input is down,
  and an **isolated alarm contact** can be wired to a UPS network card, an alarm panel or any GPIO input. Everything clears
  by itself when the brick comes back.
- **Fully machine-assembled.** Every part is surface-mount, including the three USB-C sockets and the push-in alarm
  terminal, so JLCPCB builds complete boards. There's nothing to hand-solder.
- **Cheap.** About $6.50 per board for 10 boards, falling to about $4 per board at 100 (see [Cost](#cost-by-volume)).
- **Small.** 60 × 50 mm; the optional 3D-printed case is 65.0 × 54.4 × 16.6 mm.
- **Open and scripted.** KiCad 10 board, scripts that regenerate it, Gerbers, BOM, placement file, a parametric OpenSCAD
  case and a fit check, all under the CERN-OHL-W open-hardware licence.

## What the LEDs and the alarm contact mean

There are four LEDs along the front edge, next to the output socket. The case lid labels them **A**, **B**, **O** and **A**
(alarm).

| LED | Colour | Meaning |
|---|---|---|
| **A** (D4) | Green | Input A is present and at least 4.4 V |
| **B** (D5) | Green | Input B is present and at least 4.4 V |
| **O** (D6) | Green | The output is powered (either input is feeding it) |
| **A** alarm (D7) | Red, flashing | At least one input is missing or below 4.4 V |

| Situation | Green A | Green B | Green O | **Red** | **Alarm contact (J4)** |
|---|---|---|---|---|---|
| Both bricks ≥ 4.4 V (normal) | on | on | on | **off** | **closed** |
| Brick A missing, dead, unpowered or below 4.4 V | **off** | on | on | **flashing** | **open** |
| Brick B missing, dead, unpowered or below 4.4 V | on | **off** | on | **flashing** | **open** |
| The brick recovers above ~4.6 V (e.g. mains returns) | on | on | on | **off**, by itself | **closed**, by itself |
| TEST button held down | **off** | on | on | **flashing** | **open** |
| Both bricks sagging below 4.4 V, device still running | off | off | on | **flashing** | **open** |
| Both bricks down (the device is off too) | off | off | off | off | **open** |

- **Thresholds:** an input is flagged at **4.38 V falling** and clears at **4.62 V rising**. 4.4 V is USB's minimum at
  the device end of a cable. The 0.24 V gap (hysteresis) stops the LEDs flickering. With 1 % resistors and the ±0.5 %
  reference, the trip point falls between 4.31 and 4.46 V and the clear point between 4.55 and 4.69 V.
- **Glitch filter:** a 6.5 ms filter ignores spikes and brief glitches; real dropouts are still caught.
- **Red LED timing:** it starts flashing about 1 s after a fault, then flashes for 0.14 s about 1.3 times a second, and
  stops within about 50 ms of recovery.
- **TEST button:** pressing it (with a paperclip, through the case lid) makes input A read as failed while power keeps
  flowing normally, so you can check the LEDs and your alarm wiring at any time.
- **LED brightness:** the green LEDs run at about 0.25 mA through 10 kΩ (R7–R9) and the red one at about 2 mA peak
  through 1.5 kΩ (R10). Rev A used 2.2 kΩ and 510 Ω, which were brighter than needed (see
  [Revision history](#revision-history)). To change the brightness, change only those resistors: nothing else in the
  circuit depends on them. Lower values are brighter.
- **What it can't detect:** a failed MOSFET on the board. If one fails open, power still flows through its built-in diode,
  warmer and with about 0.4 V more drop. If one fails shorted and its brick then dies, the dead input is back-fed and
  still reads as present.

### The alarm contact (J4)

J4 is the output transistor of an optocoupler, isolated from the board (3.75 kV).

- **Closed = OK. Open = alarm.** It is fail-safe: it also opens if the board loses all power.
- **Polarity:** J4.1 = collector (+), J4.2 = emitter (−). Connect J4.1 to your monitor's sensing input and J4.2 to its
  common. Set the monitor to alarm when the input goes **open**.
- **Ratings:** 80 V and 50 mA maximum. The optocoupler's LED runs at about 2.4 mA and its current transfer ratio is
  200–400 %, so the contact can sink at least about 3 mA. That suits UPS network-card dry-contact inputs, alarm panels
  and GPIO with a pull-up.
- **The terminal** is a push-in type (HDGC 2060-452, the same footprint and wire entry as the WAGO 2060-452). The wire goes
  in from the front edge.
  - **To connect:** push a stripped wire straight in; no tool is needed for solid or ferruled wire.
  - **To release:** press the button on top of that pole with a small screwdriver (through the holes in the case lid),
    then pull the wire out.
  - **Wire:** the WAGO 2060 takes 0.2–0.75 mm² (24–18 AWG) solid, stranded with a ferrule, or fine-stranded wire,
    stripped 5–6 mm. HDGC's drawing gives no wire range, so check the first board with your wire.

#### Checking and connecting the contact

J4 is the output of an optocoupler (a transistor switched by light), not a relay contact. It is polarity-sensitive, and a
meter doesn't read it the way it reads a switch.

- **Meter readings:** with the red probe on J4.1 (+), a closed contact usually reads somewhere around 50–150 Ω on the
  resistance range. With the probes reversed it reads open. Many continuity beepers need under about 30–50 Ω, so they may
  not beep. That is normal: the transistor holds about 0.1–0.2 V across itself, whatever the current.
- **The best meter test:** use diode mode, red probe on J4.1. It should read about 0.1–0.2 V when closed (both inputs OK)
  and OL when open (an input down, the TEST button held, or no power).
- **What it works with:** inputs that supply their own small voltage through a pull-up and sense the contact pulling it
  low. That covers UPS network-card dry-contact inputs, alarm panels, PLC inputs and GPIO pins with a pull-up. J4 sinks at
  least 3 mA at well under 0.4 V, which those inputs read as closed.
- **Wiring:** J4.1 goes to the input terminal and J4.2 to the input's ground or common. If the input never changes state,
  check the polarity first.
- **What it isn't suitable for:** inputs that run the contact on AC, sense it in both directions, need more than about
  3 mA, or switch more than 80 V. Use an interposing relay for those.
- **UniFi SuperLink Relay (USL-Relay):** its I1/I2 inputs are dry-contact inputs that read open or shorted to ground, which
  suits J4. Connect J4.1 to I1 (or I2) and J4.2 to the relay's GND. Set the input to alarm when it **opens** (a normally
  closed sensor). Ubiquiti doesn't publish the input's pull-up voltage or current, so check the first installation: with
  it wired and powered, J4 should measure under about 0.4 V while the board is healthy, and pressing TEST should change
  the input's state.
- **Alarm settings in general:** J4 is closed while everything is OK and opens on any fault, including total power loss.
  Configure your monitor for a normally closed contact.

## How it works

![schematic](schematic.png)

**Power path.** Each USB-C input (J1 = IN A, J2 = IN B, on the rear edge) feeds its own ideal-diode circuit: an
**MX74700T** controller (a pin-compatible equivalent of TI's LM74700) driving an **Infineon BSC0906NS** 30 V, 4.5 mΩ
N-channel MOSFET. The two MOSFET drains join on the output, which goes to J3 (OUT) on the front edge.

- Each controller is powered from its own input, and its charge pump holds the MOSFET's gate about 12 V above the source.
- While current flows forward, the controller regulates the MOSFET's drop to about 20 mV. If current tries to flow
  backward (into a dead or shorted brick), it turns the MOSFET off in about 0.45 µs.
- **Which brick carries the load:** the one with the higher voltage at the board. If the two are closer than their cables'
  voltage drop (a 1 m 5 A cable is about 0.06 Ω, so about 0.2 V at 3.2 A), they share the load, each settling where the
  voltages at the board match. Two bricks of the same model often share at full load. When one dies, the other takes over
  without a gap; for the few microseconds the MOSFET's gate takes to charge, its built-in diode carries the current.
- **Both bricks must be sized for the full load.** They may share it while both run, but either one must carry it all
  when the other fails.
- **Protection:** a 6.0 V TVS diode on each input and on the output clamps plug-in and switch-off spikes. There are no
  fuses; the bricks' own overcurrent protection covers faults. USB-C plugs can't be reversed, so there is no
  reverse-polarity case to handle.

**Diagnostics.** Everything runs from the 5 V output, so the surviving brick keeps the monitoring alive. The whole circuit
draws about 7 mA.

1. **Reference:** U6 (CJ431, ±0.5 %) makes a precise 2.495 V reference.
2. **Detectors:** U5 (LM393 dual comparator) compares a divided-down copy of each input against the reference. Each
   comparator output is high when its input is OK and low when it is below 4.4 V.
3. **Green LEDs:** each green input LED is fed from the output through a resistor. When its detector goes low, a small
   diode pulls the LED's anode down to about 0.8 V and the LED goes out. The output LED is simply on whenever the output
   is powered.
4. **Fault line:** two more diodes form a wired OR: if either detector goes low, the shared fault line goes low.
5. **Flasher:** half of U3 (a second LM393) is wired as an oscillator that is held stopped while the fault line is high.
   On a fault it runs and switches the red LED through a 2N7002 MOSFET.
6. **Alarm driver:** the other half of U3 drives the optocoupler (U4, ICPL-356). While both inputs are healthy the
   optocoupler's LED is on and J4 is closed; on a fault, or with no power at all, it goes off and J4 opens.

The [technical reference](#technical-reference) below has every component value, the full pin-level netlist and the
design calculations.

## USB-C behaviour (read this before ordering)

- **Inputs are plain USB-C sinks.** CC1 and CC2 each have 5.1 kΩ to ground, which is what every USB-C brick waits for
  before turning its 5 V on. The board never negotiates USB Power Delivery, so a PD charger only ever supplies 5 V.
- **How much current a brick gives:** without PD, a USB-C brick only promises what its own CC pull-up advertises: 3 A at
  most for a standard charger. A brick made for a 5 V / 5 A device (such as the one that ships with the UCG-Max) may
  supply more. The UCG-Max's maximum draw of 16.1 W is about 3.2 A, so **use bricks rated 5 V / 5 A**, or check that a
  3 A brick is enough for your device's real draw.
- **The output is a 3 A USB-C source.** CC1 and CC2 each have 10 kΩ to the output, the standard "3.0 A" advertisement.
  That is the most USB-C can advertise without PD. The hardware carries 5 A; it simply can't *advertise* more than 3 A.
- **Devices that insist on PD won't get full power.** If a device needs a PD contract before drawing full power, this
  board can't provide one. The bring-up test includes a full-load check with the real device.
- **The output is always on.** Unlike a USB-C charger, the output doesn't wait to see a device before switching on.
  Plug only the powered device into OUT. Never connect OUT to a charger or a laptop.
- **Cables:** use **5 A-rated (e-marked) USB-C cables** for both inputs and the output, and keep the output cable short.
  A 1 m 5 A cable drops about 0.2 V at 3.2 A; a 0.3 m cable about 0.07 V.
- **Brick voltage:** 4.75–5.5 V. The TVS diodes start conducting at 6.67 V.

## Having the board made

The repository has everything JLCPCB needs to make **fully assembled** boards. Other assembly houses can use the same
Gerbers; the BOM and placement file are in JLC's format and the LCSC part numbers are JLC-specific.

### Files to upload

| Upload | File |
|---|---|
| Gerber | [`pcb/fab/powermux5c_gerbers.zip`](pcb/fab/powermux5c_gerbers.zip) |
| BOM | [`BOM_JLCPCB_SMT.csv`](BOM_JLCPCB_SMT.csv) |
| CPL (placement) | [`pcb/fab/powermux5c_CPL.csv`](pcb/fab/powermux5c_CPL.csv) |

### Step by step at JLCPCB

1. Go to JLCPCB's online quote and upload the Gerber zip. It reads the size (60 × 50 mm) and the 2 layers.
2. **PCB options:** FR-4, 2 layers, 1.6 mm, 1 oz copper, **lead-free HASL** (JLC's page defaults to OSP). **Mark on PCB:
   Remove Mark** (free; JLC adds no order number). Leave everything else at the defaults.
3. **PCB Assembly:** turn it on. **Economic**, **top side**, choose your quantity, and set **Confirm Parts Placement**
   to yes.
4. Upload the **BOM** and **CPL** files when asked. All 26 BOM lines should match a part in stock; if one is out of
   stock, see [Substitutes](#substitutes).
5. **Check the placement preview: check every polarised part before paying.** The placement file already includes JLC's
   rotation corrections, but always check:

   | Part | On the board |
   |---|---|
   | J1, J2 (USB-C, rear) | Opening faces the rear edge; the 16 pads face into the board. |
   | J3 (USB-C, front) | Opening faces the front edge. |
   | U1, U2 (MX74700T, SOT-23-6) | Pin 1 (VCAP) is top-left; pins 4–6 face the MOSFET. |
   | U3, U5 (LM393, SOIC-8) | Pin 1 is at the top-left (silkscreen dot). |
   | U4 (ICPL-356) | Pin 1 (LED anode) is at the top-right, toward R17. Its output pins face J4. |
   | U6 (CJ431), Q3 (SOT-23) | The single pin (pin 3) faces right. |
   | Q1, Q2 (BSC0906NS, TDSON-8) | Source pins and the gate face the rear (toward the USB-C input); the drain tab faces the front. The gate is the left-most pin. |
   | D1, D2 (SOD-123FL) | The cathode band faces left (the input pour). |
   | D3 (SOD-123FL) | The cathode band faces right (the output island). |
   | D8–D13 (1N4148W) | The cathode band is on the left. |
   | D4–D7 (LEDs) | The cathode is on the left. |
   | J4 (2060-452 terminal) | The wire entries face the front edge; the small rear tails sit on the pads nearest the optocoupler. |

6. **Customs/product description** (asked at checkout): "Circuit Control", HS code 853890 is a reasonable fit.
7. **Edge rails:** every part except the four connectors is at least 2.5 mm from every edge, so no rails are needed. The
   USB-C sockets overhang the front and rear edges on purpose. If JLC's engineers ask for rails anyway, ask for them on the
   **left and right edges only**: a rail on the front or rear would hit the sockets.

### Bring-up test (per board)

1. **Before power:** look the board over; measure output–GND and each input–GND at the sockets (no short). J4 should read
   open.
2. **Brick A only:** green A and O on, green B off; red starts flashing after ~1 s; J4 open; the output is about 0.02 V
   below input A; input B's socket reads near 0 V (no back-feed).
3. **Brick B only:** the mirror image of step 2.
4. **Both bricks:** A, B and O on, red off, **J4 closed**. At the test pads: REF (TP2) reads 2.47–2.52 V; the output
   (TP1) reads the brick voltage minus about 0.02 V.
5. **Press and hold TEST:** green A goes off, red flashes and J4 opens. Release it: everything clears.
6. **Threshold check (optional, adjustable bench supply on input A through a USB-C breakout):** lower it: green A goes off
   at 4.3–4.46 V; raise it: back on at 4.55–4.69 V.
7. **With the device running:** unplug A, plug it back in, then unplug B. The device must not reboot. The alarm must
   follow and clear on its own.
8. **Full-load check with the real device:** run it at its heaviest load (for the UCG-Max, all ports busy) for an hour.
   Check that it never browns out, that Q1/Q2 and the sockets stay under ~15 °C above room temperature, and that the
   output at TP1 stays above 4.75 V.

## Cost by volume

Fully assembled boards from JLCPCB, in US dollars, before shipping and import duties. PCB prices are from JLC's online
quote (2-layer, 60 × 50 mm, 1.6 mm, lead-free HASL, standard build time) on 2026-12-03; the 10-board column is a complete
JLC assembly quote for this design.

| | 5 boards | 10 boards | 50 boards | 100 boards | 1,000 boards |
|---|---|---|---|---|---|
| Bare PCBs | $5.20 | $6.20 | $20.10 | $31.30 | $232.70 |
| Assembly setup, stencil, placement check, nitrogen reflow | $11.23 | $11.23 | $11.23 | $11.23 | $11.23 |
| Extended-part loading fees (4 × $3.09) | $12.36 | $12.36 | $12.36 | $12.36 | $12.36 |
| Components (~$3.19 per board, 65 parts) | $15.95 | $31.87 | $159.50 | $319.00 | $3,190.00 |
| Soldering (~$0.37 per board) | $1.83 | $3.66 | $18.30 | $36.60 | $366.00 |
| **Total** | **$46.57** | **$65.32** | **$221.49** | **$410.49** | **$3,812.29** |
| **Per board** | **$9.31** | **$6.53** | **$4.43** | **$4.10** | **$3.81** |

- **Components dominate** above about 20 boards. The figures above use the 10-board part prices; LCSC's quantity price
  breaks bring them down at 100 and 1,000, so treat those columns as upper limits.
- **Fixed costs per order** (setup, stencil, loading fees, about $24) are why small orders cost more per board.
- **Shipping** to the US was quoted at about $25 by UPS for a small order. Import duties depend on your country.
- **Very large orders:** JLC may ask for Standard rather than Economic assembly above a few hundred boards (higher setup
  fee, small effect per board). Always check JLC's quote, as prices change.
- **Case:** about 27 g of PETG for the base, lid and four light pipes (roughly $0.60 of filament), plus four M3 × 12 cap
  screws and four M3 heat-set inserts.

## 3D-printed case

| | |
|---|---|
| ![Closed case, front](photos/case_front.jpg) | ![Board in the case base](photos/case_open.jpg) |

[`case/`](case/) has a parametric OpenSCAD case (base, lid and four light pipes), ready-to-print STLs and a fit check
that tests the case against the real KiCad board model. It is 65.0 × 54.4 × 16.6 mm, prints without supports on a
standard 0.4 mm nozzle (for example a Bambu Lab A1 mini) and uses four M3 × 12 cap screws into heat-set inserts, which
clamp both the board and the lid. The labels are engraved, so a single-colour printer is enough. See
[`case/README.md`](case/README.md) for printing and assembly.

## Modifying the design

Everything is meant to be changed:

- **Board:** [`pcb/`](pcb/) has the KiCad 10 board and the Python scripts that generate, route and export it. Open
  `pcb/powermux5c.kicad_pcb` in KiCad to edit by hand, or change placement in `build_board.py` and re-run the chain
  described in [`pcb/README.md`](pcb/README.md) (build → hand-routed power paths → Freerouting → clean-up → DRC → JLC export).
- **Schematic:** `schematic.svg` / `schematic.png` are drawn by `tools_gen_schematic.py`; the pin-level netlist below is the
  authoritative connection list.
- **Case:** every dimension is a parameter at the top of `case/powermux5c_case.scad`; run `case/fit_check.py` after a change.
- **Easy tweaks:** LED brightness (R7–R10, see above); the alarm threshold (the 12 kΩ / 15 kΩ input dividers R19/R20 and
  R23/R24); the flash rate (R15, R16, C9).

### Substitutes

- **TI LM74700-Q1** (C2941042) drops straight onto the MX74700T footprint if you prefer it (about $2.09 at JLC instead of
  $0.41).
- **Genuine WAGO 2060-452/998-404** (C2765055, about $0.34) fits the alarm terminal's footprint.
- Basic resistors and capacitors can be swapped for any equivalent 0805 part of the same value and rating.

## Files

| File | What it is |
|---|---|
| `README.md` | This document |
| `index.html` | The project web page (GitHub Pages) |
| `schematic.svg` / `schematic.png` | Schematic drawing |
| `tools_gen_schematic.py` | Script that regenerates `schematic.svg` |
| `BOM_JLCPCB_SMT.csv` | Bill of materials in JLCPCB's upload format (26 lines, 65 parts) |
| `pcb/` | KiCad 10 board, generation and routing scripts, custom footprints, DRC report. See [`pcb/README.md`](pcb/README.md) |
| `pcb/fab/` | Gerber/drill zip and placement (CPL) file for JLCPCB, written by `pcb/export_jlc.py` |
| `case/` | OpenSCAD case, printable STLs, fit check and renders. See [`case/README.md`](case/README.md) |
| `photos/` | Photos of the built rev A boards and the printed case (metadata removed) |
| `datasheets/INDEX.md` | Links to every part's datasheet and the footprint checks made against them |
| `PowerMUX-5C-logo.png`, `oshw-logo.webp` | Board logo and the open-source-hardware logo (both on the silkscreen) |
| `LICENSE` | CERN Open Hardware Licence v2, weakly reciprocal |

## Revision history

| Rev | Changes | Why |
|---|---|---|
| **B** (current files) | **LED resistors:** R7–R9 (green) 2.2 kΩ → 10 kΩ; R10 (red) 510 Ω → 1.5 kΩ. **Front silkscreen:** open-source-hardware logo 4.6 → 6.6 mm wide; "Solid State ATS" and the revision line moved down below it. **Back silkscreen:** new legend explaining each LED, the alarm contact and the licence. | On the built rev A boards the LEDs were much brighter than needed: rev B's greens look roughly 40–50 % dimmer and the red roughly 30–40 % dimmer. The new values are already on the board (R5/R6 and R17/R18), so the BOM drops from 28 to 26 lines. The silkscreen changes make the board explain itself without the README. **No copper changes:** the board was not re-routed; the copper, solder mask, paste, drill and outline Gerbers and the placement file are identical to rev A. |
| **A** | First release. | Built and tested; power failover tested extensively in real use. |

The rev B board file was made from the routed rev A board by `pcb/rev_b_update.py`, which changes only the values and the
silkscreen. `pcb/build_board.py` also has the rev B values and silkscreen, for anyone who rebuilds and re-routes the board.

## Technical reference

### Diagnostics in detail

**Supply.** Everything runs straight from VOUT (≈ 5 V). The total load is about 7 mA (≈ 35 mW). Each MX74700T draws
another 0.3 mA from its own input.

**Reference.** U6 (CJ431, ±0.5 %) is a 2.495 V shunt reference biased by R18 (1.5 kΩ, 1.3–1.7 mA).
- It feeds both detectors and the alarm comparator.
- No capacitor on this node: TL431-type references can oscillate with certain capacitor values.

**Detectors (U5, LM393).** Each input has its own divider: 12 kΩ over 15 kΩ (R19/R20, R23/R24).
- The divider puts 2.83 V on the comparator's + input at 5.1 V. The reference sits on the − input.
- R21/R25 (220 kΩ) feed back from each output to give the 0.24 V hysteresis.
- C10/C11 (1 µF) with the divider's 6.5 kΩ make the 6.5 ms glitch filter.
- Each divider draws 0.19 mA. It also acts as the input's bleed: an unplugged input sits within 0.1 V of ground (the
  MX74700's CATHODE leakage is ≤ 2 µA).
- **Outputs:** open-collector with 47 kΩ pull-ups (R22/R26). High = input OK. Low = input bad.

**Green input LEDs (D4/D5).**
- Each LED is fed from VOUT through 10 kΩ (~0.25 mA; 2.2 kΩ and ~1 mA in rev A).
- When its detector output goes low, D9/D10 pull the LED's anode down to ~0.8 V, below the LED's turn-on voltage (2.6 V),
  so it goes off.
- The 1N4148W stops a *healthy* channel's LED from being dragged down by the shared fault line.

**Fault line (FAULT_OK).** R27 (47 kΩ) pulls it up. D11/D12 pull it low if *either* detector output is low (wired OR).
- **High (both OK):** FAULT_OK lifts the timing capacitor (CT, C9) to ~4.4 V through D13. That holds the flasher (U3A)
  stopped, with its output low, so the red LED is off.
- **Low (fault):** D13 releases CT and the flasher runs.
- **Simulated flasher timing:** 140 ms on, 610 ms off. It is set by resistor ratios and one RC, so it hardly changes
  between 4.5 and 5.25 V.

**Comparator input range.** CT and FAULT_OK sit above the LM393's input range (Vcc − 1.5 V) while the board is healthy.
That's acceptable: TI and onsemi specify a correct output as long as the other input stays within range, and NODE_F
(≤ 0.63 × VOUT) and REF both do. The detector inputs stay below 3.1 V even with a 5.5 V input.

**Alarm driver (U3B).**
- Compares FAULT_OK on its − input against REF (2.495 V) on its + input.
- **Healthy:** FAULT_OK ≈ 5 V, so the output is low, the optocoupler's LED is on (about 2.4 mA via R17, 1.5 kΩ) and
  **J4 is closed**.
- **Fault:** FAULT_OK ≈ 0.7 V, so the output is off and **J4 is open**.

**Red LED.** U3A drives Q3 (2N7002), which draws D7's current from VOUT through R10 (1.5 kΩ; 510 Ω in rev A).
- U3A's output rises to about 3.7–4.0 V through R11 (47 kΩ), well above the 2N7002's 2.5 V maximum threshold.
- D7 is a KT-0603R. It runs at **about 2 mA peak (10 % of rating)** and about 0.4 mA average.

**SW1 TEST.**
- Shorts input A's detector input (SENA) to ground. Input A then reads as failed for as long as the button is held, while
  power keeps flowing normally.
- Releasing it clears everything within ~7 ms of detection plus the red LED's stop time.

### Netlist (pin-level)

Use this to enter the schematic in EasyEDA or KiCad. It lists only the pins the circuit uses.

| Part | Pin-out |
|---|---|
| MX74700T (SOT-23-6) | 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE (the same as TI's LM74700-Q1 DBV) |
| BSC0906NS (PG-TDSON-8) | 1–3 S, 4 G, 5–8 + tab D |
| TYPE-C-31-M-12 | A4/A9/B4/B9 VBUS, A1/A12/B1/B12 + shell GND, A5 CC1, B5 CC2; D+/D− and SBU unconnected |
| LM393 (SOIC-8) | 1 OUTA, 2 IN−A, 3 IN+A, 4 GND, 5 IN+B, 6 IN−B, 7 OUTB, 8 VCC |
| 1N4148W (SOD-123) | 1 cathode (band), 2 anode |
| 2060-452 terminal | two pads per pole (rear and front), joined on the board; pin 1 on the right seen from the front |
| ICPL-356 (SOP-4) | 1 anode, 2 cathode, 3 emitter, 4 collector |
| 2N7002 (SOT-23) | 1 G, 2 S, 3 D |
| CJ431 (SOT-23) | 1 REF, 2 CATHODE, 3 ANODE; REF tied to cathode |

| Net | Connections |
|---|---|
| **VIN_A** | J1 VBUS, C1.1, D1.K, C5.1, R19.1, Q1.S, U1.6 (ANODE), U1.3 (EN) |
| **VIN_B** | J2 VBUS, C2.1, D2.K, C6.1, R23.1, Q2.S, U2.6, U2.3 |
| CC1_A / CC2_A | J1.A5–R1.1 / J1.B5–R2.1 (R1, R2 5.1 kΩ to GND) |
| CC1_B / CC2_B | J2.A5–R3.1 / J2.B5–R4.1 (R3, R4 5.1 kΩ to GND) |
| GATE1 / GATE2 | Q1.G–U1.5 / Q2.G–U2.5 |
| VCAP1 / VCAP2 | C5.2–U1.1 / C6.2–U2.1 |
| **VOUT** | Q1.D, Q2.D, U1.4, U2.4, C3.2, C4.2, D3.K, J3 VBUS, R5.2, R6.2, TP1, R7.2, R8.2, R9.2, R10.2, R11.2, R12.2, R17.2, R18.2, R22.2, R26.2, R27.2, C7.2, C8.2, U3.8, U5.8 |
| CC1_OUT / CC2_OUT | J3.A5–R5.1 / J3.B5–R6.1 (R5, R6 10 kΩ to VOUT) |
| REF | R18.1, U6.1, U6.2, U5.2, U5.6, U3.5, TP2 |
| SENA | R19.2, R20.2, R21.1, C10.2, SW1.1, U5.3 |
| SENB | R23.2, R24.2, R25.1, C11.2, U5.5 |
| DETA | U5.1, R22.1, R21.2, D9.K, D11.K |
| DETB | U5.7, R26.1, R25.2, D10.K, D12.K |
| LEDA / LEDB | R7.1, D4.A, D9.A / R8.1, D5.A, D10.A |
| LED_OUT | R9.1, D6.A |
| FAULT_OK | R27.1, D11.A, D12.A, D13.A, U3.6 |
| NODE_F | U3.3, R12.1, R13.2, R14.1 |
| OUTA | U3.1, R11.1, R14.2, R15.2, D8.A, Q3.G |
| CT | U3.2, R15.1, R16.1, C9.2, D13.K |
| D8K | D8.K, R16.2 |
| OUTB | U3.7, U4.2 |
| OPTO_A | R17.1, U4.1 |
| LEDR / LEDR_K | R10.1–D7.A, D7.K–Q3.D |
| ALM_C / ALM_E | U4.4–J4.1, U4.3–J4.2 (isolated; **not** connected to GND) |
| **GND** | J1/J2/J3 GND + shells, R1.2, R2.2, R3.2, R4.2, C1.2, C2.2, C3.1, C4.1, C7.1, C8.1, C9.1, C10.1, C11.1, D1.A, D2.A, D3.A, D4.K, D5.K, D6.K, R13.1, R20.1, R24.1, TP3, U1.2, U2.2, U3.4, U5.4, U6.3, Q3.S, SW1.2 |

### Design calculations: power path

| Item | At 3.2 A (UCG-Max maximum) | At 5 A |
|---|---|---|
| USB-C contacts, per socket (4 VBUS + 4 GND contacts in parallel, ≤ 40 mΩ each) | ≤ 64 mV, ≤ 0.2 W | ≤ 0.1 V, ≤ 0.5 W |
| MOSFET (4.5 mΩ, ~6.3 mΩ hot; regulated to 20 mV at light load) | 20 mV, 64 mW | 23–32 mV, 0.16 W |
| Copper (≥ 4 mm pours and the 9 mm bottom strip) | < 10 mV | < 15 mV |
| **Board total, input plug to output plug** | **≈ 40 mV typical, ≤ 0.16 V worst** | **≈ 60 mV typical, ≤ 0.25 V worst** |

The worst case assumes every contact at the USB-C specification's limit; real contacts are usually a few mΩ. Add the
cables: about 0.2 V for a 1 m 5 A cable at 3.2 A.

- **MOSFETs:** below ~4.4 A the MX74700 holds the drop at ~20 mV by easing the gate; above that the drop is I × R. The
  MOSFET dissipates at most 0.16 W at 5 A: a few °C on the drain copper.
- **Switchover:** the backup MOSFET's built-in diode carries the load for a few µs while its gate charges (the MX74700
  sources 11 mA into ~13 nC).
- **MX74700T ratings:** operating range 4–90 V (3.9 V start-up), absolute maximum ±100 V on ANODE. The charge pump needs
  ≥ 10 × the MOSFET's Ciss: 100 nF against 10 × 1.2 nF. Quiescent current 0.3 mA each.

### Bill of materials

Prices and stock from JLCPCB's parts library on 2026-11-10. **Basic** parts have no loading fee; **Promotional
Extended** parts have none in Economic assembly; **Extended** parts cost a loading fee of about $3 per unique part.

| Ref | Part | LCSC # | JLC type | Unit $ |
|---|---|---|---|---|
| U1, U2 | Wuxi Maxinmicro MX74700T ideal-diode controller | C22468156 | Extended | 0.41 |
| Q1, Q2 | Infineon BSC0906NS, 30 V, 4.5 mΩ | C534384 | Extended | 0.36 |
| J1, J2, J3 | Korean Hroparts TYPE-C-31-M-12 USB-C receptacle, 16-pin, 5 A | C165948 | Extended | 0.19 |
| J4 | HDGC 2060-452-HDGC push-in terminal, 2-pole, 4 mm, SMD (WAGO 2060-452 footprint) | C55251566 | Extended | 0.24 |
| U4 | ISOMICRON ICPL-356-50CEAXW optocoupler | C42432283 | Promo Extended | 0.067 |
| D1–D3 | SMF6.0A TVS | C19077499 | Promo Extended | 0.032 |
| U3, U5 | onsemi LM393DR2G | C7955 | **Basic** | 0.059 |
| U6 | CJ431 2.495 V reference | C3113 | **Basic** | 0.039 |
| Q3 | 2N7002 | C8545 | **Basic** | 0.017 |
| D8–D13 | 1N4148W | C81598 | **Basic** | 0.012 |
| D4–D6 | KT-0805G green | C2297 | **Basic** | 0.016 |
| D7 | KT-0603R red | C2286 | **Basic** | 0.008 |
| SW1 | TS-1187A-B-A-B tactile switch | C318884 | **Basic** | 0.022 |
| C1–C3, C5–C8 | 100 nF 50 V 0805 | C49678 | **Basic** | 0.015 |
| C4 | 10 µF 25 V 0805 | C15850 | **Basic** | 0.032 |
| C9–C11 | 1 µF 50 V 0805 | C28323 | **Basic** | 0.028 |
| R1–R4 | 5.1 kΩ | C27834 | **Basic** | 0.006 |
| R5–R9 | 10 kΩ | C17414 | **Basic** | 0.003 |
| R11, R22, R26, R27 | 47 kΩ | C17713 | **Basic** | 0.007 |
| R12–R14 | 100 kΩ | C149504 | **Basic** | 0.006 |
| R15 | 1 MΩ | C17514 | **Basic** | 0.004 |
| R16 | 150 kΩ | C17470 | **Basic** | 0.005 |
| R10, R17, R18 | 1.5 kΩ | C4310 | **Basic** | 0.003 |
| R19, R23 | 12 kΩ | C17444 | **Basic** | 0.003 |
| R20, R24 | 15 kΩ | C17475 | **Basic** | 0.004 |
| R21, R25 | 220 kΩ | C17556 | **Basic** | 0.003 |

All resistors are 0805 1 %. There are **four loading fees per order**: MX74700T, BSC0906NS, the USB-C receptacle and the
alarm terminal. Making the terminal SMD costs one loading fee (about $3), which is cheaper than having JLC hand-solder a
through-hole terminal ($3.58 per order on top of that part's own loading fee).

**Why the MX74700T and not TI's LM74700-Q1:** they share the pin-out and the 20 mV / −11 mV regulation scheme, and the
MX74700T is rated to 100 V instead of 65 V. JLC lists TI's part at about $2.09; the MX74700T is $0.41.

### PCB layout rules

1. **Stack-up:** 2 layers, 1 oz copper, 1.6 mm thick. Both layers are GND fill wherever there's no power copper,
   stitched with vias. The bottom layer carries a 9 mm-wide VOUT strip from the drain band to the output's top-layer island.
2. **Power copper.** At 5 A on 1 oz outer copper: 2.5 mm ≈ 10 °C rise, 4 mm ≈ 5 °C. Every power path is a pour at least
   4 mm wide; the drain band is 7.4 mm.
3. **MX74700 placement:** right beside its MOSFET, GATE pin facing the MOSFET's gate. ANODE and CATHODE run as their **own
   thin traces** to the MOSFET's source pin and drain pad (they are sense lines). The charge-pump capacitor sits away
   from the MOSFET (heat lowers its capacitance).
4. **USB-C sockets:** the GND pads tie straight to the shell's plated legs; the CC pins leave through a via (inputs) or
   run to the Rp resistors (output).
5. **J4 isolation:** at least 2.7 mm from J4's and the optocoupler output's traces and pads to all other copper; no vias
   inside that area.
6. **Mechanical:** inputs on the rear edge, output and alarm on the front edge, 4 × M3 holes 3.5 mm in from the corners.

### References

- Wuxi Maxinmicro MX74700T datasheet (V10) and TI LM74700-Q1 datasheet: pin-out, operating range, 20 mV regulation,
  −11 mV reverse threshold, VCAP sizing, ORing configuration.
- Korean Hroparts TYPE-C-31-M-12 drawing: 5 A / 20 V rating, recommended layout and PCB-edge position.
- USB Type-C specification: Rd 5.1 kΩ sink, Rp 10 kΩ to 5 V = 3.0 A source advertisement.
- Infineon BSC0906NS, ISOMICRON ICPL-356, onsemi LM393 and CJ431 datasheets.
- HDGC 2060-452-HDGC drawing: body 7.90 × 11.50 mm, PCB layout, 9 A / 320 V.
- Datasheet links for every part: [`datasheets/INDEX.md`](datasheets/INDEX.md).

## Licence

The hardware design (board, schematic, case and all files in this repository) is released under the
**CERN Open Hardware Licence Version 2 – Weakly Reciprocal** ([`LICENSE`](LICENSE)). You may use, study, modify, make and
sell boards based on it; if you distribute a modified version of the design itself, share those changes under the same
licence.

This design is provided as-is, without warranty. It has not been certified to any safety standard. Run the bring-up
test on each board before relying on it.
