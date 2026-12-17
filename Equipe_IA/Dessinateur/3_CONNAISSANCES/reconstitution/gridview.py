import sys, warnings
warnings.filterwarnings("ignore")
import ezdxf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy
OX, OY = 286.0, 148.5   # origine du modèle (coin SO extérieur) dans la feuille
def view(dxf, out, x0, x1, y0, y1, px=1500, extra=None):
    """x0..y1 en pieds (repère du modèle)."""
    doc = ezdxf.readfile(dxf)
    w, h = (x1 - x0) * 12, (y1 - y0) * 12
    fig = plt.figure(figsize=(px / 100, px / 100 * h / w), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK, lineweight_scaling=1.0, min_lineweight=0.12)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    ax.set_xlim(OX + x0 * 12, OX + x1 * 12); ax.set_ylim(OY + y0 * 12, OY + y1 * 12)
    ax.set_position([0, 0, 1, 1]); fig.set_size_inches(px / 100, px / 100 * h / w)
    import numpy as np
    for xf in range(int(x0) - 1, int(x1) + 2):
        if xf < x0 or xf > x1: continue
        major = xf % 5 == 0
        ax.axvline(OX + xf * 12, color=(0.85, 0.1, 0.1, 0.55 if major else 0.18), lw=0.8 if major else 0.4, zorder=0)
        if major: ax.text(OX + xf * 12 + 1, OY + y0 * 12 + 2, f"{xf}'", color="r", fontsize=9, zorder=9)
    for yf in range(int(y0) - 1, int(y1) + 2):
        if yf < y0 or yf > y1: continue
        major = yf % 5 == 0
        ax.axhline(OY + yf * 12, color=(0.1, 0.1, 0.85, 0.55 if major else 0.18), lw=0.8 if major else 0.4, zorder=0)
        if major: ax.text(OX + x0 * 12 + 1, OY + yf * 12 + 1, f"{yf}'", color="b", fontsize=9, zorder=9)
    if extra: extra(ax)
    fig.savefig(out, dpi=100, facecolor="white"); plt.close(fig)
if __name__ == "__main__":
    f = "feuille-4_plan-du-rez-de-chaussee.dxf"
    view(f, "g_sw.png", -2, 28, -2, 24)
    view(f, "g_se.png", 22, 50, -2, 24)
    view(f, "g_nw.png", -16, 24, 20, 47, px=1600)
    view(f, "g_ne.png", 20, 50, 20, 47)
