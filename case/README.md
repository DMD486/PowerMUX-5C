# 3D-printed case: PowerMUX 5C Solid State ATS (rev A and rev B boards)

![preview](case_preview.png)

`powermux5c_case.scad` is a parametric OpenSCAD model with three printable parts (base, lid, light pipe), with USB-C
windows and a slot for the push-in alarm terminal. Its dimensions come from the KiCad board and the connector drawings.

**Status: printed and fitted.** The base and the revised lid (see "Changes after the first print" below) have been
printed and fit the board. Rev A and rev B boards have the same outline, holes and parts, so the case fits both. The
printable STLs are in `stl/`. All three
are watertight. `fit_check.py` places the real KiCad board model inside the rendered parts and finds no collisions (see
"Fit check" below).

## Photos

| | |
|---|---|
| ![Board in the case base](../photos/case_open.jpg) | ![Closed case, front: OUT and ALARM](../photos/case_front.jpg) |
| ![Closed case, rear: IN A and IN B](../photos/case_rear.jpg) | ![Lid: LED windows labelled A B O A, T for TEST, two terminal release holes](../photos/case_lid.jpg) |

## Files

| File | What it is |
|---|---|
| `powermux5c_case.scad` | The model. Set `part` to `base`, `lid`, `pipe` (printable) or `assembly` (exploded view in OpenSCAD's GUI). |
| `stl/powermux5c_base.stl`, `stl/powermux5c_lid.stl`, `stl/powermux5c_pipe.stl` | Printable parts, already in print orientation. Print the pipe four times. |
| `case_render.png`, `lid_render.png` | Shaded views of the base and of the lid as printed. |
| `case_preview.png`, `preview_case.py` | The dimensioned 2D drawing above (`python preview_case.py case_preview.png`). |
| `fit_check.py` | Renders the parts in place and checks them against the board model and against each other (lid and light pipes vs base); writes `fit/` (assembly views and working STLs). |
| `render_views.py` | Shaded PNG views of any STL in software (no OpenGL needed): `python render_views.py out.png part.stl ...` |
| `board/powermux5c_board.stl` | The assembled board, exported from KiCad (`kicad-cli pcb export stl --subst-models`). |

## Layout

| Face | Openings | Labels |
|---|---|---|
| **Rear** | Two rounded 13 × 7.5 mm windows centred on the input receptacles. They clear a typical USB-C plug's overmold (about 12.4 × 6.5 mm), so the plug seats fully even though the receptacle nose sits inside the 2 mm wall. | IN A, IN B |
| **Front** | The same window for the output receptacle, and a 4.5 mm-high slot in front of the alarm terminal's wire entries. | OUT, ALARM |
| **Lid** | Light pipes over the four LEDs, a recessed TEST hole (press with a paperclip), and 2.6 mm holes over the alarm terminal's two release buttons | PowerMUX 5C, one letter behind each LED (A = input A, B = input B, O = output, A = alarm) and T behind the TEST hole. They read correctly when standing at the front. |

Seen from the front, OUT is on the left and the alarm terminal on the right; seen from behind, IN B is on the left and IN
A on the right. The model takes positions in KiCad board coordinates and mirrors x with `bx()`, because KiCad's y axis
points the other way to OpenSCAD's; without it the case would be a mirror image of the board.

## Dimensions

| Feature | Value |
|---|---|
| Outside size | **65.0 × 54.4 × 16.6 mm** (W × D × H) |
| Walls, floor, lid | 2.0 mm |
| Board | On 4 mm standoffs. Every part is SMD, so nothing pokes through the bottom. |
| Clearance over the board | 7.0 mm (`above`). The tallest part is the 4.5 mm push-in terminal; it runs to the front edge, under the lid's 2 mm locating lip, which clears it by 0.5 mm. The USB-C receptacles are 3.3 mm. (Lowered from 11.5 mm, which was sized for the old 10 mm screw terminal.) |
| Fixing | **4 × M3×12 cap screws** go through the lid, down lid pillars, through the board's mounting holes and into M3 heat-set inserts (up to 4.8 mm long, e.g. M3 × 4) in the standoffs. The insert holes are blind, stopping 1.2 mm above the bottom. One set of screws holds both the board and the lid; each screw reaches about 3 mm into its insert. |
| Bottom | Completely flat, for printing. Stick-on rubber feet can go anywhere on it. |
| Labels | Engraved 0.8 mm deep. LED letters 3.0 mm, T 3.2 mm, wall labels 3.4 mm, title 4.6 mm: at 3 mm and up the Liberation Sans Bold strokes are about 0.45 mm, wider than a 0.4 mm nozzle line, so they print on a standard nozzle. |

## Fit check

`python fit_check.py` (2026-11-29): **pass, no collisions.** Smallest gaps between the case and the board or its parts,
away from the four screw posts where the board is meant to be clamped:

| Part | Smallest gap | Where |
|---|---|---|
| Base | 0.20 mm | Board edge to the front and rear walls (the designed end gap) |
| Lid | 0.50 mm | The locating lip over the alarm terminal (designed) |
| Light pipes | 0.50 mm | Above the LEDs (the LED models are 1.1 mm tall; `led_top` is set to match) |

Limits of the check: KiCad has no 3D models for the HRO USB-C receptacles or the 2060-452 terminal, so those are
datasheet-sized blocks (the same ones `pcb_dummy()` draws). The check covers solid-to-solid clearance; it can't say how a
real plug's overmold or a wire fits through its opening.

## Printing

| Part | Orientation | Notes |
|---|---|---|
| Base | Flat bottom on the bed (as exported) | No supports needed. |
| Lid | Upside down, top face on the bed (as exported) | No supports needed. The engraved text is on the bed side, so its edges come out crisp. The screw-head recesses leave a small ledge, which prints fine unsupported. |
| Light pipe ×4 | Head down (as exported) | Clear or natural PETG, 100 % infill. Each one is 7.4 mm long; print all four together with a brim. |

- **Printer:** written for a single-colour printer with a standard 0.4 mm nozzle, such as a Bambu Lab A1 mini (all the parts fit on its 180 × 180 mm bed at once). Use 0.2 mm layers or finer.

- **Material:** PETG is recommended. PLA is fine; the board dissipates well under 1 W.

## Rebuilding the STLs

The design was rendered with OpenSCAD 2026.11.29 (nightly build, installed with `winget install OpenSCAD.OpenSCAD.Nightly`),
using its Manifold engine. The 2021.01 stable release should also work, just slower. OpenSCAD prints a harmless
"Fontconfig" warning; the engraved text still renders.

```bash
openscad --backend=manifold -D 'part="base"' -o stl/powermux5c_base.stl powermux5c_case.scad
```

```bash
openscad --backend=manifold -D 'part="lid"' -o stl/powermux5c_lid.stl powermux5c_case.scad
```

```bash
openscad --backend=manifold -D 'part="pipe"' -o stl/powermux5c_pipe.stl powermux5c_case.scad
```

Then `python fit_check.py` (needs `pip install trimesh rtree matplotlib`). If OpenSCAD isn't at
`C:\Program Files\OpenSCAD (Nightly)`, set the `OPENSCAD` environment variable to its `openscad.com`.

## Check after the first print

- **USB-C windows:** check that your cables' plugs seat fully. If an overmold is larger than 13 × 7.5 mm, widen `usb_win`.
- **Opening positions:** these follow the KiCad placement. If a connector, LED or SW1 moves, update the coordinates at the top of the `.scad` file, and re-export `board/powermux5c_board.stl` before running the fit check.
- **Alarm release holes:** moved 1.5 mm back after the first print, to 9 mm in from the terminal's front. Adjust `alarm_release` if they still miss.
- **Lid lip:** if it's tight, increase the 0.25 mm offset in `lid()`.

## Changes after the first print (2026-12-01)

- **Lid screw pillars:** the first lid had crescent-shaped voids where each pillar met the lid. The cause was a modelling
  error: the screw-head recess, meant to be 1.6 mm deep, cut through the whole 2 mm lid and 0.6 mm into the pillar,
  leaving the pillar joined by a wall about 0.15 mm thick. The recess is now only the top 1.6 mm, the pillars are 7.0 mm
  across (was 6.5), and each has a tapered collar (10 mm across, 2.5 mm tall) where it meets the lid. The pillars and
  collars are trimmed flush with the outer face of the lid's locating lip, so nothing below the lid reaches the base walls
  (the first version of the collar did). `fit_check.py` now also checks the lid and light pipes against the base.
- **Labels:** "Solid State ATS" removed; the LED labels are single letters centred behind each hole; TEST is now T.
- **Alarm release holes:** 1.5 mm further back.
