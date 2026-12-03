"""Generate schematic.svg for the PowerMUX 5C Solid State ATS (rev A: 2x MX74700T + N-MOSFET, USB-C, self-clearing diagnostics).

Usage: python tools_gen_schematic.py schematic.svg
"""
import sys

out_path = sys.argv[1]
W, H = 1560, 2060
parts = []
S = 'stroke="#1a1a1a" stroke-width="2" fill="none"'
BLUE = "#1d4ed8"
GREY = "#475569"


def add(s):
    parts.append(s)


def wire(x1, y1, x2, y2, color="#1a1a1a", w=2):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>')


def pwire(*pts, w=3.5):
    d = " ".join(f"{x},{y}" for x, y in pts)
    add(f'<polyline points="{d}" stroke="{BLUE}" stroke-width="{w}" fill="none"/>')


def dot(x, y, color="#1a1a1a"):
    add(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{color}"/>')


def text(x, y, s, size=14, anchor="start", weight="normal", color="#1a1a1a"):
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
        f'font-family="Consolas, Menlo, monospace" fill="{color}">{s}</text>')


def label(x, y, s, side="right"):
    w = 9 * len(s) + 14
    if side == "right":
        add(f'<polygon points="{x},{y} {x+8},{y-10} {x+8+w},{y-10} {x+8+w},{y+10} {x+8},{y+10}" '
            f'fill="#fef3c7" stroke="#92400e" stroke-width="1.5"/>')
        text(x + 8 + w / 2, y + 5, s, 13, "middle", color="#92400e")
    else:
        add(f'<polygon points="{x},{y} {x-8},{y-10} {x-8-w},{y-10} {x-8-w},{y+10} {x-8},{y+10}" '
            f'fill="#fef3c7" stroke="#92400e" stroke-width="1.5"/>')
        text(x - 8 - w / 2, y + 5, s, 13, "middle", color="#92400e")


def label_up(x, y, s):
    """Net label sitting above a vertical wire end at (x, y)."""
    w = 9 * len(s) + 14
    add(f'<rect x="{x - w/2}" y="{y-22}" width="{w}" height="20" fill="#fef3c7" stroke="#92400e" stroke-width="1.5"/>')
    text(x, y - 7, s, 13, "middle", color="#92400e")


def gnd(x, y):
    wire(x, y, x, y + 10)
    wire(x - 12, y + 10, x + 12, y + 10)
    wire(x - 7, y + 15, x + 7, y + 15)
    wire(x - 2, y + 20, x + 2, y + 20)


def res_v(x, y, ref, val):
    wire(x, y, x, y + 15)
    add(f'<rect x="{x-7}" y="{y+15}" width="14" height="40" {S}/>')
    wire(x, y + 55, x, y + 70)
    text(x + 12, y + 32, ref, 13, weight="bold")
    text(x + 12, y + 48, val, 12)
    return y + 70


def res_h(x, y, ref, val):
    wire(x, y, x + 15, y)
    add(f'<rect x="{x+15}" y="{y-7}" width="40" height="14" {S}/>')
    wire(x + 55, y, x + 70, y)
    text(x + 35, y - 14, ref, 13, "middle", "bold")
    text(x + 35, y + 26, val, 12, "middle")
    return x + 70


def cap_v(x, y, ref, val):
    wire(x, y, x, y + 26)
    wire(x - 14, y + 26, x + 14, y + 26)
    wire(x - 14, y + 34, x + 14, y + 34)
    wire(x, y + 34, x, y + 60)
    text(x + 18, y + 26, ref, 13, weight="bold")
    text(x + 18, y + 42, val, 12)
    return y + 60


def diode_v(x, y, ref, val, kind="tvs"):
    """Diode with cathode at top (y), anode at y+60."""
    wire(x, y, x, y + 20)
    if kind == "tvs":
        add(f'<polyline points="{x-16},{y+16} {x-12},{y+20} {x+12},{y+20} {x+16},{y+24}" {S}/>')
    else:
        wire(x - 12, y + 20, x + 12, y + 20)
    add(f'<polygon points="{x},{y+20} {x-12},{y+40} {x+12},{y+40}" {S}/>')
    wire(x, y + 40, x, y + 60)
    text(x + 18, y + 30, ref, 13, weight="bold")
    text(x + 18, y + 46, val, 12)
    return y + 60


def led_v(x, y, ref, val, fill="#bbf7d0"):
    wire(x, y, x, y + 20)
    add(f'<polygon points="{x-12},{y+20} {x+12},{y+20} {x},{y+40}" fill="{fill}" stroke="#1a1a1a" stroke-width="2"/>')
    wire(x - 12, y + 40, x + 12, y + 40)
    wire(x, y + 40, x, y + 60)
    for dy in (22, 32):
        wire(x + 14, y + dy, x + 26, y + dy - 10, w=1.5)
        add(f'<polygon points="{x+26},{y+dy-10} {x+20},{y+dy-9} {x+25},{y+dy-4}" fill="#1a1a1a"/>')
    text(x + 30, y + 30, ref, 13, weight="bold")
    text(x + 30, y + 46, val, 12)
    return y + 60


def diode_h(x, y, ref, val):
    """Small signal diode, anode left at x, cathode right at x+60."""
    wire(x, y, x + 20, y)
    add(f'<polygon points="{x+20},{y-10} {x+20},{y+10} {x+38},{y}" {S}/>')
    wire(x + 38, y - 10, x + 38, y + 10)
    wire(x + 38, y, x + 60, y)
    text(x + 30, y - 16, ref, 13, "middle", "bold")
    text(x + 30, y + 26, val, 11, "middle")
    return x + 60


def switch_v(x, y, ref, val):
    """Push button between (x,y) and (x,y+60)."""
    wire(x, y, x, y + 18)
    add(f'<circle cx="{x}" cy="{y+21}" r="3" {S}/>')
    add(f'<circle cx="{x}" cy="{y+41}" r="3" {S}/>')
    wire(x, y + 44, x, y + 60)
    wire(x - 12, y + 16, x - 12, y + 46)
    wire(x - 12, y + 31, x - 22, y + 31)
    wire(x - 22, y + 24, x - 22, y + 38)
    text(x + 10, y + 30, ref, 13, weight="bold")
    text(x + 10, y + 46, val, 11)
    return y + 60


def shuntref_v(x, y, ref, val):
    """TL431-style shunt reference, cathode at top (y), anode at y+60, REF tied to cathode."""
    wire(x, y, x, y + 20)
    add(f'<polyline points="{x-12},{y+20} {x+12},{y+20} {x+12},{y+16}" {S}/>')
    add(f'<polygon points="{x},{y+20} {x-12},{y+40} {x+12},{y+40}" {S}/>')
    wire(x, y + 40, x, y + 60)
    wire(x - 6, y + 30, x - 22, y + 30, w=1.5)
    wire(x - 22, y + 30, x - 22, y + 8, w=1.5)
    wire(x - 22, y + 8, x, y + 8, w=1.5)
    text(x + 18, y + 30, ref, 13, weight="bold")
    text(x + 18, y + 46, val, 11)
    return y + 60


def nfet(x, y, ref, pn, gate_net):
    """Power N-MOSFET horizontal: S at (x,y), D at (x+120,y), G stub below with net label."""
    cx = x + 60
    pwire((x, y), (x + 40, y))
    pwire((x + 80, y), (x + 120, y))
    add(f'<line x1="{x+40}" y1="{y}" x2="{x+40}" y2="{y+18}" {S}/>')
    add(f'<line x1="{x+80}" y1="{y}" x2="{x+80}" y2="{y+18}" {S}/>')
    add(f'<line x1="{x+32}" y1="{y+18}" x2="{x+88}" y2="{y+18}" stroke="#1a1a1a" stroke-width="3"/>')
    add(f'<line x1="{x+32}" y1="{y+28}" x2="{x+88}" y2="{y+28}" {S}/>')
    wire(cx, y + 28, cx, y + 84)
    add(f'<polygon points="{x+50},{y-22} {x+50},{y-8} {x+66},{y-15}" fill="none" stroke="#64748b" stroke-width="1.5"/>')
    wire(x + 66, y - 22, x + 66, y - 8, "#64748b", 1.5)
    wire(x + 40, y - 15, x + 50, y - 15, "#64748b", 1.5)
    wire(x + 66, y - 15, x + 80, y - 15, "#64748b", 1.5)
    wire(x + 40, y - 15, x + 40, y, "#64748b", 1.5)
    wire(x + 80, y - 15, x + 80, y, "#64748b", 1.5)
    text(x + 4, y - 10, "S", 12, color=GREY)
    text(x + 108, y - 10, "D", 12, color=GREY)
    text(cx + 6, y + 50, "G", 12, color=GREY)
    text(cx, y - 52, ref, 14, "middle", "bold")
    text(cx, y - 34, pn, 11, "middle", color=GREY)
    label(cx, y + 84, gate_net)


def nfet_v(x, y, ref, pn, gate_net):
    """Small N-MOSFET, drain at (x,y) top, source at (x,y+70), gate label on the left."""
    wire(x, y, x, y + 24)
    wire(x - 8, y + 24, x, y + 24)
    wire(x - 8, y + 46, x, y + 46)
    add(f'<line x1="{x-8}" y1="{y+18}" x2="{x-8}" y2="{y+52}" stroke="#1a1a1a" stroke-width="3"/>')
    add(f'<line x1="{x-16}" y1="{y+22}" x2="{x-16}" y2="{y+48}" {S}/>')
    wire(x - 40, y + 35, x - 16, y + 35)
    wire(x, y + 46, x, y + 70)
    add(f'<polygon points="{x-7},{y+46} {x-1},{y+42} {x-1},{y+50}" fill="#1a1a1a"/>')
    text(x + 8, y + 32, ref, 13, weight="bold")
    text(x + 8, y + 48, pn, 11, color=GREY)
    label(x - 40, y + 35, gate_net, "left")
    return y + 70


def ic_box(x, y, w, h, ref, pn, left, right):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eef2ff" stroke="#1a1a1a" stroke-width="2.5"/>')
    text(x + w / 2, y - 26, ref, 15, "middle", "bold")
    text(x + w / 2, y - 9, pn, 11, "middle", color=GREY)
    step = h / (len(left) + 1)
    for i, (pin, name, net) in enumerate(left):
        py = y + step * (i + 1)
        wire(x - 30, py, x, py)
        text(x + 8, py + 5, name, 13)
        text(x - 15, py - 6, str(pin), 11, "middle", color=GREY)
        if net == "GND":
            gnd(x - 30, py)
        elif net:
            label(x - 30, py, net, "left")
    step = h / (len(right) + 1)
    for i, (pin, name, net) in enumerate(right):
        py = y + step * (i + 1)
        wire(x + w, py, x + w + 30, py)
        text(x + w - 8, py + 5, name, 13, "end")
        text(x + w + 15, py - 6, str(pin), 11, "middle", color=GREY)
        if net == "GND":
            gnd(x + w + 30, py)
        elif net:
            label(x + w + 30, py, net)


def usbc_in(x, y, ref, title, cc1, cc2, rd1, rd2):
    """USB-C receptacle used as a power sink: VBUS out to the right at y, GND below; CC1/CC2 -> 5.1k Rd to GND."""
    add(f'<rect x="{x}" y="{y-30}" width="120" height="150" rx="6" fill="#f1f5f9" stroke="#1a1a1a" stroke-width="2"/>')
    text(x + 60, y - 40, ref, 14, "middle", "bold")
    text(x + 8, y + 5, "VBUS A4 A9 B4 B9", 10)
    text(x + 8, y + 35, "GND A1 A12 B1 B12", 10)
    text(x + 8, y + 50, "+ shell", 10, color=GREY)
    text(x + 8, y + 75, "CC1 A5", 11)
    text(x + 8, y + 105, "CC2 B5", 11)
    text(x + 60, y + 140, title, 12, "middle")
    text(x + 60, y + 156, "TYPE-C-31-M-12", 11, "middle", color=GREY)
    wire(x, y + 30, x - 20, y + 30)
    gnd(x - 20, y + 30)
    for dy, net, r in ((70, cc1, rd1), (100, cc2, rd2)):
        wire(x, y + dy, x - 20, y + dy)
        dot(x - 20, y + dy)
    # Rd resistors drawn to the left, down to ground
    for dy, r, rx in ((70, rd1, x - 100), (100, rd2, x - 45)):
        wire(x - 20, y + dy, rx, y + dy)
        gnd(rx, res_v(rx, y + dy, r, "5.1k"))
    return x + 120


# ------------------------------------------------------------------ frame
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
add(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
text(30, 44, "PowerMUX 5C Solid State ATS", 22, weight="bold")
text(30, 68, "5 V USB-C dual-input ideal-diode OR, up to 5 A · 2× MX74700T + 2× N-MOSFET · self-clearing diagnostics · rev A", 14, color=GREY)
text(W - 30, 44, "Blue = power path (≥4 mm pours, 1 oz)", 13, "end", color=BLUE)
text(W - 30, 64, "Yellow flags = net labels (same name = connected)", 13, "end", color="#92400e")


# ------------------------------------------------------------------ input channels
def channel(y, jref, cref, tvsref, rd1, rd2, qref, net, gate, title, cc1, cc2):
    xj = usbc_in(150, y, jref, title, cc1, cc2, rd1, rd2)
    node = xj + 40
    pwire((xj, y), (node, y))
    dot(node, y, BLUE)
    label_up(node, y - 30, net)
    wire(node, y - 30, node, y)
    xs = [node + 60, node + 170]
    xq = node + 390
    pwire((node, y), (xq, y))
    for xx in xs:
        dot(xx, y, BLUE)
    gnd(xs[0], cap_v(xs[0], y, cref, "100nF"))
    gnd(xs[1], diode_v(xs[1], y, tvsref, "SMF6.0A", "tvs"))
    text(node + 300, y + 84, "27k detector divider", 11, "middle", color=GREY)
    text(node + 300, y + 98, "also bleeds this node", 11, "middle", color=GREY)
    nfet(xq, y, qref, "BSC0906NS", gate)
    return xq + 120


ya, yb = 170, 430
dA = channel(ya, "J1", "C1", "D1", "R1", "R2", "Q1", "VIN_A", "GATE1", "Input A", "CC1_A", "CC2_A")
dB = channel(yb, "J2", "C2", "D2", "R3", "R4", "Q2", "VIN_B", "GATE2", "Input B", "CC1_B", "CC2_B")

# ------------------------------------------------------------------ OUT bus
xbus = dA + 40
pwire((dA, ya), (xbus, ya), (xbus, yb), (dB, yb))
dot(xbus, ya, BLUE)
dot(xbus, yb, BLUE)
pwire((xbus, ya), (1330, ya))
xl = xbus + 25
label_up(xl, ya - 30, "VOUT")
wire(xl, ya - 30, xl, ya)
dot(xl, ya, BLUE)
xc3, xc4, xd3 = xbus + 85, xbus + 175, xbus + 265
for xx in (xc3, xc4, xd3):
    dot(xx, ya, BLUE)
gnd(xc3, cap_v(xc3, ya, "C3", "100nF"))
gnd(xc4, cap_v(xc4, ya, "C4", "10uF 25V"))
gnd(xd3, diode_v(xd3, ya, "D3", "SMF6.0A", "tvs"))

jx = 1330
add(f'<rect x="{jx}" y="{ya-30}" width="150" height="150" rx="6" fill="#f1f5f9" stroke="#1a1a1a" stroke-width="2"/>')
text(jx + 75, ya - 40, "J3", 14, "middle", "bold")
text(jx + 10, ya + 5, "VBUS A4 A9 B4 B9", 10)
text(jx + 10, ya + 35, "GND + shell", 10)
text(jx + 10, ya + 75, "CC1 A5", 11)
text(jx + 10, ya + 105, "CC2 B5", 11)
text(jx + 75, ya + 140, "Output (source)", 12, "middle")
text(jx + 75, ya + 156, "TYPE-C-31-M-12", 11, "middle", color=GREY)
wire(jx, ya + 30, jx - 20, ya + 30)
gnd(jx - 20, ya + 30)
for dy, r in ((70, "R5"), (100, "R6")):
    wire(jx, ya + dy, jx - 30, ya + dy)
    xe = jx - 30
    res_h(xe - 70, ya + dy, r, "10k" if r == "R6" else "")
    label(xe - 70, ya + dy, "VOUT", "left")
text(jx - 80, ya + 188, "Rp 10k to VOUT on both CC pins", 11, "middle", color=GREY)
text(jx - 80, ya + 202, "= Type-C source advertising 3 A", 11, "middle", color=GREY)


# ------------------------------------------------------------------ controllers
def controller(x, y, ref, in_net, gate_net, cref, vcap_net):
    """MX74700T box at (x,y) 170x150. Left: VCAP, GND, EN. Right: CATHODE, GATE, ANODE."""
    w, h = 170, 150
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eef2ff" stroke="#1a1a1a" stroke-width="2.5"/>')
    text(x + w / 2, y - 30, ref, 15, "middle", "bold")
    text(x + w / 2, y - 12, "MX74700T (SOT-23-6)", 11, "middle", color=GREY)
    ys = [y + 35, y + 75, y + 115]
    for (pin, name), py in zip([(1, "VCAP"), (2, "GND"), (3, "EN")], ys):
        wire(x - 30, py, x, py)
        text(x + 8, py + 5, name, 13)
        text(x - 15, py - 6, str(pin), 11, "middle", color=GREY)
    for (pin, name, net), py in zip([(4, "CATHODE", "VOUT"), (5, "GATE", gate_net), (6, "ANODE", in_net)], ys):
        wire(x + w, py, x + w + 30, py)
        text(x + w - 8, py + 5, name, 13, "end")
        text(x + w + 15, py - 6, str(pin), 11, "middle", color=GREY)
        label(x + w + 30, py, net)
    gnd(x - 30, ys[1])
    label(x - 30, ys[2], in_net, "left")
    # charge-pump capacitor VCAP -> ANODE (input)
    node = x - 60
    wire(x - 30, ys[0], node, ys[0])
    wire(node, ys[0], node, ys[0] - 70)
    xr = node - 90
    wire(node, ys[0] - 70, xr + 60, ys[0] - 70)
    add(f'<line x1="{xr+60}" y1="{ys[0]-84}" x2="{xr+60}" y2="{ys[0]-56}" {S}/>')
    add(f'<line x1="{xr+52}" y1="{ys[0]-84}" x2="{xr+52}" y2="{ys[0]-56}" {S}/>')
    wire(xr + 52, ys[0] - 70, xr + 30, ys[0] - 70)
    label(xr + 30, ys[0] - 70, in_net, "left")
    text(xr + 56, ys[0] - 92, cref, 13, "middle", "bold")
    text(xr + 56, ys[0] - 40, "100nF", 12, "middle")


controller(310, 720, "U1", "VIN_A", "GATE1", "C5", "VCAP1")
controller(830, 720, "U2", "VIN_B", "GATE2", "C6", "VCAP2")
text(600, 905, "Each controller runs from its own input (ANODE) with EN tied high; its charge pump drives the MOSFET gate ~12 V above the source.", 12, "middle", color=GREY)
text(600, 921, "Forward drop regulated to 20 mV; reverse current (−11 mV) turns the gate off in ~0.45 µs.", 12, "middle", color=GREY)

# ------------------------------------------------------------------ status LEDs (top right)
text(1300, 640, "Green LEDs", 15, "middle", "bold")
for x, rref, dref, iso, det, title in ((1140, "R7", "D4", "D9", "DETA", "Input A OK"),
                                       (1300, "R8", "D5", "D10", "DETB", "Input B OK")):
    label_up(x, 690, "VOUT")
    yr = res_v(x, 690, rref, "2.2k")
    yn = yr + 34
    wire(x, yr, x, yn + 34)
    dot(x, yn)
    xd = diode_h(x, yn, iso, "1N4148W")
    label(xd, yn, det)
    yl = led_v(x, yn + 34, dref, "KT-0805G")
    gnd(x, yl)
    text(x, yl + 48, title, 13, "middle", "bold")
label_up(1470, 690, "VOUT")
yl = led_v(1470, res_v(1470, 690, "R9", "2.2k"), "D6", "")
gnd(1470, yl)
text(1470, yl + 48, "Output", 13, "middle", "bold")

# ------------------------------------------------------------------ diagnostics
Y0 = 990
add(f'<line x1="30" y1="{Y0-30}" x2="{W-30}" y2="{Y0-30}" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6 6"/>')
text(30, Y0, "Diagnostics (run straight from VOUT ≈ 5 V): per-input 4.4 V detectors, flashing red LED and alarm contact (all self-clearing)", 16, weight="bold")


def detector(x0, y0, vin, sen, det, rt, rb, rh, rpu, cf, with_switch, title):
    text(x0, y0 - 40, title, 14, weight="bold", color=BLUE)
    xa = x0 + 30
    label_up(xa, y0, vin)
    yn = res_v(xa, y0, rt, "12k")
    dot(xa, yn)
    wire(xa, yn, xa + 20, yn)
    label(xa + 20, yn, sen)
    gnd(xa, res_v(xa, yn, rb, "15k"))
    label_up(x0 + 190, y0, sen)
    gnd(x0 + 190, cap_v(x0 + 190, y0, cf, "1uF 50V"))
    xr = x0 + 300
    if with_switch:
        label_up(x0 + 300, y0, sen)
        gnd(x0 + 300, switch_v(x0 + 300, y0, "SW1", "TEST"))
        xr = x0 + 400
    label_up(xr, y0, "VOUT")
    yp = res_v(xr, y0, rpu, "47k")
    wire(xr, yp, xr + 20, yp)
    label(xr + 20, yp, det)
    label(x0 + 210, y0 + 200, det, "left")
    xe = res_h(x0 + 210, y0 + 200, rh, "220k")
    label(xe, y0 + 200, sen)


detector(40, Y0 + 80, "VIN_A", "SENA", "DETA", "R19", "R20", "R21", "R22", "C10", True, "Input A detector")
detector(600, Y0 + 80, "VIN_B", "SENB", "DETB", "R23", "R24", "R25", "R26", "C11", False, "Input B detector")

ic_box(1120, Y0 + 80, 170, 170, "U5", "LM393DR2G (SOIC-8)",
       [(3, "IN+A", "SENA"), (2, "IN−A", "REF"), (5, "IN+B", "SENB"), (6, "IN−B", "REF")],
       [(8, "VCC", "VOUT"), (1, "OUTA", "DETA"), (7, "OUTB", "DETB"), (4, "GND", "GND")])
label_up(1460, Y0 + 80, "VOUT")
yn = res_v(1460, Y0 + 80, "R18", "1.5k")
dot(1460, yn)
wire(1460, yn, 1440, yn)
label(1440, yn, "REF", "left")
gnd(1460, shuntref_v(1460, yn, "U6", "CJ431"))
text(1460, yn + 100, "2.495 V reference", 11, "middle", color=GREY)

# Row 2: FAULT_OK, U3, decoupling
Y1 = Y0 + 400
text(40, Y1 - 40, "Fault line (high = both inputs OK)", 14, weight="bold", color=BLUE)
label_up(70, Y1, "VOUT")
yn = res_v(70, Y1, "R27", "47k")
dot(70, yn)
wire(70, yn, 90, yn)
label(90, yn, "FAULT_OK")
for i, (d, netn) in enumerate((("D11", "DETA"), ("D12", "DETB"), ("D13", "CT"))):
    yy = Y1 + 20 + i * 70
    label(420, yy, "FAULT_OK", "left")
    xd = diode_h(420, yy, d, "1N4148W")
    label(xd, yy, netn)

ic_box(800, Y1 + 10, 170, 170, "U3", "LM393DR2G (SOIC-8)",
       [(3, "IN+A", "NODE_F"), (2, "IN−A", "CT"), (5, "IN+B", "REF"), (6, "IN−B", "FAULT_OK")],
       [(8, "VCC", "VOUT"), (1, "OUTA", "OUTA"), (7, "OUTB", "OUTB"), (4, "GND", "GND")])
for xx, c in ((1200, "C7"), (1290, "C8")):
    label_up(xx, Y1, "VOUT")
    gnd(xx, cap_v(xx, Y1, c, "100nF"))
text(1245, Y1 + 110, "C7 at U3 pin 8", 11, "middle", color=GREY)
text(1245, Y1 + 124, "C8 at U5 pin 8", 11, "middle", color=GREY)
text(1420, Y1 + 30, "TP1 VOUT", 12, "middle", color=GREY)
text(1420, Y1 + 46, "TP2 REF", 12, "middle", color=GREY)
text(1420, Y1 + 62, "TP3 GND", 12, "middle", color=GREY)

# Row 3: oscillator, red LED, alarm
Y2 = Y0 + 700
text(40, Y2 - 40, "U3A oscillator (≈1.3 Hz, 0.14 s flash)", 14, weight="bold", color=BLUE)
label_up(70, Y2, "VOUT")
yo = res_v(70, Y2, "R11", "47k")
wire(70, yo, 90, yo)
label(90, yo, "OUTA")
label_up(200, Y2, "VOUT")
yn = res_v(200, Y2, "R12", "100k")
dot(200, yn)
wire(200, yn, 220, yn)
label(220, yn, "NODE_F")
gnd(200, res_v(200, yn, "R13", "100k"))
label(420, Y2 + 10, "OUTA", "left")
xe = res_h(420, Y2 + 10, "R14", "100k")
label(xe, Y2 + 10, "NODE_F")
label(420, Y2 + 90, "OUTA", "left")
xe = res_h(420, Y2 + 90, "R15", "1M")
wire(xe, Y2 + 90, xe + 60, Y2 + 90)
label(xe + 60, Y2 + 90, "CT")
label(420, Y2 + 170, "OUTA", "left")
xd = diode_h(420, Y2 + 170, "D8", "1N4148W")
xe = res_h(xd, Y2 + 170, "R16", "150k")
label(xe, Y2 + 170, "CT")
label_up(760, Y2, "CT")
gnd(760, cap_v(760, Y2, "C9", "1uF 50V"))

text(980, Y2 - 40, "Red LED", 14, weight="bold", color=BLUE)
label_up(1010, Y2, "VOUT")
y1 = res_v(1010, Y2, "R10", "510R")
y3 = led_v(1010, y1, "D7", "KT-0603R", fill="#fca5a5")
gnd(1010, nfet_v(1010, y3, "Q3", "2N7002", "OUTA"))

text(1220, Y2 - 40, "Alarm contact (isolated)", 14, weight="bold", color=BLUE)
label_up(1250, Y2, "VOUT")
ya2 = res_v(1250, Y2, "R17", "1.5k")
bx, by = 1240, ya2 + 10
add(f'<rect x="{bx}" y="{by}" width="110" height="110" rx="4" fill="#f8fafc" stroke="#1a1a1a" stroke-width="2"/>')
text(bx + 55, by + 128, "U4 ICPL-356-50C", 12, "middle", "bold")
wire(1250, ya2, 1250, by)
text(bx + 14, by + 22, "1 A", 11, color=GREY)
text(bx + 14, by + 104, "2 K", 11, color=GREY)
text(bx + 72, by + 22, "4 C", 11, color=GREY)
text(bx + 72, by + 104, "3 E", 11, color=GREY)
add(f'<polygon points="{bx+28},{by+45} {bx+48},{by+45} {bx+38},{by+62}" fill="#fca5a5" stroke="#1a1a1a" stroke-width="1.5"/>')
wire(bx + 28, by + 62, bx + 48, by + 62, w=1.5)
wire(bx + 38, by + 30, bx + 38, by + 45, w=1.5)
wire(bx + 38, by + 62, bx + 38, by + 85, w=1.5)
wire(bx + 10, by + 30, bx + 38, by + 30, w=1.5)
wire(bx + 10, by + 85, bx + 38, by + 85, w=1.5)
wire(bx + 10, by, bx + 10, by + 30, w=1.5)
wire(bx + 70, by + 30, bx + 110, by + 30, w=1.5)
wire(bx + 70, by + 85, bx + 110, by + 85, w=1.5)
wire(bx + 70, by + 30, bx + 70, by + 85, w=1.5)
for dy in (48, 60):
    wire(bx + 52, by + dy, bx + 64, by + dy, w=1.2)
wire(bx + 10, by + 85, bx + 10, by + 150)
label(bx + 10, by + 150, "OUTB", "left")
jx = 1420
add(f'<rect x="{jx}" y="{by+5}" width="80" height="100" rx="6" fill="#f1f5f9" stroke="#1a1a1a" stroke-width="2"/>')
text(jx + 40, by - 2, "J4", 14, "middle", "bold")
text(jx + 8, by + 34, "1 C", 12)
text(jx + 8, by + 89, "2 E", 12)
wire(bx + 110, by + 30, jx, by + 30)
wire(bx + 110, by + 85, jx, by + 85)
text(jx + 40, by + 122, "2060-452 push-in", 11, "middle", color=GREY)
text(jx + 40, by + 136, "closed = OK", 11, "middle", "bold", color="#15803d")
text(jx + 40, by + 150, "open = ALARM", 11, "middle", "bold", color="#b91c1c")

NY = Y0 + 1000
notes = [
    "Both inputs ≥ 4.4 V: U5 outputs high → green A/B lit, FAULT_OK high → pulls CT high via D13 (U3A stopped, red off); U3B out low → U4 on → J4 closed.",
    "Either input below 4.38 V or missing: that U5 output goes low → its green LED off, FAULT_OK pulled low → U3A oscillates (red flashes); U3B out off → U4 off → J4 open.",
    "Input recovers above ~4.62 V: everything clears by itself. Hold SW1 to simulate input A failing. Board unpowered → J4 open (fail-safe).",
    "USB-C: each input presents 5.1k Rd on CC1/CC2 (a plain sink, so any USB-C brick turns its 5 V on); the output presents 10k Rp to VOUT (a 3 A Type-C source). No USB PD.",
]
for i, n in enumerate(notes):
    text(30, NY + 18 * i, n, 12, color=GREY)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
       + "\n".join(parts) + "\n</svg>\n")
with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print("wrote", out_path, len(svg))
