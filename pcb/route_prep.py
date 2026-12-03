"""Prepare powermux5c.kicad_pcb for autorouting and export a Specctra DSN for Freerouting.

  - net classes: PWR (power-path nets: wider tracks), GND (wider tracks), default
  - hand-routes (and locks) everything that carries power or needs a particular path:
      gate drives, MX74700 ANODE/CATHODE sense lines, EN and VCAP, the USB-C GND-to-shell links,
      the CC escapes, the VOUT feeds into the diagnostics, VOUT stitching vias between the pours,
      and the isolated alarm traces
  - temporary "routing keepout" areas stop the autorouter from cutting through the power pours;
    route_import.py removes them again
  - makes the J4 isolation area forbid tracks/vias, so the autorouter keeps everything else out
Run with KiCad's Python:  python.exe route_prep.py out.dsn
"""
import math
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux5c.kicad_pcb")
mm = pcbnew.FromMM
toMM = pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))

b = pcbnew.LoadBoard(PCB)
ds = b.GetDesignSettings()
ns = ds.m_NetSettings

dflt = ns.GetDefaultNetclass()
dflt.SetClearance(mm(0.2)); dflt.SetTrackWidth(mm(0.25)); dflt.SetViaDiameter(mm(0.6)); dflt.SetViaDrill(mm(0.3))

PWR_NETS = ["VIN_A", "VIN_B", "VOUT"]
for name, clr, tw, vd, vdr, nets in (("PWR", 0.2, 0.3, 0.8, 0.4, PWR_NETS), ("GND", 0.2, 0.4, 0.6, 0.3, ["GND"])):
    if ns.HasNetclass(name):          # already set up by a previous run (stored in the .kicad_pro)
        nc = ns.GetNetClassByName(name)
    else:
        nc = pcbnew.NETCLASS(name)
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment(n, name)
    nc.SetClearance(mm(clr)); nc.SetTrackWidth(mm(tw)); nc.SetViaDiameter(mm(vd)); nc.SetViaDrill(mm(vdr))
ns.RecomputeEffectiveNetclasses()

if len(b.GetTracks()):
    raise SystemExit("board already has tracks: run build_board.py first to get a fresh unrouted board")

fp = {f.GetReference(): f for f in b.GetFootprints()}


def pad(r, n):
    p = next(p for p in fp[r].Pads() if p.GetNumber() == n).GetPosition()
    return toMM(p.x), toMM(p.y)


def pads(r, n):
    """Every pad of footprint r numbered n, rear (smallest y) first."""
    return sorted(((toMM(p.GetPosition().x), toMM(p.GetPosition().y)) for p in fp[r].Pads() if p.GetNumber() == n),
                  key=lambda q: q[1])


net = lambda name: b.FindNet(name)


def track(pts, netname, width=0.4, layer=pcbnew.F_Cu):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1))
        t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(net(netname)); t.SetLocked(True)
        b.Add(t)


def via(x, y, netname, dia=0.8, drill=0.4):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y))
    v.SetWidth(pcbnew.F_Cu, mm(dia)); v.SetDrill(mm(drill))
    v.SetNet(net(netname)); v.SetLocked(True)
    b.Add(v)


def rule_area(name, layer, x0, y0, x1, y1, tracks=True, vias=False):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    ls.AddLayer(layer)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(False)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ol.Append(mm(x), mm(y))
    z.SetZoneName(name)
    b.Add(z)


# --- both input channels: identical layout, channel B is channel A moved 34 mm to the right ---
for J, Q, U, C, vin, gate, vcap in (("J1", "Q1", "U1", "C5", "VIN_A", "GATE1", "VCAP1"),
                                     ("J2", "Q2", "U2", "C6", "VIN_B", "GATE2", "VCAP2")):
    g_u, g_q = pad(U, "5"), pad(Q, "4")               # gate drive: U pin 5 -> right, then up to Q's gate pin
    track([g_u, (g_u[0] + 0.86, g_u[1]), (g_q[0], g_q[1] + 0.3), g_q], gate)
    an, s3 = pad(U, "6"), pad(Q, "3")                 # ANODE sense: U pin 6 -> Q source pin 3 (Kelvin), over the gate pin
    track([an, (an[0], an[1] - 1.05), (s3[0], an[1] - 1.05), s3], vin, width=0.3)
    ca = pad(U, "4"); ex = pad(Q, "4")[0] - 0.1     # CATHODE sense: U pin 4 -> top-left corner of Q's drain pad
    track([ca, (ex - 0.7, ca[1]), (ex, ca[1] + 0.7)], "VOUT", width=0.3)
    en, c1 = pad(U, "3"), pad(C, "1")                 # EN -> C pin 1 (VIN) -> into the input pour's pocket
    track([en, c1, (c1[0] - 1.8, c1[1])], vin, width=0.3)
    track([pad(U, "1"), pad(C, "2")], vcap, width=0.3)          # VCAP -> charge-pump capacitor
    gx, gy = pad(U, "2")                              # U GND pin: between pins 3 and 4, under the body, to a via
    track([(gx, gy), (gx + 1.14, gy), (gx + 1.14, gy + 2.4)], "GND", width=0.3)
    via(gx + 1.14, gy + 2.4, "GND", dia=0.6, drill=0.3)
    for p in ("A5", "B5"):                            # CC escapes: a via just inside each CC pad, then the bottom layer
        x, y = pad(J, p)
        track([(x, y), (x, y + 1.56)], f"CC{1 if p == 'A5' else 2}_{vin[-1]}", width=0.25)
        via(x, y + 1.56, f"CC{1 if p == 'A5' else 2}_{vin[-1]}", dia=0.6, drill=0.3)

# --- USB-C GND pads -> the shell's plated legs (through-hole, so they also reach the bottom GND pour) ---
for J, dx, dy in (("J1", 0, 0), ("J2", 0, 0), ("J3", 0, 0)):
    for p in ("A1", "A12"):
        x, y = pad(J, p)
        sx = x + 1.07 if x > toMM(fp[J].GetPosition().x) else x - 1.07
        track([(x, y), (sx, y)], "GND", width=0.5)

# --- J3 output: CC pins to the Rp resistors, VBUS pads up into the top VOUT island ---
for p, r in (("A5", "R5"), ("B5", "R6")):
    x, y = pad("J3", p)
    track([(x, y), (x, pad(r, "1")[1])], f"CC{1 if p == 'A5' else 2}_OUT", width=0.3)
for p, dx in (("A4", -1.0), ("A9", 1.0)):
    x, y = pad("J3", p)
    track([(x, y), (x, 42.0), (x + dx, 41.0)], "VOUT", width=0.6)

# --- VOUT feeds from the drain band into the diagnostics (right zone via TP1, left zone via R7) ---
t = pad("TP1", "1"); track([(t[0], 19.6), t], "VOUT", width=0.5)
r7 = pad("R7", "2"); track([(r7[0], 19.6), r7], "VOUT", width=0.5)

# --- feeds from the power pours to the diagnostics. Freerouting treats the pours as planes and assumes anything of the
#     same net is already joined through them, so it skips these; they are laid here instead (0.3 mm, they carry mA) ---
W3 = 0.3
c5 = pad("C5", "1"); r19 = pad("R19", "1")                     # VIN_A: C5 (EN / VIN pocket) down the left side to R19
track([c5, (c5[0], 14.9), (2.0, 17.2), (2.0, r19[1]), r19], "VIN_A", width=W3)
c6 = pad("C6", "1"); r23 = pad("R23", "1")                     # VIN_B: from the VIN_B pocket across to R23 on the left
track([c6, (36.9, c6[1]), (36.9, 13.9)], "VIN_B", width=W3)
via(36.9, 13.9, "VIN_B", dia=0.6, drill=0.3)
track([(36.9, 13.9), (30.0, 20.8), (26.2, 20.8)], "VIN_B", width=W3, layer=pcbnew.B_Cu)   # under the drain band
via(26.2, 20.8, "VIN_B", dia=0.6, drill=0.3)
track([(26.2, 20.8), (15.0, 20.8)], "VIN_B", width=W3)                                   # over the bottom VOUT strip
via(15.0, 20.8, "VIN_B", dia=0.6, drill=0.3)
track([(15.0, 20.8), (4.75, 25.4)], "VIN_B", width=W3, layer=pcbnew.B_Cu)   # ends in the lane between the resistor rows
via(4.75, 25.4, "VIN_B", dia=0.6, drill=0.3)
track([(4.75, 25.4), r23], "VIN_B", width=W3)
# R24's GND pad sits in a pocket the routing tends to wall in: a via just below it and a bottom-layer GND track out to
# the left edge and down into the main ground (a GND track can't cut the GND pour, so this link always holds)
r24g = pad("R24", "1")
track([r24g, (r24g[0], 29.55)], "GND", width=0.3)
via(r24g[0], 29.55, "GND", dia=0.6, drill=0.3)
track([(r24g[0], 29.55), (r24g[0], 30.2), (1.2, 30.2), (1.2, 42.0)], "GND", width=0.3, layer=pcbnew.B_Cu)
# VOUT, left zone: R7 (fed from the band) -> R22, R8 -> R26, R8 -> R9, and U5 pin 8 -> R26
r7, r22, r8, r26, r9, u5 = pad("R7", "2"), pad("R22", "2"), pad("R8", "2"), pad("R26", "2"), pad("R9", "2"), pad("U5", "8")
track([r7, r22], "VOUT", width=W3)
track([r7, (14.65, 22.4), (14.65, 25.8), r8], "VOUT", width=W3)
track([(14.65, 25.8), (14.65, 29.6), r9], "VOUT", width=W3)
track([r8, r26], "VOUT", width=W3)
track([u5, (9.9, u5[1]), (9.9, 27.3), r26], "VOUT", width=W3)
c8 = pad("C8", "2"); track([c8, (c8[0], 37.5)], "VOUT", width=W3)     # C8 into the J3 island
# VOUT, right zone: C7 and R27 up into the band, R17 across to it, TP1 -> R18; R11/R12 down into the J3 island
for r in (pad("C7", "2"), pad("R27", "2")):
    track([r, (r[0], 19.6)], "VOUT", width=W3)
r17 = pad("R17", "2"); track([r17, (r17[0], 21.0), (49.6, 19.6)], "VOUT", width=W3)
tp1, r18, r11, r12 = pad("TP1", "1"), pad("R18", "2"), pad("R11", "2"), pad("R12", "2")
track([tp1, (tp1[0] + 0.91, r18[1]), r18], "VOUT", width=W3)
track([r11, (26.5, r11[1]), (26.5, 36.0), (25.0, 37.3)], "VOUT", width=W3)
track([r11, r12], "VOUT", width=W3)

# OUTA: R14 (flasher feedback) round the right of R14's other pad to D8
r14o, d8a = pad("R14", "2"), pad("D8", "2")
track([r14o, (37.15, r14o[1]), (37.15, 35.8), (d8a[0], 36.9), d8a], "OUTA", width=0.25)
# U3's GND pin sits in a pocket the routing tends to wall in: a via beside it and a bottom-layer GND track down to J3's
# grounded shell leg (a GND track can't cut the GND pour, so this link always holds)
u34 = pad("U3", "4"); sh = [q for q in pads("J3", "SH") if q[0] > 20.0][0]
track([u34, (28.2, u34[1]), (28.2, 31.2)], "GND", width=0.3)
via(28.2, 31.2, "GND", dia=0.6, drill=0.3)
track([(28.2, 31.2), (25.6, 33.8), (25.6, sh[1] - 0.7), sh], "GND", width=0.3, layer=pcbnew.B_Cu)

# --- VOUT stitching: top drain band <-> bottom output strip (rows above and below the logo) ---
for y in (13.4, 19.2):
    for i in range(7):
        via(16.4 + 1.27 * i, y, "VOUT")
# J3 top island <-> bottom output strip
for x in (16.0, 17.2, 22.8, 24.0):
    for y in (37.6, 38.8, 40.0):
        via(x, y, "VOUT")
for x in (19.4, 20.6):
    via(x, 37.6, "VOUT")

# --- isolated alarm traces (U4 output -> J4 rear pad -> J4 front pad, under the terminal body) ---
c0, (c1, c2) = pad("U4", "4"), pads("J4", "1")   # collector
e0, (e1, e2) = pad("U4", "3"), pads("J4", "2")   # emitter
track([c0, (c0[0], c0[1] + 0.5), (c1[0], c0[1] + 0.5 + abs(c1[0] - c0[0])), c1, c2], "ALM_C", width=0.5)
track([e0, (e0[0], e0[1] + 0.5), (e1[0], e0[1] + 0.5 + abs(e1[0] - e0[0])), e1, e2], "ALM_E", width=0.5)

# --- fan-out: every SMD GND pad gets a short stub to its own via (or one shared within 1.4 mm) into the bottom GND
#     pour, placed before autorouting so signals are routed around them and no GND pad ends up in a sealed pocket ---
PWR = set(PWR_NETS)
NO_VIA = [(15.0, 12.3, 25.0, 41.5),      # bottom VOUT strip (+ clearance)
          (9.5, 12.2, 50.5, 20.4),       # top drain band
          (1.1, 7.2, 18.7, 12.35), (1.1, 7.2, 3.8, 14.6),       # top VIN_A pour
          (35.1, 7.2, 52.7, 12.35), (35.1, 7.2, 37.8, 14.6),    # top VIN_B pour
          (11.2, 36.5, 25.8, 43.4),      # top J3 VOUT island
          (42.7, 29.8, 60.0, 34.8), (40.7, 34.2, 60.0, 50.0)]      # J4 isolation area (L-shaped)
ISO_RECTS = NO_VIA[-2:]
inside = lambda x, y, r: r[0] <= x <= r[2] and r[1] <= y <= r[3]
gnd_code = net("GND").GetNetCode()
allpads = [q for f in b.GetFootprints() for q in f.Pads()]


def clear(shape, layer, me):
    """me=None: shape must clear every pad (a via); me=pad: a stub from that pad, which may touch GND pads."""
    for q in allpads:
        if not q.IsOnLayer(layer) or (me is not None and q.GetNetCode() == gnd_code):
            continue
        c = 0.3 if q.GetNetname() in PWR else 0.25
        if q.GetEffectiveShape(layer).Collide(shape, mm(c)):
            return False
    for t in b.GetTracks():
        if t.GetNetCode() == gnd_code:
            continue
        if t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer:
            if t.GetEffectiveShape(layer).Collide(shape, mm(0.3 if t.GetNetname() in PWR else 0.25)):
                return False
    return True


def drills_ok(x, y):
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and math.hypot(toMM(t.GetPosition().x) - x, toMM(t.GetPosition().y) - y) < 0.9:
            return False
    for q in allpads:
        if q.HasHole() and math.hypot(toMM(q.GetPosition().x) - x, toMM(q.GetPosition().y) - y) < \
                max(toMM(q.GetDrillSize().x), toMM(q.GetDrillSize().y)) / 2 + 0.8:
            return False
    return True


has_gnd_track = {(round(toMM(t.GetStart().x), 2), round(toMM(t.GetStart().y), 2)) for t in b.GetTracks()
                 if t.GetNetCode() == gnd_code and t.Type() == pcbnew.PCB_TRACE_T}
fan = []          # GND fan-out vias placed here
fails = []
for f in b.GetFootprints():
    if f.GetReference() in ("J1", "J2", "J3"):        # tied to their shell legs above
        continue
    for p in f.Pads():
        if p.GetNetCode() != gnd_code or p.HasHole() or not p.IsOnLayer(pcbnew.F_Cu):
            continue
        c = p.GetPosition(); cx, cy = toMM(c.x), toMM(c.y)
        if (round(cx, 2), round(cy, 2)) in has_gnd_track:
            continue            # already stubbed above
        if any(inside(cx, cy, r) for r in ISO_RECTS):
            continue
        fc = f.GetPosition(); ox, oy = cx - toMM(fc.x), cy - toMM(fc.y)   # outward direction from the part centre
        on = math.hypot(ox, oy) or 1.0
        done = False
        for vx, vy in fan:      # share a nearby fan-out via
            if math.hypot(vx - cx, vy - cy) <= 1.4 and clear(pcbnew.SHAPE_SEGMENT(c, V(vx, vy), mm(0.4)), pcbnew.F_Cu, p):
                track([(cx, cy), (vx, vy)], "GND"); done = True
                break
        if done:
            continue
        spots = []
        for k in range(36):
            a = k * math.pi / 18
            for rad in [0.9 + 0.1 * i for i in range(22)]:
                x, y = round(cx + rad * math.cos(a), 3), round(cy + rad * math.sin(a), 3)
                score = rad - 0.4 * (math.cos(a) * ox + math.sin(a) * oy) / on
                spots.append((score, x, y))
        for _, x, y in sorted(spots):
            if not (1.0 <= x <= 59.0 and 1.0 <= y <= 49.0) or any(inside(x, y, r) for r in NO_VIA):
                continue
            vs = pcbnew.SHAPE_CIRCLE(V(x, y), mm(0.3))
            if not drills_ok(x, y) or not clear(vs, pcbnew.F_Cu, None) or not clear(vs, pcbnew.B_Cu, None):
                continue
            if not clear(pcbnew.SHAPE_SEGMENT(c, V(x, y), mm(0.4)), pcbnew.F_Cu, p):
                continue
            track([(cx, cy), (x, y)], "GND"); via(x, y, "GND", dia=0.6, drill=0.3); fan.append((x, y)); done = True
            break
        if not done:
            fails.append(f"{f.GetReference()}.{p.GetNumber()}")
print("GND fan-out vias:", len(fan), "| pads without a fan-out:", fails)

# --- temporary keepouts for the autorouter (removed by route_import.py) ---
rule_area("routing keepout: VOUT strip", pcbnew.B_Cu, 15.9, 13.2, 24.1, 40.6)
rule_area("routing keepout: drain band", pcbnew.F_Cu, 10.3, 15.2, 49.7, 19.6)
rule_area("routing keepout: drain band A", pcbnew.F_Cu, 10.3, 13.0, 34.6, 15.2)
rule_area("routing keepout: drain band B", pcbnew.F_Cu, 44.2, 13.0, 49.7, 15.2)
rule_area("routing keepout: J3 island", pcbnew.F_Cu, 12.0, 37.3, 25.0, 42.0)
# board edges: Freerouting doesn't see KiCad's 0.5 mm copper-to-edge rule, so keep it 0.9 mm off every edge
for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
    for r in ((0.0, 0.0, 60.0, 0.9), (0.0, 49.1, 60.0, 50.0), (0.0, 0.0, 0.9, 50.0), (59.1, 0.0, 60.0, 50.0)):
        rule_area("routing keepout: edge", lay, *r, vias=True)
# no signal tracks under the USB-C receptacles' metal shells (the CC lines leave through their vias instead)
rule_area("routing keepout: under J1", pcbnew.F_Cu, 8.0, 0.0, 18.0, 6.2)
rule_area("routing keepout: under J2", pcbnew.F_Cu, 42.0, 0.0, 52.0, 6.2)
rule_area("routing keepout: under J3", pcbnew.F_Cu, 15.0, 43.8, 25.0, 50.0)
for dx in (0.0, 34.0):
    rule_area("routing keepout: input pour", pcbnew.F_Cu, 1.9 + dx, 8.0, 17.9 + dx, 10.1)
    rule_area("routing keepout: input pour", pcbnew.F_Cu, 10.8 + dx, 8.0, 17.9 + dx, 11.6)
    rule_area("routing keepout: input pocket", pcbnew.F_Cu, 1.9 + dx, 10.0, 3.0 + dx, 13.8)
for z in b.Zones():
    if z.GetIsRuleArea() and "isolation" in z.GetZoneName():
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
ok = pcbnew.ExportSpecctraDSN(b, sys.argv[1])
print("saved + exported DSN:", ok)
