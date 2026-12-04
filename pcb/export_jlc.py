"""Export JLCPCB fabrication + assembly files and the board renders from powermux5c.kicad_pcb.

Writes pcb/fab/:
  gerbers/                  Gerbers + Excellon drill files (zip this folder, or use powermux5c_gerbers.zip)
  powermux5c_gerbers.zip    upload this as the PCB
  powermux5c_CPL.csv        placement file in JLC's columns, for the parts in BOM_JLCPCB_SMT.csv
and refreshes pcb/render_top.png, pcb/render_iso.png and pcb/render_bottom.png.

Run with any Python 3 (it only calls kicad-cli):  python export_jlc.py
"""
import csv
import math
import os
import shutil
import subprocess
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux5c.kicad_pcb")
FAB = os.path.join(HERE, "fab")
GER = os.path.join(FAB, "gerbers")
BOM = os.path.join(HERE, "..", "BOM_JLCPCB_SMT.csv")
CLI = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\KiCad\10.0\bin\kicad-cli.exe")


def run(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"kicad-cli {' '.join(args[:3])} failed:\n{r.stdout}\n{r.stderr}")


shutil.rmtree(GER, ignore_errors=True)
os.makedirs(GER)

# Gerbers: the layers JLC needs for a 2-layer board (Protel extensions, which JLC recognises)
run("pcb", "export", "gerbers", "--output", GER + os.sep,
    "--layers", "F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts",
    "--subtract-soldermask", PCB)
# Drill: Excellon, mm, separate plated / non-plated files
run("pcb", "export", "drill", "--output", GER + os.sep, "--format", "excellon", "--excellon-units", "mm",
    "--excellon-separate-th", "--drill-origin", "absolute", PCB)

zpath = os.path.join(FAB, "powermux5c_gerbers.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for name in sorted(os.listdir(GER)):
        z.write(os.path.join(GER, name), name)

# Placement: KiCad position file -> JLC CPL columns, only the parts JLC assembles
pos = os.path.join(FAB, "positions_kicad.csv")
run("pcb", "export", "pos", "--output", pos, "--format", "csv", "--units", "mm", "--side", "front", PCB)
smt = set()
with open(BOM, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        smt.update(d.strip() for d in row["Designator"].split(","))
# JLC places each part by the centre of its own (EasyEDA) footprint, which is normally the centre of the pad pattern.
# Footprints whose origin is elsewhere are shifted to that point. Offsets are in footprint coordinates (mm, y down).
# The USB-C receptacle's origin already matches. The 2060 terminal's origin is its plastic body's centre; its pads span
# y -9.25 .. +4.75, so the pad-pattern centre is 2.25 mm toward the rear (checked in JLC's placement preview, 2026-11-11:
# at the body centre JLC's model sat about 2 mm too far forward, with its rear tails off the rear pads).
BODY_CENTRE = {"TerminalBlock_2060-452_1x02_P4.00mm_SMD": (0.0, -2.25)}
# JLC's part models are drawn at a different zero rotation from KiCad's footprints for some packages. Corrections (added
# to KiCad's rotation) found in JLC's placement preview / DFM review: at 0, the SOIC-8, SOT-23-6, and TDSON-8 models
# have pin 1 bottom-left (turned 90 degrees from KiCad's top-left, so +270 CCW) and the SOT-23 models have pin 1
# bottom-right (turned 180). Every other package (SOP-4, SOD-123/123F, 0805/0603, the LEDs, the switch, USB-C and the
# terminal) matched as exported.
JLC_ROT = {"SOIC-8_3.9x4.9mm_P1.27mm": 270, "SOT-23-6": 270, "SOT-23": 180, "TDSON-8-1": 270}
rows = []
with open(pos, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["Ref"] in smt:
            x, y, rot = float(row["PosX"]), float(row["PosY"]), float(row["Rot"])
            dx, dy = BODY_CENTRE.get(row["Package"], (0.0, 0.0))
            a = math.radians(rot)
            x += dx * math.cos(a) + dy * math.sin(a)
            y -= -dx * math.sin(a) + dy * math.cos(a)  # position file Y points up, footprint Y points down
            rot += JLC_ROT.get(row["Package"], 0)
            rows.append([row["Ref"], f'{x:.4f}mm', f'{y:.4f}mm', "Top", f'{rot % 360:.0f}'])
os.remove(pos)
cpl = os.path.join(FAB, "powermux5c_CPL.csv")
with open(cpl, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(sorted(rows, key=lambda r: (r[0].rstrip("0123456789"), int(r[0].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))))
missing = sorted(smt - {r[0] for r in rows})
print(f"gerbers + drill: {len(os.listdir(GER))} files -> {zpath}")
print(f"CPL: {len(rows)} parts -> {cpl}" + (f"  (in BOM but not on board: {missing})" if missing else ""))

# Renders
run("pcb", "render", "--side", "top", "--width", "1600", "--height", "1300", "--quality", "high",
    "-o", os.path.join(HERE, "render_top.png"), PCB)
run("pcb", "render", "--rotate", "-40,0,25", "--perspective", "--width", "1600", "--height", "1200", "--quality", "high",
    "-o", os.path.join(HERE, "render_iso.png"), PCB)
run("pcb", "render", "--side", "bottom", "--width", "1600", "--height", "1300", "--quality", "high",
    "-o", os.path.join(HERE, "render_bottom.png"), PCB)
print("renders: render_top.png, render_iso.png, render_bottom.png")
