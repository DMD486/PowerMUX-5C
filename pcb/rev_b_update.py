"""Turn the routed rev A board into rev B in place, without touching any copper.

Rev B changes (see the main README's revision history):
  - LED brightness: R7-R9 2.2k -> 10k (green LEDs), R10 510R -> 1.5k (red LED). Both values were already on the board
    (R5/R6 and R17/R18), so the BOM loses two lines.
  - Front silkscreen: open-source-hardware logo 4.6 -> 6.6 mm wide; "Solid State ATS" and the revision line moved down
    to make room; revision line now reads rev B.
  - Back silkscreen: new legend (LEDs, alarm contact, licence), from back_silk.py.

Run with KiCad's Python on the rev A board (re-running it on the rev B board refreshes the silkscreen):
  python.exe rev_b_update.py
Then refill zones / DRC / export as described in README.md. build_board.py already includes these changes for a full
rebuild (which re-routes the board).
"""
import os

import pcbnew

import back_silk

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux5c.kicad_pcb")
NEW_VALUES = {"R7": "10k", "R8": "10k", "R9": "10k", "R10": "1.5k"}

# load the new logo before the board: after LoadBoard, KiCad's Python returns an untyped object here
NEW_LOGO = pcbnew.PCB_IO_KICAD_SEXPR().FootprintLoad(os.path.join(HERE, "ucg_parts.pretty"), "OSHW_Logo")
board = pcbnew.LoadBoard(PCB)
fps = {f.GetReference(): f for f in board.GetFootprints()}

for ref, val in NEW_VALUES.items():
    fps[ref].SetValue(val)

# front title and revision line, and any earlier back legend: remove them, then add the current versions.
# Safe to re-run on a board that is already rev B (it refreshes the silkscreen from back_silk.py).
for d in list(board.GetDrawings()):
    if not isinstance(d, pcbnew.PCB_TEXT):
        continue
    if d.GetLayer() == pcbnew.B_SilkS or (d.GetLayer() == pcbnew.F_SilkS and (
            d.GetText() == "Solid State ATS" or d.GetText().startswith("rev A") or d.GetText().startswith("rev B"))):
        board.Remove(d)
back_silk.add_front_title(board)

# open-source-hardware logo: swap in the larger footprint
old = fps["G2"]
board.Remove(old)
g = NEW_LOGO
g.SetReference("G2")   # its reference and value fields are already hidden in the footprint file
g.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(back_silk.OSHW_POS[0]), pcbnew.FromMM(back_silk.OSHW_POS[1])))
board.Add(g)

back_silk.add_back_silk(board)

pcbnew.SaveBoard(PCB, board)
print("rev B applied:", NEW_VALUES, "| OSHW logo at", back_silk.OSHW_POS, "| back legend:", len(back_silk.BACK_LINES), "lines")
