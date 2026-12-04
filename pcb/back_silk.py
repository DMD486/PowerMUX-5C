"""Rev B silkscreen shared by build_board.py and rev_b_update.py.

- FRONT_TITLE: where the "Solid State ATS" title and the revision line sit (moved down in rev B to make room for a
  larger open-source-hardware logo).
- OSHW_POS: centre of the open-source-hardware logo (6.6 mm wide in rev B, was 4.6 mm).
- add_back_silk(): the bottom-side legend: what each LED means, how the alarm contact works, and the licence.
  Bottom-side text is mirrored so it reads correctly when the board is turned over. The bottom has no parts; the text
  runs over the tented vias and the ground and VOUT pours, which is fine for silkscreen.
"""
import pcbnew

REVISION = "B"
FRONT_TITLE = [("Solid State ATS", 30.0, 11.2, 1.0, True), (f"rev {REVISION}  5V 5A max", 30.0, 12.9, 0.8, False)]
OSHW_POS = (30.0, 4.15)

# (text, y, size, bold); every line is centred on x = 30
BACK_LINES = [
    (f"PowerMUX 5C  rev {REVISION}", 10.4, 1.5, True),
    ("Dual USB-C 5V 5A redundant power", 12.5, 0.9, False),
    ("LEDS (front edge)", 15.0, 1.1, True),
    ("A OK  green: input A present, above 4.4V", 16.6, 0.9, False),
    ("B OK  green: input B present, above 4.4V", 18.05, 0.9, False),
    ("OUT  green: output is powered", 19.5, 0.9, False),
    ("ALM  red: flashes while A or B is down", 20.95, 0.9, False),
    ("ALARM CONTACT J4", 23.4, 1.1, True),
    ("Isolated optocoupler output, 1 = +  2 = -", 24.9, 0.9, False),
    ("CLOSED = both inputs OK", 26.35, 0.9, False),
    ("OPEN = an input failed, or no power", 27.8, 0.9, False),
    ("Clears by itself. Max 80V 50mA", 29.25, 0.9, False),
    ("TEST button simulates loss of input A", 30.7, 0.9, False),
    ("OPEN SOURCE HARDWARE", 33.2, 1.1, True),
    ("Licence: CERN-OHL-W v2", 34.7, 0.9, False),
    ("CERN Open Hardware Licence v2", 36.15, 0.9, False),
    ("Weakly Reciprocal", 37.6, 0.9, False),
    ("github.com/DMD486/PowerMUX-5C", 39.2, 0.9, False),
]


def _text(board, txt, x, y, size, bold, layer):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * (0.2 if bold else 0.15)))
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)
    return t


def add_front_title(board):
    return [_text(board, s, x, y, size, bold, pcbnew.F_SilkS) for s, x, y, size, bold in FRONT_TITLE]


def add_back_silk(board):
    return [_text(board, s, 30.0, y, size, bold, pcbnew.B_SilkS) for s, y, size, bold in BACK_LINES]
