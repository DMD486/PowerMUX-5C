"""Shaded PNG views of STL files, rendered in software (trimesh + matplotlib, no OpenGL needed).

OpenSCAD's own PNG export needs an OpenGL framebuffer, which headless or sandboxed shells often lack. This draws the
same parts with flat shading instead, good enough to check shapes, openings and fit.

Usage:
  python render_views.py out.png part1.stl [part2.stl ...] [--views iso,front,rear,top] [--colors "#ccc,#2a7"]
Each view is one panel; all parts are drawn together in every panel.
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

VIEWS = {   # (elevation, azimuth) in degrees; the case's front is +y, its rear -y
    "iso": (28, -55), "iso_rear": (28, 125), "front": (8, 90), "rear": (8, -90),
    "top": (89, -90), "left": (8, 180), "right": (8, 0), "below": (-60, -55),
}


def shade(mesh, color, light=np.array([0.3, -0.5, 0.8])):
    light = light / np.linalg.norm(light)
    base = np.array(matplotlib.colors.to_rgb(color))
    k = 0.35 + 0.65 * np.clip(mesh.face_normals @ light, 0, 1)
    return np.clip(base[None, :] * k[:, None], 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("stls", nargs="+")
    ap.add_argument("--views", default="iso,front,rear,top")
    ap.add_argument("--colors", default="")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    meshes = [trimesh.load(p, force="mesh") for p in a.stls]
    palette = a.colors.split(",") if a.colors else ["#c8ccd2", "#2e7d4f", "#d9d9d9", "#e0b040", "#7aa6d8"]
    lo = np.min([m.bounds[0] for m in meshes], axis=0)
    hi = np.max([m.bounds[1] for m in meshes], axis=0)
    mid, span = (lo + hi) / 2, (hi - lo).max() / 2
    views = a.views.split(",")
    cols = min(2, len(views)); rows = (len(views) + cols - 1) // cols
    fig = plt.figure(figsize=(7 * cols, 5.5 * rows), dpi=110)
    for i, v in enumerate(views):
        ax = fig.add_subplot(rows, cols, i + 1, projection="3d")
        for j, m in enumerate(meshes):
            pc = Poly3DCollection(m.triangles, facecolors=shade(m, palette[j % len(palette)]), linewidths=0)
            ax.add_collection3d(pc)
        for setlim, c in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), mid):
            setlim(c - span, c + span)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(*VIEWS[v])
        ax.set_title(v)
        ax.set_axis_off()
    if a.title:
        fig.suptitle(a.title)
    plt.tight_layout()
    plt.savefig(a.out, facecolor="white")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
