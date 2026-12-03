"""Shaded renders of an STL with Z up (matplotlib). Usage: python3 -I cad/render.py model.stl outdir"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

mesh = trimesh.load(sys.argv[1])
out = Path(sys.argv[2])
tris = mesh.vertices[mesh.faces]
normals = mesh.face_normals

# (name, elevation, azimuth). Front of the camera faces -Y.
VIEWS = [("trois-quarts", 18, -125), ("trois-quarts-dos", 22, 55), ("face", 0, -90),
         ("dessus", 89.9, -90), ("dos", 0, 90)]


def render(name, elev, azim):
    fig = plt.figure(figsize=(8, 6), dpi=150)
    ax = fig.add_subplot(111, projection="3d", proj_type="ortho")
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    light = view + np.array([-0.4, -0.2, 0.8])
    light /= np.linalg.norm(light)
    shade = np.clip(normals @ light, 0, 1) * 0.65 + 0.3
    colors = np.stack([shade * 0.78, shade * 0.80, shade * 0.83, np.ones_like(shade)], axis=1)
    pc = Poly3DCollection(tris, facecolors=colors, edgecolors="none")
    ax.add_collection3d(pc)
    mins, maxs = mesh.bounds
    c = (mins + maxs) / 2
    r = (maxs - mins).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.savefig(out / f"rendu-{name}.png", bbox_inches="tight", pad_inches=0.02, facecolor="white")
    plt.close(fig)


for v in VIEWS:
    render(*v)
print("ok")
