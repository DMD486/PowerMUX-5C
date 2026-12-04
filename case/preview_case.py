"""Draw a dimensioned preview of the PowerMUX 5C case (mirrors the parameters in powermux5c_case.scad).

Not a substitute for an OpenSCAD render; it lets the design be reviewed without OpenSCAD installed.
Usage: python preview_case.py case_preview.png
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

out = sys.argv[1]
pcb_w, pcb_d, pcb_t = 60, 50, 1.6
holes = [(3.5, 3.5), (56.5, 3.5), (3.5, 46.5), (56.5, 46.5)]
wall = floor_t = lid_t = 2.0
side_gap, end_gap, standoff_h, above = 0.5, 0.2, 4, 7.0
pcb_z = floor_t + standoff_h
top_z = pcb_z + pcb_t
lid_z = top_z + above
ox0, ox1 = -side_gap - wall, pcb_w + side_gap + wall
oy0, oy1 = -end_gap - wall, pcb_d + end_gap + wall
H = lid_z + lid_t
rear_usb, front_usb = [13, 47], 20
usb_axis_z, usb_win = 1.63, (13.0, 7.5)
alarm_x = (44.55, 52.45)
leds = [(27.6, 46.6, "#16a34a"), (31.5, 46.6, "#16a34a"), (35.4, 46.6, "#16a34a"), (39.3, 46.6, "#dc2626")]
led_labels = [(27.6, 43.0, "A"), (31.5, 43.0, "B"), (35.4, 43.0, "O"), (39.3, 43.0, "A")]
sw = (10.8, 44.6)
alarm_release = [(46.5, 41.0), (50.5, 41.0)]
EDGE = "#334155"


def shell(ax):
    ax.add_patch(FancyBboxPatch((ox0, 0), ox1 - ox0, H, boxstyle="round,pad=0,rounding_size=1.2", fc="#e2e8f0", ec=EDGE))
    ax.plot([ox0 + 1, ox1 - 1], [lid_z, lid_z], color=EDGE, lw=0.7, ls="--")
    ax.plot([ox0 + 1, ox1 - 1], [top_z, top_z], color="#16a34a", lw=0.6, ls=":")


def usb(ax, x, label):
    cz = top_z + usb_axis_z
    ax.add_patch(FancyBboxPatch((x - usb_win[0] / 2, cz - usb_win[1] / 2), usb_win[0], usb_win[1],
                                boxstyle=f"round,pad=0,rounding_size={usb_win[1] / 2 - 0.01}", fc="white", ec=EDGE))
    ax.add_patch(FancyBboxPatch((x - 4.17, cz - 1.28), 8.34, 2.56, boxstyle="round,pad=0,rounding_size=1.2", fc="#9ca3af", ec="#4b5563"))
    ax.add_patch(Rectangle((x - 2.8, cz - 0.35), 5.6, 0.7, fc="#1f2937", ec="none"))
    ax.text(x, 2.6, label, ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")


fig = plt.figure(figsize=(15, 10.5), dpi=110)
fig.suptitle("PowerMUX 5C Solid State ATS: 3D-printed case proposal (rev A and rev B boards)", fontsize=15, fontweight="bold", x=0.02, ha="left")

# rear wall, seen from behind (same left-right as the top view)
ax = fig.add_subplot(2, 2, 1)
ax.set_title("Rear wall, seen from behind: inputs", fontsize=11)
shell(ax)
usb(ax, rear_usb[0], "IN A")
usb(ax, rear_usb[1], "IN B")
ax.annotate("", xy=(ox0, -2.5), xytext=(ox1, -2.5), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text((ox0 + ox1) / 2, -5.5, f"{ox1 - ox0:.1f} mm wide", ha="center", fontsize=9)
ax.annotate("", xy=(ox1 + 2.5, 0), xytext=(ox1 + 2.5, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(ox1 + 3.5, H / 2, f"{H:.1f} mm", ha="right", va="center", fontsize=9)
ax.set_xlim(ox1 + 14, ox0 - 3); ax.set_ylim(-8, H + 4); ax.set_aspect("equal"); ax.axis("off")   # seen from behind: mirrored

# front wall, seen from in front (same left-right as the top view)
ax = fig.add_subplot(2, 2, 2)
ax.set_title("Front wall, seen from in front: outputs", fontsize=11)
shell(ax)
usb(ax, front_usb, "OUT")
ax.add_patch(Rectangle((alarm_x[0] - 0.4, top_z + 0.3), alarm_x[1] - alarm_x[0] + 0.8, 4.5, fc="white", ec=EDGE))
for p in (46.5, 50.5):
    ax.add_patch(Circle((p, top_z + 2.2), 1.2, fc="#d1d5db", ec=EDGE))
ax.text(sum(alarm_x) / 2, 3.0, "ALARM", ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")
ax.set_xlim(ox0 - 14, ox1 + 3); ax.set_ylim(-8, H + 4); ax.set_aspect("equal"); ax.axis("off")

# lid plan, as seen standing at the front
ax = fig.add_subplot(2, 2, 3)
ax.set_title("Lid, top view (front edge at the bottom)", fontsize=11)
ax.add_patch(FancyBboxPatch((ox0, oy0), ox1 - ox0, oy1 - oy0, boxstyle="round,pad=0,rounding_size=3", fc="#f8fafc", ec=EDGE))
for hx, hy in holes:
    ax.add_patch(Circle((hx, hy), 3.5, fc="white", ec=EDGE)); ax.add_patch(Circle((hx, hy), 1.7, fc="#94a3b8", ec="none"))
for x, y, c in leds:
    ax.add_patch(Circle((x, y), 1.65, fc=c, ec=EDGE))
for x, y, name in led_labels:
    ax.text(x, y, name, ha="center", va="center", fontsize=6.0, fontweight="bold")
ax.add_patch(Circle(sw, 2.75, fc="white", ec=EDGE, ls="--")); ax.add_patch(Circle(sw, 1.3, fc="#111827", ec="none"))
ax.text(sw[0], sw[1] - 3.6, "T", ha="center", va="center", fontsize=7.5, fontweight="bold")
for x, y in alarm_release:
    ax.add_patch(Circle((x, y), 1.3, fc="white", ec=EDGE))
ax.text(48.5, 39.6, "alarm release", ha="center", fontsize=6.5, color="#64748b")
ax.text(pcb_w / 2, 19, "PowerMUX 5C", ha="center", va="center", fontsize=13, fontweight="bold", color="#64748b")
ax.text(pcb_w / 2, oy0 - 3, "REAR: inputs", ha="center", fontsize=8, color="#475569")
ax.text(pcb_w / 2, oy1 + 4.5, "FRONT: outputs + alarm", ha="center", fontsize=8, color="#475569")
ax.annotate("", xy=(ox1 + 3, oy0), xytext=(ox1 + 3, oy1), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(ox1 + 4, (oy0 + oy1) / 2, f"{oy1 - oy0:.1f} mm", va="center", fontsize=9, rotation=90)
ax.set_xlim(ox0 - 3, ox1 + 9); ax.set_ylim(oy1 + 7, oy0 - 6); ax.set_aspect("equal"); ax.axis("off")

# side section
ax = fig.add_subplot(2, 2, 4)
ax.set_title("Side section: heights", fontsize=11)
ax.add_patch(Rectangle((oy0, 0), oy1 - oy0, floor_t, fc="#cbd5e1", ec=EDGE))
ax.add_patch(Rectangle((oy0, 0), wall, lid_z, fc="#e2e8f0", ec=EDGE))
ax.add_patch(Rectangle((oy1 - wall, 0), wall, lid_z, fc="#e2e8f0", ec=EDGE))
ax.add_patch(Rectangle((oy0, lid_z), oy1 - oy0, lid_t, fc="#f1f5f9", ec=EDGE))
ax.add_patch(Rectangle((0, pcb_z), pcb_d, pcb_t, fc="#166534", ec="none"))
ax.add_patch(Rectangle((-0.99, top_z), 7.35, 3.26, fc="#9ca3af", ec="none"))
ax.add_patch(Rectangle((pcb_d - 11.55, top_z), 11.5, 4.5, fc="#9ca3af", ec="none"))
ax.text(3.0, top_z + 1.6, "USB-C 3.3", ha="center", va="center", fontsize=7)
ax.text(pcb_d - 5.8, top_z + 2.25, "J4 4.5", ha="center", va="center", fontsize=7)
ax.text(24, lid_z - 1.6, f"lid underside {above} mm above the board", ha="center", fontsize=8)
ax.text(24, pcb_z - 1.6, "4x M3x12 through lid pillars + board", ha="center", fontsize=7, color="#475569")
ax.text(24, pcb_z - 3.4, "board on 4 mm standoffs, M3 heat-set inserts", ha="center", fontsize=7)
ax.annotate("", xy=(oy0 - 3, 0), xytext=(oy0 - 3, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(oy0 - 4, H / 2, f"{H:.1f}", ha="right", va="center", fontsize=9)
ax.text(oy0 + 1, H + 1.5, "rear", fontsize=8); ax.text(oy1 - 5, H + 1.5, "front", fontsize=8)
ax.set_xlim(oy0 - 10, oy1 + 3); ax.set_ylim(-4, H + 5); ax.set_aspect("equal"); ax.axis("off")

plt.tight_layout(rect=(0, 0, 1, 0.95))
plt.savefig(out, facecolor="white")
print("wrote", out, f"outside {ox1 - ox0:.1f} x {oy1 - oy0:.1f} x {H:.1f} mm")
