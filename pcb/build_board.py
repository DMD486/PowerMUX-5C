"""Build the PowerMUX 5C Solid State ATS board, rev B (placement, nets, outline, holes, power pours, silkscreen).

Run with KiCad's own Python:
  "%LOCALAPPDATA%\\Programs\\KiCad\\10.0\\bin\\python.exe" build_board.py
Re-running it gives a fresh, unrouted board; the routing scripts are listed in pcb/README.md.

Layout: 60 x 50 mm. USB-C inputs on the rear edge, USB-C output and the alarm contact on the front edge.
Tallest part: the 2060-452 push-in alarm terminal (about 4.5 mm). The USB-C receptacles are 3.3 mm tall.
Every part is SMD and assembled by JLC.
"""
import os
import pcbnew

import back_silk

HERE = os.path.dirname(os.path.abspath(__file__))
KLIB = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\KiCad\10.0\share\kicad\footprints")
OUT = os.path.join(HERE, "powermux5c.kicad_pcb")

W, H, R = 60.0, 50.0, 3.0           # board size (mm) and corner radius
HOLES = [(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]

mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))

board = pcbnew.CreateEmptyBoard()
ds = board.GetDesignSettings()
try:
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
except Exception as e:  # API differs between versions; defaults are fine
    print("netclass defaults not set:", e)
ds.m_TrackMinWidth = mm(0.15)
ds.m_MinClearance = mm(0.15)
ds.m_ViasMinSize = mm(0.5)
ds.m_MinThroughDrill = mm(0.3)

LIB = {
    "TDSON": ("Package_TO_SOT_SMD", "TDSON-8-1"), "SOT236": ("Package_TO_SOT_SMD", "SOT-23-6"),
    "SOT23": ("Package_TO_SOT_SMD", "SOT-23"), "SOIC8": ("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm"),
    "OPTO": (None, "SOP-4_SL_4.4x3.9mm_P2.54mm"), "SW": ("Button_Switch_SMD", "SW_Push_1P1T_XKB_TS-1187A"),
    "SOD123F": ("Diode_SMD", "D_SOD-123F"), "SOD123": ("Diode_SMD", "D_SOD-123"),
    "R0805": ("Resistor_SMD", "R_0805_2012Metric"), "C0805": ("Capacitor_SMD", "C_0805_2012Metric"),
    "LED0805": ("LED_SMD", "LED_0805_2012Metric"), "LED0603": ("LED_SMD", "LED_0603_1608Metric"),
    "HOLE": ("MountingHole", "MountingHole_3.2mm_M3"), "TP": ("TestPoint", "TestPoint_Pad_D1.5mm"),
    "USBC": ("Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12"),
    "TERM": (None, "TerminalBlock_2060-452_1x02_P4.00mm_SMD"),
}

# ref: (footprint key, value, x, y, rotation)   rotation in KiCad degrees (CCW positive); y grows toward the front
P = {
    # rear edge: USB-C inputs (opening faces the rear). Per the HRO drawing the PCB edge is 5.79 mm in front of the
    # rear shell legs, so the receptacle nose overhangs the board edge by 0.99 mm
    "J1": ("USBC", "USB-C IN A", 13.0, 2.66, 180), "J2": ("USBC", "USB-C IN B", 47.0, 2.66, 180),
    "R1": ("R0805", "5.1k", 21.5, 4.0, 90), "R2": ("R0805", "5.1k", 23.6, 4.0, 90),      # J1 CC1 / CC2 sink (Rd)
    "R4": ("R0805", "5.1k", 36.4, 4.0, 90), "R3": ("R0805", "5.1k", 38.5, 4.0, 90),      # J2 CC2 / CC1 sink (Rd)
    # channel A
    "C1": ("C0805", "100nF 50V", 19.2, 9.3, 0), "D1": ("SOD123F", "SMF6.0A", 18.9, 11.5, 0),
    "Q1": ("TDSON", "BSC0906NS", 13.0, 14.0, 270), "U1": ("SOT236", "MX74700T", 7.5, 12.2, 0),
    "C5": ("C0805", "100nF 50V", 4.3, 12.2, 90),
    # channel B (channel A moved 34 mm to the right)
    "C2": ("C0805", "100nF 50V", 53.2, 9.3, 0), "D2": ("SOD123F", "SMF6.0A", 52.9, 11.5, 0),
    "Q2": ("TDSON", "BSC0906NS", 47.0, 14.0, 270), "U2": ("SOT236", "MX74700T", 41.5, 12.2, 0),
    "C6": ("C0805", "100nF 50V", 38.3, 12.2, 90),
    # output stage
    "C3": ("C0805", "100nF 50V", 37.0, 19.2, 90),
    "J3": ("USBC", "USB-C OUT", 20.0, H - 2.66, 0),
    "R5": ("R0805", "10k", 18.9, 39.9, 90), "R6": ("R0805", "10k", 21.1, 39.9, 90),      # J3 CC1 / CC2 source (Rp, 3 A)
    "C4": ("C0805", "10uF 25V", 11.0, 38.2, 0), "D3": ("SOD123F", "SMF6.0A", 11.4, 40.4, 180),
    # alarm contact (front right): SMD push-in terminal, wire entry at the front edge; pin 1 (+) on the right
    "J4": ("TERM", "2060-452 ALARM", 48.5, H - 5.8, 0), "U4": ("OPTO", "ICPL-356-50C", 47.8, 30.1, 270),
    "R17": ("R0805", "1.5k", 51.9, 26.4, 90),
    # right zone (U3 flasher + alarm driver, reference), row 1
    "TP1": ("TP", "VOUT", 27.2, 22.8, 0), "R18": ("R0805", "1.5k", 30.0, 22.8, 90), "U6": ("SOT23", "CJ431", 33.0, 22.8, 0),
    "TP2": ("TP", "REF", 36.2, 22.8, 0), "C7": ("C0805", "100nF 50V", 39.0, 22.8, 90), "R27": ("R0805", "47k", 41.6, 22.8, 90),
    # row 2: U3 and the FAULT_OK diodes
    "U3": ("SOIC8", "LM393", 31.8, 28.2, 0),
    "D11": ("SOD123", "1N4148W", 39.6, 26.8, 0), "D12": ("SOD123", "1N4148W", 39.6, 29.6, 0),
    "D13": ("SOD123", "1N4148W", 39.6, 32.4, 0),
    # row 3: oscillator divider
    "R11": ("R0805", "47k", 27.6, 34.0, 90), "R12": ("R0805", "100k", 30.4, 34.0, 90),
    "R13": ("R0805", "100k", 33.2, 34.0, 90), "R14": ("R0805", "100k", 36.0, 34.0, 90),
    # row 4: oscillator timing
    "R15": ("R0805", "1M", 27.8, 37.8, 90), "R16": ("R0805", "150k", 29.9, 37.8, 90),
    "D8": ("SOD123", "1N4148W", 34.4, 37.6, 0), "C9": ("C0805", "1uF 50V", 38.6, 37.6, 0),
    # red LED driver
    "Q3": ("SOT23", "2N7002", 35.4, 41.4, 0), "R10": ("R0805", "1.5k", 39.6, 41.4, 0),
    # status LEDs (front row)
    "D4": ("LED0805", "green A OK", 27.6, 46.6, 0), "D5": ("LED0805", "green B OK", 31.5, 46.6, 0),
    "D6": ("LED0805", "green OUT", 35.4, 46.6, 0), "D7": ("LED0603", "red ALARM", 39.3, 46.6, 0),
    # left zone (U5 input detectors): dividers, hysteresis, pull-ups, LED drivers
    "R19": ("R0805", "12k", 3.5, 22.6, 90), "R20": ("R0805", "15k", 6.0, 22.6, 90), "R21": ("R0805", "220k", 8.5, 22.6, 90),
    "R22": ("R0805", "47k", 11.0, 22.6, 90), "R7": ("R0805", "10k", 13.5, 22.6, 90),
    "R23": ("R0805", "12k", 3.5, 27.4, 270), "R24": ("R0805", "15k", 6.0, 27.4, 90), "R25": ("R0805", "220k", 8.5, 27.4, 90),   # R23 turned: VIN_B pad on top, toward the lane between the rows
    "R26": ("R0805", "47k", 11.0, 27.4, 90), "R8": ("R0805", "10k", 13.5, 27.4, 90),
    "U5": ("SOIC8", "LM393", 6.3, 32.6, 0),
    "C10": ("C0805", "1uF 50V", 11.2, 32.2, 90), "C11": ("C0805", "1uF 50V", 13.4, 32.2, 90),
    "C8": ("C0805", "100nF 50V", 12.0, 35.8, 0), "R9": ("R0805", "10k", 15.5, 31.6, 90),
    "TP3": ("TP", "GND", 45.0, 24.0, 0),   # right side, over solid bottom ground
    "D9": ("SOD123", "1N4148W", 5.6, 37.4, 0), "D10": ("SOD123", "1N4148W", 5.6, 40.0, 0),
    "SW1": ("SW", "TS-1187A TEST", 10.8, 44.6, 0),
}
HIDE_REF = {"TP1", "TP2", "TP3"}   # test pads carry their own net labels; every component gets a designator

fps = {}
for ref, (key, val, x, y, rot) in P.items():
    lib, name = LIB[key]
    path = os.path.join(HERE, "ucg_parts.pretty") if lib is None else os.path.join(KLIB, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {path} {name}")
    fp.SetReference(ref)
    fp.SetValue(val)
    fp.SetPosition(V(x, y))
    fp.SetOrientationDegrees(rot)
    if ref in HIDE_REF:
        fp.Reference().SetVisible(False)
    board.Add(fp)
    if key == "USBC":   # move the receptacle outline's silkscreen to the fab layer where it runs off the board edge
        for gi in list(fp.GraphicalItems()):
            if gi.GetLayer() == pcbnew.F_SilkS:
                bb = gi.GetBoundingBox()
                if pcbnew.ToMM(bb.GetTop()) < 1.2 or pcbnew.ToMM(bb.GetBottom()) > H - 1.2:
                    gi.SetLayer(pcbnew.F_Fab)
    fps[ref] = fp

for i, (x, y) in enumerate(HOLES, 1):
    lib, name = LIB["HOLE"]
    fp = pcbnew.FootprintLoad(os.path.join(KLIB, lib + ".pretty"), name)
    fp.SetReference(f"H{i}")
    fp.Reference().SetVisible(False)
    fp.SetValue("M3")
    fp.SetPosition(V(x, y))
    board.Add(fp)

S = ("1", "2", "3")  # TDSON source pads
VBUS = ("A4", "A9", "B4", "B9")
GNDP = ("A1", "A12", "B1", "B12", "SH")
NETS = {
    "VIN_A": [*[("J1", p) for p in VBUS], ("C1", "1"), ("D1", "1"), ("C5", "1"), ("R19", "1"), *[("Q1", s) for s in S],
              ("U1", "6"), ("U1", "3")],
    "VIN_B": [*[("J2", p) for p in VBUS], ("C2", "1"), ("D2", "1"), ("C6", "1"), ("R23", "1"), *[("Q2", s) for s in S],
              ("U2", "6"), ("U2", "3")],
    "CC1_A": [("J1", "A5"), ("R1", "1")], "CC2_A": [("J1", "B5"), ("R2", "1")],
    "CC1_B": [("J2", "A5"), ("R3", "1")], "CC2_B": [("J2", "B5"), ("R4", "1")],
    "GATE1": [("Q1", "4"), ("U1", "5")], "GATE2": [("Q2", "4"), ("U2", "5")],
    "VCAP1": [("C5", "2"), ("U1", "1")], "VCAP2": [("C6", "2"), ("U2", "1")],
    "VOUT": [("Q1", "5"), ("Q2", "5"), ("U1", "4"), ("U2", "4"), ("C3", "2"), ("C4", "2"), ("D3", "1"),
             *[("J3", p) for p in VBUS], ("R5", "2"), ("R6", "2"), ("TP1", "1"),
             ("R7", "2"), ("R8", "2"), ("R9", "2"), ("R10", "2"), ("R11", "2"), ("R12", "2"), ("R17", "2"), ("R18", "2"),
             ("R22", "2"), ("R26", "2"), ("R27", "2"), ("C7", "2"), ("C8", "2"), ("U3", "8"), ("U5", "8")],
    "CC1_OUT": [("J3", "A5"), ("R5", "1")], "CC2_OUT": [("J3", "B5"), ("R6", "1")],
    "REF": [("R18", "1"), ("U6", "1"), ("U6", "2"), ("U5", "2"), ("U5", "6"), ("U3", "5"), ("TP2", "1")],
    "SENA": [("R19", "2"), ("R20", "2"), ("R21", "1"), ("C10", "2"), ("SW1", "1"), ("U5", "3")],
    "SENB": [("R23", "2"), ("R24", "2"), ("R25", "1"), ("C11", "2"), ("U5", "5")],
    "DETA": [("U5", "1"), ("R22", "1"), ("R21", "2"), ("D9", "1"), ("D11", "1")],
    "DETB": [("U5", "7"), ("R26", "1"), ("R25", "2"), ("D10", "1"), ("D12", "1")],
    "LEDA": [("R7", "1"), ("D4", "2"), ("D9", "2")], "LEDB": [("R8", "1"), ("D5", "2"), ("D10", "2")],
    "LED_OUT": [("R9", "1"), ("D6", "2")],
    "FAULT_OK": [("R27", "1"), ("D11", "2"), ("D12", "2"), ("D13", "2"), ("U3", "6")],
    "NODE_F": [("U3", "3"), ("R12", "1"), ("R13", "2"), ("R14", "1")],
    "OUTA": [("U3", "1"), ("R11", "1"), ("R14", "2"), ("R15", "2"), ("D8", "2"), ("Q3", "1")],
    "CT": [("U3", "2"), ("R15", "1"), ("R16", "1"), ("C9", "2"), ("D13", "1")],
    "D8K": [("D8", "1"), ("R16", "2")], "OUTB": [("U3", "7"), ("U4", "2")], "OPTO_A": [("R17", "1"), ("U4", "1")],
    "LEDR": [("R10", "1"), ("D7", "2")], "LEDR_K": [("D7", "1"), ("Q3", "3")],
    "ALM_C": [("U4", "4"), ("J4", "1")], "ALM_E": [("U4", "3"), ("J4", "2")],
    "GND": [*[("J1", p) for p in GNDP], *[("J2", p) for p in GNDP], *[("J3", p) for p in GNDP],
            ("R1", "2"), ("R2", "2"), ("R3", "2"), ("R4", "2"), ("C1", "2"), ("C2", "2"), ("C3", "1"), ("C4", "1"),
            ("C7", "1"), ("C8", "1"), ("C9", "1"), ("C10", "1"), ("C11", "1"), ("D1", "2"), ("D2", "2"), ("D3", "2"),
            ("D4", "1"), ("D5", "1"), ("D6", "1"), ("R13", "1"), ("R20", "1"), ("R24", "1"), ("TP3", "1"),
            ("U1", "2"), ("U2", "2"), ("U3", "4"), ("U5", "4"), ("U6", "3"), ("Q3", "2"), ("SW1", "2")],
}
netobj = {}
for name, conns in NETS.items():
    n = pcbnew.NETINFO_ITEM(board, name)
    board.Add(n)
    netobj[name] = n
    for ref, padnum in conns:
        hit = [p for p in fps[ref].Pads() if p.GetNumber() == padnum]
        if not hit:
            raise SystemExit(f"no pad {ref}.{padnum}")
        for p in hit:
            p.SetNet(n)

def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    board.Add(s)


def arc(sx, sy, mx, my, ex, ey):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(V(sx, sy), V(mx, my), V(ex, ey))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    board.Add(s)


k = R * (1 - 0.70710678)
seg(R, 0, W - R, 0); seg(W, R, W, H - R); seg(W - R, H, R, H); seg(0, H - R, 0, R)
arc(W - R, 0, W - k, k, W, R)
arc(W, H - R, W - k, H - k, W - R, H)
arc(R, H, k, H - k, 0, H - R)
arc(0, R, k, k, R, 0)


def zone(netname, layer, pts, prio, clearance=0.4, connect=pcbnew.ZONE_CONNECTION_FULL, spoke=1.0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(netobj[netname])
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(mm(x), mm(y))
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(connect)
    z.SetThermalReliefGap(mm(0.5))
    z.SetThermalReliefSpokeWidth(mm(spoke))
    board.Add(z)


# input pours: from the receptacle's VBUS pads to the MOSFET sources, with a pocket at the left for C5 and U1's EN
VIN_A = [(1.5, 7.2), (18.3, 7.2), (18.3, 11.95), (10.4, 11.95), (10.4, 10.45), (3.4, 10.45), (3.4, 14.2), (1.5, 14.2)]
zone("VIN_A", pcbnew.F_Cu, VIN_A, 2)
zone("VIN_B", pcbnew.F_Cu, [(x + 34.0, y) for x, y in VIN_A], 2)
# VOUT: a top band joining both MOSFET drains (it is also their heatsink, and carries C3 and the logo);
# a solid bottom-layer strip carries the output current down to J3 (signals cross it on the top layer);
# J3 has its own top island, stitched to the strip with vias (route_prep.py)
zone("VOUT", pcbnew.F_Cu, [(9.9, 12.6), (35.0, 12.6), (35.0, 14.8), (43.8, 14.8), (43.8, 12.6), (50.1, 12.6),
                           (50.1, 20.0), (9.9, 20.0)], 2)
zone("VOUT", pcbnew.B_Cu, [(15.5, 12.8), (24.5, 12.8), (24.5, 41.0), (15.5, 41.0)], 2)   # ends just past the J3 island stitching
zone("VOUT", pcbnew.F_Cu, [(11.6, 36.9), (25.4, 36.9), (25.4, 43.0), (11.6, 43.0)], 2)
edge = [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]
# GND: solid connection to every pad (all parts are reflowed)
zone("GND", pcbnew.B_Cu, edge, 0, clearance=0.3, connect=pcbnew.ZONE_CONNECTION_FULL, spoke=1.0)
zone("GND", pcbnew.F_Cu, edge, 0, clearance=0.3, connect=pcbnew.ZONE_CONNECTION_FULL, spoke=1.0)

# 3 mm around the alarm output pads and J4 (the top line runs through the optocoupler); stepped right beside D13
ISO = [(43.0, 30.1), (W, 30.1), (W, H), (41.0, H), (41.0, 34.5), (43.0, 34.5)]
ka = pcbnew.ZONE(board)
ka.SetIsRuleArea(True)
ka.SetLayerSet(pcbnew.LSET.AllCuMask())
ka.SetDoNotAllowZoneFills(True); ka.SetDoNotAllowVias(True)
ka.SetDoNotAllowTracks(False); ka.SetDoNotAllowPads(False); ka.SetDoNotAllowFootprints(False)
ol = ka.Outline(); ol.NewOutline()
for x, y in ISO:
    ol.Append(mm(x), mm(y))
ka.SetZoneName("J4 isolation (3 mm)")
board.Add(ka)


def silk(txt, x, y, size=1.0, bold=False, angle=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(V(x, y))
    t.SetTextAngleDegrees(angle)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    board.Add(t)



# logos (silkscreen-only footprints generated by make_logo_footprints.py)
for gref, gname, gx, gy in (("G1", "PowerMUX5C_Logo", 25.0, 16.5), ("G2", "OSHW_Logo", *back_silk.OSHW_POS)):
    g = pcbnew.FootprintLoad(os.path.join(HERE, "ucg_parts.pretty"), gname)
    g.SetReference(gref); g.Reference().SetVisible(False); g.Value().SetVisible(False)
    g.SetPosition(V(gx, gy))
    board.Add(g)
back_silk.add_front_title(board)   # "Solid State ATS" and the revision line, below the logo (rev B)
back_silk.add_back_silk(board)     # bottom-side legend: LEDs, alarm contact, licence (rev B)
silk("IN A 5V 5A", 4.6, 6.4, 0.8)
silk("IN B 5V 5A", 55.4, 6.4, 0.8)
silk("OUT 5V 5A", 20.0, 35.4, 0.8)
# ratings block in the free space right of Q2 (route_finish.py keeps stitching vias off it)
for i, line in enumerate(("5V ONLY", "NO USB PD", "IN: 5V 5A", "OUT: 5V 5A", "USE 5A CABLES")):
    silk(line, 55.0, 14.0 + 1.5 * i, 0.8)
silk("ALARM 1=+ CLOSED=OK", 55.3, 36.4, 0.8, angle=90)
silk("A OK", 27.6, 48.3, 0.8); silk("B OK", 31.5, 48.3, 0.8); silk("OUT", 35.4, 48.3, 0.8); silk("ALM", 39.3, 48.3, 0.8)
silk("TEST", 10.8, 48.3, 0.8)
for tp, (x, y) in {"VOUT": (27.2, 24.5), "REF": (36.2, 24.5), "GND": (45.0, 25.7)}.items():
    silk(tp, x, y, 0.8)

# ------------------------------------------------------------------ designator placement
def inflate(b, d):
    b = pcbnew.BOX2I(b.GetPosition(), b.GetSize())
    b.Inflate(mm(d))
    return b


obst = []
for f in board.GetFootprints():
    for pad in f.Pads():
        obst.append(inflate(pad.GetBoundingBox(), 0.15))
    for gi in f.GraphicalItems():
        if gi.GetLayer() != pcbnew.F_SilkS:
            continue
        if isinstance(gi, pcbnew.PCB_SHAPE) and gi.GetShape() == pcbnew.SHAPE_T_RECT:
            st, en = gi.GetStart(), gi.GetEnd()
            x0, x1 = sorted((st.x, en.x)); y0, y1 = sorted((st.y, en.y))
            for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
                bb = pcbnew.BOX2I(pcbnew.VECTOR2I(a[0], a[1]), pcbnew.VECTOR2I(b[0] - a[0], b[1] - a[1]))
                bb.Normalize()
                obst.append(inflate(bb, 0.08))
        else:
            obst.append(inflate(gi.GetBoundingBox(), 0.08))
for item in board.GetDrawings():
    if item.GetLayer() == pcbnew.F_SilkS:
        obst.append(inflate(item.GetBoundingBox(), 0.15))
for f in board.GetFootprints():
    if f.GetReference() in ("G1", "G2"):
        obst.append(inflate(f.GetBoundingBox(False, False), 0.2))

# keep designators off every part body (courtyards), so they stay visible after assembly
for f in board.GetFootprints():
    if f.GetReference() in ("G1", "G2"):
        continue
    try:
        obst.append(f.GetCourtyard(pcbnew.F_CrtYd).BBox())
    except Exception:
        pass

edgebox = pcbnew.BOX2I(V(0.5, 0.5), V(W - 1.0, H - 1.0))


def free(b):
    if not (edgebox.Contains(b.GetOrigin()) and edgebox.Contains(b.GetEnd())):
        return False
    return not any(b.Intersects(o) for o in obst)


unplaced = []
# designators placed by hand where the automatic search can't find the one free spot (x, y, angle)
REF_AT = {}
for f in board.GetFootprints():
    if f.GetReference() in REF_AT:
        x, y, ang = REF_AT[f.GetReference()]
        ref = f.Reference()
        ref.SetTextSize(V(0.8, 0.8)); ref.SetTextThickness(mm(0.15))
        ref.SetTextAngleDegrees(ang); ref.SetPosition(V(x, y))


def tbox(text, x, y, ang, size=0.8, thick=0.15):
    """Tight box for KiCad stroke-font text (actual glyph extent, not the line-spacing box)."""
    w = len(text) * size * 0.78 + thick
    h = size + thick
    if ang == 90:
        w, h = h, w
    return pcbnew.BOX2I(V(x - w / 2, y - h / 2), V(w, h)), w, h


for f in board.GetFootprints():
    if f.GetReference() in REF_AT:
        x, y, ang = REF_AT[f.GetReference()]
        obst.append(inflate(tbox(f.GetReference(), x, y, ang)[0], 0.1))
order = sorted((f for f in board.GetFootprints() if f.Reference().IsVisible() and f.GetReference()[0] != "H"
                and f.GetReference() not in REF_AT),
               key=lambda f: f.GetCourtyard(pcbnew.F_CrtYd).BBox().GetArea())   # small parts first: they have fewer spots
for f in order:
    ref = f.Reference()
    txt = ref.GetText()
    ref.SetTextSize(V(0.8, 0.8)); ref.SetTextThickness(mm(0.15))
    cb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    cx, cy = pcbnew.ToMM(cb.GetCenter().x), pcbnew.ToMM(cb.GetCenter().y)
    L, R_, T, B = (pcbnew.ToMM(v) for v in (cb.GetLeft(), cb.GetRight(), cb.GetTop(), cb.GetBottom()))
    placed = False
    for ang in (0, 90):
        _, tw, th = tbox(txt, 0, 0, ang)
        cands = []
        for d in (-0.3, 0.0, 0.15, 0.3, 0.7, 1.1, 1.6, 2.2) if txt.startswith("D") else (-0.3, 0.0, 0.3, 0.7, 1.1, 1.6, 2.2):
            cands += [(cx, T - th / 2 - d), (cx, B + th / 2 + d), (L - tw / 2 - d, cy), (R_ + tw / 2 + d, cy)]
            cands += [(L + tw / 2, T - th / 2 - d), (R_ - tw / 2, T - th / 2 - d), (L + tw / 2, B + th / 2 + d), (R_ - tw / 2, B + th / 2 + d)]
        for x, y in cands:
            bb, _, _ = tbox(txt, x, y, ang)
            if free(bb):
                ref.SetTextAngleDegrees(ang)
                ref.SetPosition(V(x, y))
                obst.append(inflate(bb, 0.1))
                placed = True
                break
        if placed:
            break
    if not placed:
        unplaced.append(f.GetReference())
        ref.SetTextAngleDegrees(0)
        ref.SetPosition(V(cx, cy))
print("designators not placed cleanly:", unplaced)

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(OUT, board)
print("saved", OUT, "footprints", len(fps) + len(HOLES))
