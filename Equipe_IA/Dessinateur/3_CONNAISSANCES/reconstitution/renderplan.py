import warnings; warnings.filterwarnings("ignore")
import sys, ezdxf, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
src, out = sys.argv[1], sys.argv[2]
doc=ezdxf.readfile(src)
fig=plt.figure(figsize=(22,17)); ax=fig.add_axes([0,0,1,1])
cfg=Configuration(background_policy=BackgroundPolicy.WHITE,color_policy=ColorPolicy.COLOR,lineweight_scaling=1.0,min_lineweight=0.12)
Frontend(RenderContext(doc),MatplotlibBackend(ax),config=cfg).draw_layout(doc.modelspace(),finalize=True)
ax.set_xlim(0,1100);ax.set_ylim(0,850);ax.set_aspect('equal')
fig.savefig(out,dpi=int(sys.argv[3]) if len(sys.argv)>3 else 100,facecolor='white')
