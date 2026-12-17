#!/usr/bin/env python3
"""Rendu de validation par l'algorithme du peintre : quatre façades et deux vues isométriques."""
import pickle, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
sys.path.insert(0, ".")
from build3d_layers import LAYERS

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
faces = pickle.load(open(f"{OUT}/faces.pkl", "rb"))
LUM = np.array([0.45, -0.75, 0.55]); LUM = LUM / np.linalg.norm(LUM)


def vue(ax, d, up=(0, 0, 1), titre="", sans_terrain=False):
    d = np.array(d, float); d /= np.linalg.norm(d)
    r = np.cross(d, up); r /= np.linalg.norm(r)
    u = np.cross(r, d)
    polys, cols, depth = [], [], []
    for name, fs in faces.items():
        if sans_terrain and name == "A-TERRAIN":
            continue
        rgb = np.array(LAYERS[name][1]); a = LAYERS[name][3]
        for f in fs:
            P = np.array(f, float)
            n = np.cross(P[1] - P[0], P[2] - P[0])
            if np.linalg.norm(n) < 1e-9:
                continue
            n /= np.linalg.norm(n)
            if np.dot(n, d) > 0:
                n = -n
            sh = 0.55 + 0.45 * max(0.0, float(np.dot(n, -LUM) if np.dot(n, LUM) < 0 else 0.25 * abs(np.dot(n, LUM))))
            polys.append(np.c_[P @ r, P @ u]); cols.append((*np.clip(rgb * sh, 0, 1), a)); depth.append(P.mean(0) @ d)
    o = np.argsort(depth)[::-1]
    ax.add_collection(PolyCollection([polys[i] for i in o], facecolors=[cols[i] for i in o], edgecolors="none"))
    allp = np.vstack(polys)
    ax.set_xlim(allp[:, 0].min(), allp[:, 0].max()); ax.set_ylim(allp[:, 1].min(), allp[:, 1].max())
    ax.set_aspect("equal"); ax.set_axis_off(); ax.set_title(titre, fontsize=10)


fig, axs = plt.subplots(3, 2, figsize=(16, 14))
vue(axs[0, 0], (0, 1, 0), titre="Façade sud", sans_terrain=True)
vue(axs[0, 1], (0, -1, 0), titre="Façade nord", sans_terrain=True)
vue(axs[1, 0], (1, 0, 0), titre="Façade ouest", sans_terrain=True)
vue(axs[1, 1], (-1, 0, 0), titre="Façade est", sans_terrain=True)
vue(axs[2, 0], (0.75, 0.85, -0.45), titre="Isométrie sud-ouest")
vue(axs[2, 1], (-0.8, -0.8, -0.5), titre="Isométrie nord-est")
fig.tight_layout()
fig.savefig(f"{OUT}/rendu3d.png", dpi=80)
