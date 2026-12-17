import sys, warnings
warnings.filterwarnings("ignore")
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, LinePolicy

def render(dxf_path, out, dpi=100, fmt=None):
    doc = ezdxf.readfile(dxf_path)
    fig = plt.figure(figsize=(22, 17))
    ax = fig.add_axes([0, 0, 1, 1])
    ctx = RenderContext(doc)
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK,
                        lineweight_scaling=1.0, min_lineweight=0.12)
    Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    ax.set_xlim(0, 1100); ax.set_ylim(0, 850); ax.set_aspect("equal"); ax.axis("off")
    fig.set_size_inches(22, 17)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, 1100); ax.set_ylim(0, 850)
    fig.savefig(out, dpi=dpi, facecolor="white")
    plt.close(fig)

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 100)
