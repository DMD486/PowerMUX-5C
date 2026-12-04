"""Rev B silkscreen shared by build_board.py and rev_b_update.py.

- FRONT_TITLE: where the "Solid State ATS" title and the revision line sit (moved down in rev B to make room for a
  larger open-source-hardware logo).
- OSHW_POS: centre of the open-source-hardware logo (6.6 mm wide in rev B, was 4.6 mm).
- add_back_silk(): the bottom-side legend, left-justified: what each LED means, how the alarm contact works, and the licence.
  Bottom-side text is mirrored so it reads correctly when the board is turned over. The bottom has no parts; the text
  runs over the tented vias and the ground and VOUT pours, which is fine for silkscreen.
"""
import pcbnew

REVISION = "B"
FRONT_TITLE = [("Solid State ATS", 30.0, 11.2, 1.0, True), (f"rev {REVISION}  5V 5A max", 30.0, 12.9, 0.8, False)]
OSHW_POS = (30.0, 4.15)

# (text, y, size, bold). Left-justified as read from the back: every line starts at BACK_X (in board coordinates the
# text is mirrored, so it runs from BACK_X towards smaller x). BACK_X and the line positions were chosen so the letters
# stay clear of the via holes (a hole through a stroke breaks the letter: rev B's first legend read "ALAPM").
BACK_X = 54.0
BACK_LINES = [
    (f"PowerMUX 5C  rev {REVISION}", 9.4, 1.5, True),
    ("Dual USB-C 5V 5A redundant power", 11.5, 0.9, False),
    ("LEDS (front edge)", 14.0, 1.1, True),
    ("A OK  green: input A present, above 4.4V", 15.6, 0.9, False),
    ("B OK  green: input B present, above 4.4V", 17.05, 0.9, False),
    ("OUT  green: output is powered", 18.5, 0.9, False),
    ("ALM  red: flashes while A or B is down", 19.95, 0.9, False),
    ("ALARM CONTACT J4", 22.35, 1.1, True),
    ("Isolated contact: 1 = +  2 = -", 23.9, 0.9, False),
    ("CLOSED = both inputs OK", 25.5, 0.9, False),
    ("OPEN = an input failed, or no power", 27.05, 0.9, False),
    ("Clears by itself. Max 80V 50mA", 28.7, 0.9, False),
    ("TEST button simulates loss of input A", 30.15, 0.9, False),
    ("OPEN SOURCE HARDWARE", 31.95, 1.1, True),
    ("Licence: CERN-OHL-W v2", 33.55, 0.9, False),
    ("CERN Open Hardware Licence v2", 35.0, 0.9, False),
    ("Weakly Reciprocal", 36.45, 0.9, False),
    ("github.com/DMD486/PowerMUX-5C", 37.95, 0.9, False),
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
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    board.Add(t)
    return t


def add_front_title(board):
    return [_text(board, s, x, y, size, bold, pcbnew.F_SilkS) for s, x, y, size, bold in FRONT_TITLE]


def add_back_silk(board):
    return [_text(board, s, BACK_X, y, size, bold, pcbnew.B_SilkS) for s, y, size, bold in BACK_LINES]
