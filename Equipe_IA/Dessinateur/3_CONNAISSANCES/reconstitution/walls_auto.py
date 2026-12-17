import ezdxf, math, json
OX, OY = 286.0, 148.5
d = ezdxf.readfile("feuille-4_plan-du-rez-de-chaussee.dxf")
H, V = [], []
for e in d.modelspace():
    if e.dxftype() not in ("LINE", "LWPOLYLINE") or e.dxf.layer not in ("TRAIT-FORT", "TRAIT-NORMAL"):
        continue
    pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)] if e.dxftype() == "LINE" else [(p[0], p[1]) for p in e.get_points()]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if L < 20: continue
        x0, y0, x1, y1 = a[0]-OX, a[1]-OY, b[0]-OX, b[1]-OY
        if abs(y0-y1) < .05: H.append((min(x0,x1), max(x0,x1), y0, e.dxf.layer))
        elif abs(x0-x1) < .05: V.append((min(y0,y1), max(y0,y1), x0, e.dxf.layer))
def pairs(S, lo, hi):
    out = []
    for i, a in enumerate(S):
        for b in S[i+1:]:
            g = abs(a[2]-b[2])
            if lo <= g <= hi:
                o0, o1 = max(a[0], b[0]), min(a[1], b[1])
                if o1-o0 >= 10: out.append((round(o0,1), round(o1,1), round(min(a[2],b[2]),1), round(max(a[2],b[2]),1)))
    return sorted(set(out))
# bbox plan
def inplan(x0,x1,y0,y1): return -1 < x0 and x1 < 570 and -1 < y0 and y1 < 520
wh = [p for p in pairs(H, 3.0, 9.5) if inplan(p[0],p[1],p[2],p[3])]
wv = [p for p in pairs(V, 3.0, 9.5) if inplan(p[2],p[3],p[0],p[1])]
json.dump({"h": wh, "v": wv}, open("walls_auto.json", "w"))
print(len(wh), len(wv))
def over(ax):
    from matplotlib.patches import Rectangle
    for (u0,u1,a0,a1) in wh: ax.add_patch(Rectangle((OX+u0, OY+a0), u1-u0, a1-a0, fc=(1,0,0,.35), ec="r", lw=.5, zorder=8))
    for (u0,u1,a0,a1) in wv: ax.add_patch(Rectangle((OX+a0, OY+u0), a1-a0, u1-u0, fc=(0,.5,1,.35), ec="b", lw=.5, zorder=8))
from gridview import view
view("feuille-4_plan-du-rez-de-chaussee.dxf", "auto_all.png", -2, 48, -2, 46, px=2200, extra=over)
