"""Finish the routed board: GND stitching vias.

  1. joins every top and bottom GND pour island into one connected ground:
       a) vias where both layers have GND pour (0.5 mm search grid, then 0.2 mm inside any island still left over)
       b) islands too small for a via (a pocket of GND pour around one pad, e.g. a TVS anode inside a power pour)
          get a short track from the pad to a via in the bottom GND pour
  2. gives every island a second via where room allows, then adds a sparse stitching grid (about every 4 mm)
Vias stay out of the J4 isolation area, off pads, and clear of other nets' copper.
Run with KiCad's Python after route_import.py:  python.exe route_finish.py
"""
import math
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux5c.kicad_pcb")
mm = pcbnew.FromMM
toMM = pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))

VIA_D, VIA_DRILL = 0.6, 0.3
HV = {"VIN_A", "VIN_B", "VOUT"}
clr = lambda item: 0.3 if item.GetNetname() in HV else 0.25   # net-class clearance (0.2) plus margin
ISO = [(42.7, 29.8, 60.0, 34.8), (40.7, 34.2, 60.0, 50.0)]   # J4 isolation area (L-shaped) plus margin: no vias
LOGOS = [(26.4, 0.4, 33.6, 7.9), (15.6, 14.9, 34.4, 18.1), (50.4, 12.9, 59.0, 20.6)]   # OSHW and PowerMUX logos, ratings text: no stitching vias
EDGE = (1.0, 1.0, 59.0, 49.0)

b = pcbnew.LoadBoard(PCB)
gnd = b.FindNet("GND")
G = gnd.GetNetCode()
filler = pcbnew.ZONE_FILLER(b)


def in_rect(x, y, r):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def gnd_fills():
    out = {}
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetNetCode() == G:
            for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
                if z.IsOnLayer(lay) and z.HasFilledPolysForLayer(lay):
                    out[lay] = z.GetFilledPolysList(lay)
    return out


def island_at(poly, pt, r=0):
    """index of the fill island containing pt (and, if r > 0, a whole circle of radius r around it), else None."""
    for i in range(poly.OutlineCount()):
        if poly.Contains(pt, i):
            if r and not all(poly.Contains(pcbnew.VECTOR2I(pt.x + int(r * math.cos(a)), pt.y + int(r * math.sin(a))), i)
                             for a in [k * math.pi / 6 for k in range(12)]):
                return None
            return i
    return None


def blocked(shape, layer, any_pad=False):
    """shape too close to another net's pad/track/via on layer (any pad at all when any_pad)."""
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(layer) and (any_pad or p.GetNetCode() != G):
                if p.GetEffectiveShape(layer).Collide(shape, mm(clr(p))):
                    return True
    for t in b.GetTracks():
        if t.GetNetCode() == G and not any_pad:
            continue
        if t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer:
            if t.GetEffectiveShape(layer).Collide(shape, mm(clr(t))):
                return True
    return False


def hole_ok(x, y, min_gap=0.5):
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            q = t.GetPosition()
            if math.hypot(toMM(q.x) - x, toMM(q.y) - y) < (toMM(t.GetDrillValue()) + VIA_DRILL) / 2 + min_gap:
                return False
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.HasHole():
                q = p.GetPosition()
                hs = max(toMM(p.GetDrillSize().x), toMM(p.GetDrillSize().y))
                if math.hypot(toMM(q.x) - x, toMM(q.y) - y) < (hs + VIA_DRILL) / 2 + min_gap:
                    return False
    return True


def via_ok(x, y, fills, need_top=True):
    if not in_rect(x, y, EDGE) or any(in_rect(x, y, r) for r in ISO) or any(in_rect(x, y, L) for L in LOGOS):
        return False
    pt = V(x, y); r = mm(VIA_D / 2 + 0.05)
    if need_top and island_at(fills[pcbnew.F_Cu], pt, r) is None:
        return False
    if island_at(fills[pcbnew.B_Cu], pt, r) is None:
        return False
    c = pcbnew.SHAPE_CIRCLE(pt, mm(VIA_D / 2))
    return not blocked(c, pcbnew.F_Cu, any_pad=True) and not blocked(c, pcbnew.B_Cu, any_pad=True) and hole_ok(x, y)


def add_via(x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y)); v.SetWidth(pcbnew.F_Cu, mm(VIA_D)); v.SetDrill(mm(VIA_DRILL)); v.SetNet(gnd)
    b.Add(v)


def add_track(x0, y0, x1, y1, w=0.4):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1)); t.SetWidth(mm(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(gnd)
    b.Add(t)


def groups(fills):
    """union-find over top/bottom islands joined by GND vias and through-hole GND pads.
    Returns (find, nT, nB, main_root)."""
    F, B = fills[pcbnew.F_Cu], fills[pcbnew.B_Cu]
    nT, nB = F.OutlineCount(), B.OutlineCount()
    par = list(range(nT + nB))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    def join(a, c):
        par[find(a)] = find(c)

    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and t.GetNetCode() == G:
            i, j = island_at(F, t.GetPosition()), island_at(B, t.GetPosition())
            if i is not None and j is not None:
                join(i, nT + j)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetCode() == G and p.HasHole():
                q = p.GetPosition()
                r = max(p.GetBoundingBox().GetWidth(), p.GetBoundingBox().GetHeight()) / 2 + mm(0.75)
                ring = [pcbnew.VECTOR2I(q.x + int(r * math.cos(k * math.pi / 8)), q.y + int(r * math.sin(k * math.pi / 8)))
                        for k in range(16)]
                for i in {island_at(F, pt) for pt in ring} - {None}:
                    for j in {island_at(B, pt) for pt in ring} - {None}:
                        join(i, nT + j)
    # main ground = the group holding the largest bottom island
    big = max(range(nB), key=lambda j: abs(B.Outline(j).Area()))
    return find, nT, nB, find(nT + big)


def grid(bbox, step):
    x0, y0, x1, y1 = bbox
    y = y0
    while y <= y1 + 1e-9:
        x = x0
        while x <= x1 + 1e-9:
            yield round(x, 3), round(y, 3)
            x += step
        y += step


placed = []


def far(x, y, d):
    return all(math.hypot(x - px, y - py) >= d for px, py in placed)


def place(x, y):
    add_via(x, y); placed.append((x, y))


# ---------- 0. remove dangling autorouter stubs (unlocked track ends that touch nothing) ----------
def end_connected(t, pt):
    for o in b.GetTracks():
        if o is t or o.GetNetCode() != t.GetNetCode():
            continue
        if o.Type() == pcbnew.PCB_VIA_T:
            if (o.GetPosition() - pt).EuclideanNorm() <= o.GetWidth(pcbnew.F_Cu) // 2:
                return True
        elif o.GetLayer() == t.GetLayer() and (o.GetStart() == pt or o.GetEnd() == pt or
                                                o.GetEffectiveShape(t.GetLayer()).Collide(pcbnew.SHAPE_CIRCLE(pt, 1), 0)):
            return True
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetCode() == t.GetNetCode() and p.IsOnLayer(t.GetLayer()) and \
               p.GetEffectiveShape(t.GetLayer()).Collide(pcbnew.SHAPE_CIRCLE(pt, 1), 0):
                return True
    for z in b.Zones():   # ends inside a same-net pour are connected
        if not z.GetIsRuleArea() and z.GetNetCode() == t.GetNetCode() and z.IsOnLayer(t.GetLayer()) and \
           z.HasFilledPolysForLayer(t.GetLayer()) and z.GetFilledPolysList(t.GetLayer()).Contains(pt):
            return True
    return False


removed = 0
for _ in range(5):
    dang = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and not t.IsLocked() and
            (not end_connected(t, t.GetStart()) or not end_connected(t, t.GetEnd()))]
    if not dang:
        break
    for t in dang:
        b.Remove(t); removed += 1
print("dangling stubs removed:", removed)

# ---------- 1a. coarse pass: join islands where both layers have pour ----------
filler.Fill(b.Zones())
fills = gnd_fills()
find, nT, nB, main = groups(fills)
for x, y in grid(EDGE, 0.5):
    it = island_at(fills[pcbnew.F_Cu], V(x, y))
    ib = island_at(fills[pcbnew.B_Cu], V(x, y))
    if it is None or ib is None or find(it) == find(nT + ib):
        continue
    if far(x, y, 1.2) and via_ok(x, y, fills):
        place(x, y)
        filler.Fill(b.Zones()); fills = gnd_fills(); find, nT, nB, main = groups(fills)
print("coarse joining vias:", len(placed))

# ---------- 1b. leftovers: fine search inside the island, then pad stub + via ----------
for rnd in range(4):
    fills = gnd_fills(); find, nT, nB, main = groups(fills)
    left = [i for i in range(nT) if find(i) != main]
    if not left:
        break
    F = fills[pcbnew.F_Cu]
    for i in left:
        o = F.Outline(i); bb = o.BBox()
        box = (toMM(bb.GetLeft()), toMM(bb.GetTop()), toMM(bb.GetRight()), toMM(bb.GetBottom()))
        done = False
        for x, y in grid(box, 0.2):
            if F.Contains(V(x, y), i) and island_at(F, V(x, y), mm(VIA_D / 2 + 0.05)) == i and via_ok(x, y, fills):
                place(x, y); done = True
                print(f"  island T{i} {box[0]:.1f},{box[1]:.1f}: via inside at {x},{y}")
                break
        if done:
            continue
        # pad stub: from a GND pad in this island to a via 0.9-3 mm away that lands in the bottom GND pour
        gp = [p for f in b.GetFootprints() for p in f.Pads()
              if p.GetNetCode() == G and not p.HasHole() and p.IsOnLayer(pcbnew.F_Cu) and F.Contains(p.GetPosition(), i)]
        for p in gp:
            c = p.GetPosition(); cx, cy = toMM(c.x), toMM(c.y)
            spots = sorted(((round(cx + dx * 0.25, 3), round(cy + dy * 0.25, 3)) for dx in range(-18, 19) for dy in range(-18, 19)
                            if 0.8 <= math.hypot(dx * 0.25, dy * 0.25) <= 4.5), key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
            for x, y in spots:
                # target: a via spot over the bottom GND pour, or a point well inside a top GND island of the main ground
                ti = island_at(F, V(x, y), mm(0.3))
                to_island = ti is not None and ti != i and find(ti) == main
                if not to_island and (not far(x, y, 0.9) or not via_ok(x, y, fills, need_top=False)):
                    continue
                for path in ([(cx, cy), (x, y)], [(cx, cy), (x, cy), (x, y)], [(cx, cy), (cx, y), (x, y)]):
                    if all(not blocked(pcbnew.SHAPE_SEGMENT(V(*a), V(*e), mm(0.3)), pcbnew.F_Cu) for a, e in zip(path, path[1:])):
                        for a, e in zip(path, path[1:]):
                            if a != e:
                                add_track(a[0], a[1], e[0], e[1], w=0.3)
                        ref = p.GetParentFootprint().GetReference()
                        if to_island:
                            print(f"  island T{i}: track from {ref}.{p.GetNumber()} to main ground at {x},{y}")
                        else:
                            place(x, y)
                            print(f"  island T{i}: stub from {ref}.{p.GetNumber()} to via at {x},{y}")
                        done = True
                        break
                if done:
                    break
            if done:
                break
        if not done:
            print(f"!! island T{i} at ({box[0]:.1f}, {box[1]:.1f}) - ({box[2]:.1f}, {box[3]:.1f}) could not be joined")
    filler.Fill(b.Zones())
    f2 = gnd_fills(); fd2, nT2, _, m2 = groups(f2)
    if len([k for k in range(nT2) if fd2(k) != m2]) >= len(left):
        break   # no progress this round

# ---------- 1c. bottom islands still apart (pockets walled in by bottom tracks): a via to a main top island ----------
for rnd in range(4):
    fills = gnd_fills(); find, nT, nB, main = groups(fills)
    leftB = [j for j in range(nB) if find(nT + j) != main]
    if not leftB:
        break
    Bf, F = fills[pcbnew.B_Cu], fills[pcbnew.F_Cu]
    for j in leftB:
        bb = Bf.Outline(j).BBox()
        box = (toMM(bb.GetLeft()), toMM(bb.GetTop()), toMM(bb.GetRight()), toMM(bb.GetBottom()))
        done = False
        for x, y in grid(box, 0.2):
            pt = V(x, y); r = mm(VIA_D / 2 + 0.05)
            if island_at(Bf, pt, r) != j:
                continue
            ti = island_at(F, pt, r)
            if ti is None or find(ti) != main or not via_ok(x, y, fills):
                continue
            place(x, y); done = True
            print(f"  bottom island B{j} {box[0]:.1f},{box[1]:.1f}: via to main ground at {x},{y}")
            break
        if not done:
            print(f"!! bottom island B{j} at ({box[0]:.1f}, {box[1]:.1f}) - ({box[2]:.1f}, {box[3]:.1f}) could not be joined")
    filler.Fill(b.Zones())

fills = gnd_fills(); find, nT, nB, main = groups(fills)
left = [i for i in range(nT) if find(i) != main] + [nT + j for j in range(nB) if find(nT + j) != main]
print("islands top/bottom:", nT, nB, "| not joined to main ground:", len(left))

# ---------- 2. second via per island, then sparse grid ----------
n1 = len(placed)
per = {}
for x, y in placed:
    it, ib = island_at(fills[pcbnew.F_Cu], V(x, y)), island_at(fills[pcbnew.B_Cu], V(x, y))
    per[("T", it)] = per.get(("T", it), 0) + 1
    per[("B", ib)] = per.get(("B", ib), 0) + 1
for x, y in grid(EDGE, 0.5):
    it = island_at(fills[pcbnew.F_Cu], V(x, y))
    if it is None or per.get(("T", it), 0) >= 2:
        continue
    ib = island_at(fills[pcbnew.B_Cu], V(x, y))
    if ib is None or (find(it) != main and find(nT + ib) != main):
        continue
    if far(x, y, 2.0) and via_ok(x, y, fills):
        place(x, y); per[("T", it)] = per.get(("T", it), 0) + 1
for x, y in grid(EDGE, 0.5):
    if abs(x / 4 - round(x / 4)) < 0.07 and abs(y / 4 - round(y / 4)) < 0.07 and far(x, y, 3.0) and via_ok(x, y, fills):
        it, ib = island_at(fills[pcbnew.F_Cu], V(x, y)), island_at(fills[pcbnew.B_Cu], V(x, y))
        if it is None or ib is None or (find(it) != main and find(nT + ib) != main):
            continue
        place(x, y)
print("extra stitching vias:", len(placed) - n1, "| total new GND vias:", len(placed))

filler.Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print("saved")
