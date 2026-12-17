import sys, json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import ezdxf
doc = ezdxf.readfile("m3d/maison-exemple_3d.dxf")
meta = json.load(open("m3d/meta3d.json"))
col = {l["name"]: l["real"] for l in meta["layers"]}
tris, cols = [], []
for e in doc.modelspace().query("3DFACE"):
    v = [np.array(e.dxf.get(k).xyz) for k in ("vtx0","vtx1","vtx2","vtx3")]
    pts = [v[0], v[1], v[2]] + ([v[3]] if not np.allclose(v[2], v[3]) else [])
    if e.dxf.layer == "A-TERRAIN": continue
    tris.append(np.array(pts)); cols.append(col[e.dxf.layer])
def render(az, el, out, hide=()):
    a, b = np.radians(az), np.radians(el)
    # vue depuis la direction (az mesuré depuis +x vers +y), élévation b
    d = np.array([np.cos(b)*np.cos(a), np.cos(b)*np.sin(a), np.sin(b)])  # vecteur vers la caméra
    r = np.cross([0,0,1], d); r /= np.linalg.norm(r); u = np.cross(d, r)
    polys, depth, fc = [], [], []
    for p, c in zip(tris, cols):
        n = np.cross(p[1]-p[0], p[2]-p[0]); nn = np.linalg.norm(n)
        if nn < 1e-9: continue
        n /= nn
        if np.dot(n, d) < 0: n = -n
        sh = 0.55 + 0.45*max(0, np.dot(n, np.array([0.4,-0.5,0.77])/np.linalg.norm([0.4,-0.5,0.77])))
        polys.append(np.c_[p@r, p@u]); depth.append((p@d).mean()); fc.append(tuple(min(1,x*sh) for x in c))
    o = np.argsort(depth)
    fig = plt.figure(figsize=(12, 7), dpi=100); ax = fig.add_axes([0,0,1,1])
    ax.add_collection(PolyCollection([polys[i] for i in o], facecolors=[fc[i] for i in o], edgecolors=[tuple(x*0.55 for x in fc[i]) for i in o], linewidths=0.15))
    allp = np.vstack(polys); ax.set_xlim(allp[:,0].min()-20, allp[:,0].max()+20); ax.set_ylim(allp[:,1].min()-20, allp[:,1].max()+20)
    ax.set_aspect("equal"); ax.axis("off"); fig.savefig(out, facecolor="#e9edf0"); plt.close(fig)
for name, az, el in (("est", 0, 0), ("sud", -90, 0), ("ouest", 180, 0), ("nord", 90, 0), ("iso", -35, 28), ("iso2", -150, 28)):
    render(az, el, f"pv_{name}.png")
