"""Fit check: the case parts against the real board model and against each other.

Renders the base, the lid and the light pipes in their assembled positions with OpenSCAD, places the KiCad board model
(board/powermux5c_board.stl, exported with `kicad-cli pcb export stl`) inside them, adds datasheet-sized blocks for the
three USB-C receptacles and the alarm terminal (KiCad has no 3D models for those), and reports for each case part:
  - collisions: how deep any board or part surface reaches into it (should be none), and
  - the smallest gap to the board and its parts.
It also writes fit/assembly.png (shaded views, with the lid lifted) for a visual check.

Usage: python fit_check.py   (needs OpenSCAD, trimesh, matplotlib; set OPENSCAD if it isn't in the default folder)
"""
import os
import subprocess
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
OPENSCAD = os.environ.get("OPENSCAD", r"C:\Program Files\OpenSCAD (Nightly)\openscad.com")
SCAD = os.path.join(HERE, "powermux5c_case.scad")
OUT = os.path.join(HERE, "fit")
PCB_W, PCB_Z = 60.0, 6.0          # board width; floor (2) + standoffs (4) = height of the board's underside
HOLES = [(3.5, 3.5), (56.5, 3.5), (3.5, 46.5), (56.5, 46.5)]   # mounting holes (symmetric, so the same in both frames)


def render(part):
    path = os.path.join(OUT, part + ".stl")
    r = subprocess.run([OPENSCAD, "--backend=manifold", "-D", f'part="{part}"', "-o", path, SCAD],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(path):
        sys.exit(f"OpenSCAD failed for {part}:\n{r.stderr}")
    return trimesh.load(path, force="mesh")


def board():
    m = trimesh.load(os.path.join(HERE, "board", "powermux5c_board.stl"), force="mesh")
    # KiCad 3D export: x right, y up (the board's front edge at y = -50), z up from the board's underside.
    # Case frame: x = 60 - x_kicad, y = y_kicad (front at +50). Both together are a 180-degree turn about z.
    t = trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1])
    t[:3, 3] = [PCB_W, 0.0, PCB_Z]
    m.apply_transform(t)
    return m


def main():
    os.makedirs(OUT, exist_ok=True)
    base, lid, pipes, blocks = (render(p) for p in ("base", "lid_fit", "pipes_fit", "blocks_fit"))
    brd = board()
    parts = trimesh.util.concatenate([brd, blocks])
    pts = np.vstack([parts.sample(60000), parts.vertices])
    ok = True
    for name, solid in (("base", base), ("lid", lid), ("light pipes", pipes)):
        if not solid.is_watertight:
            print(f"{name}: mesh is not watertight, results unreliable"); ok = False
        lo, hi = solid.bounds[0] - 3, solid.bounds[1] + 3
        near = pts[np.all((pts > lo) & (pts < hi), axis=1)]
        d = np.concatenate([trimesh.proximity.signed_distance(solid, near[i:i + 1500])   # > 0 inside the solid
                            for i in range(0, len(near), 1500)])
        inside = d > 0.02
        if inside.any():
            ok = False
            p = near[inside][np.argmax(d[inside])]
            print(f"{name}: COLLISION, up to {d[inside].max():.2f} mm deep, deepest at x {p[0]:.1f} y {p[1]:.1f} z {p[2]:.1f}"
                  f" ({inside.sum()} sample points inside)")
        # the board rests on the standoffs and the lid pillars clamp it there: leave those contact areas out of the gap
        clamp = np.zeros(len(near), bool)
        for hx, hy in HOLES:
            clamp |= np.hypot(near[:, 0] - hx, near[:, 1] - hy) < 4.0
        free = ~inside & ~clamp
        k = np.argmax(d[free])
        p = near[free][k]
        print(f"{name}: smallest gap to the board and parts (away from the screw posts) {-d[free][k]:.2f} mm"
              f" at x {p[0]:.1f} y {p[1]:.1f} z {p[2]:.1f}")
    # the case parts against each other: the lid (and its pillars) must not run into the base
    for name, solid in (("lid", lid), ("light pipes", pipes)):
        clash = trimesh.boolean.intersection([base, solid], engine="manifold")
        vol = clash.volume if len(clash.faces) else 0.0
        if vol > 0.01:
            ok = False
            print(f"{name} vs base: COLLISION, {vol:.2f} mm3 overlapping, around x {clash.centroid[0]:.1f} "
                  f"y {clash.centroid[1]:.1f} z {clash.centroid[2]:.1f}")
        else:
            print(f"{name} vs base: no overlap")
    print("board model:", "watertight" if brd.is_watertight else "not watertight (fine for these checks)",
          "| extents", np.round(brd.extents, 2))
    lift = trimesh.transformations.translation_matrix([0, 0, 25])
    for m in (lid, pipes):
        m.apply_transform(lift)
    for m, n in ((base, "base"), (lid, "lid_lifted"), (pipes, "pipes_lifted"), (brd, "board"), (blocks, "blocks")):
        m.export(os.path.join(OUT, n + "_view.stl"))
    subprocess.run([sys.executable, os.path.join(HERE, "render_views.py"), os.path.join(OUT, "assembly.png"),
                    *(os.path.join(OUT, n + "_view.stl") for n in ("base", "board", "blocks", "lid_lifted", "pipes_lifted")),
                    "--views", "iso,iso_rear,front,rear", "--colors", "#c8ccd2,#2e7d4f,#b0b0b0,#e8e8ec,#f6f0c0"], check=True)
    print("RESULT:", "pass" if ok else "PROBLEMS FOUND")


if __name__ == "__main__":
    main()
