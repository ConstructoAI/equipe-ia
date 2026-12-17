#!/usr/bin/env python3
"""Modèle 3D : DXF en 3DFACE (pouces, par calques) et GLB glTF 2.0 (mètres), à partir de modele.py."""
import json, math, os, struct, sys
import numpy as np
import ezdxf
from modele import *
from build3d_layers import LAYERS

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

ROUGH = {"A-VITRAGE": 0.05, "A-TOIT": 0.5, "A-FONDATION": 0.95, "A-TERRAIN": 1.0, "A-REV-PIERRE": 0.95}
METAL = {"A-TOIT": 0.3, "A-CHEMINEE": 0.5, "A-POTEAUX": 0.4}
faces = {k: [] for k in LAYERS}


def quad(layer, a, b, c, d=None):
    faces[layer].append([a, b, c] if d is None else [a, b, c, d])


def box(layer, x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    if x1 - x0 <= 1e-6 or y1 - y0 <= 1e-6 or z1 - z0 <= 1e-6:
        return
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    quad(layer, p[0], p[3], p[2], p[1]); quad(layer, p[4], p[5], p[6], p[7])
    quad(layer, p[0], p[1], p[5], p[4]); quad(layer, p[1], p[2], p[6], p[5])
    quad(layer, p[2], p[3], p[7], p[6]); quad(layer, p[3], p[0], p[4], p[7])


def prism(layer, axe, a0, a1, poly):
    """Polygone convexe (u, z) extrudé entre a0 et a1 ; axe 'x' : u = x, a = y ; axe 'y' : u = y, a = x."""
    def P(u, z, a):
        return (u, a, z) if axe == "x" else (a, u, z)
    n = len(poly)
    A = [P(u, z, a0) for u, z in poly]
    Bv = [P(u, z, a1) for u, z in poly]
    for i in range(1, n - 1):
        faces[layer].append([A[0], A[i + 1], A[i]])
        faces[layer].append([Bv[0], Bv[i], Bv[i + 1]])
    for i in range(n):
        j = (i + 1) % n
        quad(layer, A[i], A[j], Bv[j], Bv[i])


def clip(poly, zc, below):
    out, n = [], len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        ip = (p[1] <= zc + 1e-9) if below else (p[1] >= zc - 1e-9)
        iq = (q[1] <= zc + 1e-9) if below else (q[1] >= zc - 1e-9)
        if ip:
            out.append(p)
        if ip != iq and abs(q[1] - p[1]) > 1e-12:
            t = (zc - p[1]) / (q[1] - p[1])
            out.append((p[0] + t * (q[0] - p[0]), zc))
    return out if len(out) >= 3 else []


stats = {"fen": 0, "portes": 0}


def remplir(axe, a0, a1, u0, u1, zb, zt, kind):
    mid, fw = (a0 + a1) / 2, 2.5
    def Bx(layer, ua, ub, za, zz, e0, e1):
        if axe == "x":
            box(layer, ua, ub, e0, e1, za, zz)
        else:
            box(layer, e0, e1, ua, ub, za, zz)
    if kind == "baie":
        return
    if kind == "porte":
        Bx("A-PORTES", u0 + fw, u1 - fw, zb, zt - fw, mid - 1.0, mid + 1.0)
        Bx("A-FENETRES", u0, u0 + fw, zb, zt, mid - 2.4, mid + 2.4)
        Bx("A-FENETRES", u1 - fw, u1, zb, zt, mid - 2.4, mid + 2.4)
        Bx("A-FENETRES", u0 + fw, u1 - fw, zt - fw, zt, mid - 2.4, mid + 2.4)
        stats["portes"] += 1
        return
    Bx("A-FENETRES", u0, u0 + fw, zb, zt, mid - 2.4, mid + 2.4)
    Bx("A-FENETRES", u1 - fw, u1, zb, zt, mid - 2.4, mid + 2.4)
    Bx("A-FENETRES", u0 + fw, u1 - fw, zb, zb + fw, mid - 2.4, mid + 2.4)
    Bx("A-FENETRES", u0 + fw, u1 - fw, zt - fw, zt, mid - 2.4, mid + 2.4)
    n_div = 3 if (u1 - u0) >= 100 else (2 if (u1 - u0) > 40 else 1)   # meneaux (grandes fenêtres en trois sections)
    for i in range(1, n_div):
        c = u0 + (u1 - u0) * i / n_div
        Bx("A-FENETRES", c - 1.5, c + 1.5, zb + fw, zt - fw, mid - 2.4, mid + 2.4)
    Bx("A-VITRAGE", u0 + fw, u1 - fw, zb + fw, zt - fw, mid - 0.4, mid + 0.4)
    stats["portes" if kind == "patio" else "fen"] += 1


def mur(spec, layer_haut="A-REV-PIGNON"):
    axe, (a0, a1), (u0, u1) = spec["axe"], spec["a"], spec["u"]
    zb, am = spec["zb"], (spec["a"][0] + spec["a"][1]) / 2
    def top(u):
        if spec["zt"] == "toit":
            return z_sous_toit(u, am) if axe == "x" else z_sous_toit(am, u)
        return spec["zt"]
    holes = []
    for (o0, o1, sill, head, kind, tag) in spec["ouv"]:
        holes.append((o0, o1, Z_PLANCHER + sill, Z_PLANCHER + head))
        remplir(axe, a0, a1, o0, o1, Z_PLANCHER + sill, Z_PLANCHER + head, kind)
    brk = {u0, u1}
    for (o0, o1, *_r) in holes:
        brk.update([o0, o1])
    if axe == "y" and spec["zt"] == "toit":
        brk.add(TOITS["P"]["yr"])
    brk = sorted(b for b in brk if u0 - 1e-9 <= b <= u1 + 1e-9)
    for ua, ub in zip(brk, brk[1:]):
        if ub - ua < 1e-6:
            continue
        mu = (ua + ub) / 2
        ta, tb = top(ua + 1e-4), top(ub - 1e-4)
        hs = sorted([(hh[2], hh[3]) for hh in holes if hh[0] - 1e-6 <= mu <= hh[1] + 1e-6])
        segs, z = [], zb
        for (lo, hi) in hs:
            if lo > z + 1e-6:
                segs.append((z, lo, False))
            z = max(z, hi)
        segs.append((z, None, True))
        for (zlo, zhi, is_top) in segs:
            poly = [(ua, zlo), (ub, zlo), (ub, tb), (ua, ta)] if is_top else [(ua, zlo), (ub, zlo), (ub, zhi), (ua, zhi)]
            if is_top and max(ta, tb) <= zlo + 1e-6:
                continue
            if is_top and axe == "y" and spec["zt"] == "toit" and max(ta, tb) > Z_SABLIERE + 1e-6:
                lo_p, hi_p = clip(poly, Z_SABLIERE, True), clip(poly, Z_SABLIERE, False)
                if lo_p: prism(spec["rev"], axe, a0, a1, lo_p)
                if hi_p: prism(layer_haut, axe, a0, a1, hi_p)
            else:
                prism(spec["rev"], axe, a0, a1, poly)


def mur_troue(layer, axe, a0, a1, u0, u1, z0, z1, trous):
    """Mur rectangulaire percé de trous (u0, u1, zlo, zhi)."""
    brk = sorted({u0, u1, *[t[0] for t in trous], *[t[1] for t in trous]})
    for ua, ub in zip(brk, brk[1:]):
        mu = (ua + ub) / 2
        z = z0
        for (t0, t1, lo, hi) in sorted([t for t in trous if t[0] <= mu <= t[1]], key=lambda t: t[2]):
            if lo > z:
                prism(layer, axe, a0, a1, [(ua, z), (ub, z), (ub, lo), (ua, lo)])
            z = max(z, hi)
        if z < z1:
            prism(layer, axe, a0, a1, [(ua, z), (ub, z), (ub, z1), (ua, z1)])


# ---------------------------------------------------------------- terrain (boîte, marge d'environ 100 po)
box("A-TERRAIN", -250, X_ABRI1 + 100, -215, PROF + 100, -36, -0.5)

# ---------------------------------------------------------------- fondations, placage de pierre, fenêtres du sous-sol
zl, zh = Z_FEN_SS
fs = {m: [(u0, u1, zl, zh) for (mm, u0, u1) in FENETRES_SS if mm == m] for m in "SNOE"}
mur_troue("A-FONDATION", "x", 0, T_FOND, 0, X_ANN1, -36, Z_FOND, fs["S"])
mur_troue("A-FONDATION", "x", PROF - T_FOND, PROF, 0, X_ANN1, -36, Z_FOND, fs["N"])
mur_troue("A-FONDATION", "y", 0, T_FOND, T_FOND, PROF - T_FOND, -36, Z_FOND, fs["O"])
mur_troue("A-FONDATION", "y", X_ANN1 - T_FOND, X_ANN1, T_FOND, PROF - T_FOND, -36, Z_FOND, fs["E"])
tp = T_PIERRE
mur_troue("A-REV-PIERRE", "x", -tp, 0, -tp, X_ANN1 + tp, -0.5, Z_PLANCHER, fs["S"])
mur_troue("A-REV-PIERRE", "x", PROF, PROF + tp, -tp, X_ANN1 + tp, -0.5, Z_PLANCHER, fs["N"])
mur_troue("A-REV-PIERRE", "y", -tp, 0, 0, PROF, -0.5, Z_PLANCHER, fs["O"])
mur_troue("A-REV-PIERRE", "y", X_ANN1, X_ANN1 + tp, 0, PROF, -0.5, Z_PLANCHER, fs["E"])
for (m, u0, u1) in FENETRES_SS:
    if m in "SN":
        a0, a1 = (0, T_FOND) if m == "S" else (PROF - T_FOND, PROF)
        remplir("x", a0, a1, u0, u1, zl, zh, "fen")
    else:
        a0, a1 = (0, T_FOND) if m == "O" else (X_ANN1 - T_FOND, X_ANN1)
        remplir("y", a0, a1, u0, u1, zl, zh, "fen")

# planchers
box("A-PLANCHER", T_FOND, X_ANN1 - T_FOND, T_FOND, PROF - T_FOND, Z_FOND, Z_PLANCHER)

# ---------------------------------------------------------------- murs extérieurs et cloisons
for m in MURS_EXT:
    mur(m)
mur(MUR_ABRI)
for (x0, x1, y0, y1) in CLOISONS:
    hmax = 120.0 if x1 <= X_ANN0 else 96.0
    box("A-MURS-INT", x0, x1, y0, y1, Z_PLANCHER, Z_PLANCHER + hmax)

# ---------------------------------------------------------------- toiture à pignon
r = TOITS["P"]
def versant(y0, y1):
    z0, z1 = toit_z(r, y0), toit_z(r, y1)
    prism("A-TOIT", "y", r["x0"], r["x1"], [(y0, z0 - TOIT_E), (y1, z1 - TOIT_E), (y1, z1), (y0, z0)])
versant(r["ys"], r["yr"])
versant(r["yr"], r["yn"])
# bordures de rive (noires, minces) et fascias d'avant-toit
for x in (r["x0"], r["x1"] - 1.0):
    for (ya, yb) in ((r["ys"], r["yr"]), (r["yr"], r["yn"])):
        za, zb_ = toit_z(r, ya), toit_z(r, yb)
        prism("A-TOIT", "y", x, x + 1.0, [(ya, za - TOIT_E - 3), (yb, zb_ - TOIT_E - 3), (yb, zb_ + 0.5), (ya, za + 0.5)])

# ---------------------------------------------------------------- toits plats (complexe de 14 po) et rives de bois
for tpl in TOITS_PLATS:
    box("A-TOIT-PLAT", tpl["x0"], tpl["x1"], tpl["y0"], tpl["y1"], Z_TOIT_PLAT - E_TOIT_PLAT, Z_TOIT_PLAT)
    e_ = 1.0
    box("A-REV-BOIS", tpl["x0"] - e_, tpl["x1"] + e_, tpl["y0"] - e_, tpl["y0"], Z_TOIT_PLAT - E_TOIT_PLAT - 2, Z_TOIT_PLAT + 2)
    box("A-REV-BOIS", tpl["x0"] - e_, tpl["x1"] + e_, tpl["y1"], tpl["y1"] + e_, Z_TOIT_PLAT - E_TOIT_PLAT - 2, Z_TOIT_PLAT + 2)
    box("A-REV-BOIS", tpl["x1"], tpl["x1"] + e_, tpl["y0"], tpl["y1"], Z_TOIT_PLAT - E_TOIT_PLAT - 2, Z_TOIT_PLAT + 2)
    if tpl["nom"] == "AUVENT":
        box("A-REV-BOIS", tpl["x0"] - e_, tpl["x0"], tpl["y0"], tpl["y1"], Z_TOIT_PLAT - E_TOIT_PLAT - 2, Z_TOIT_PLAT + 2)

# ---------------------------------------------------------------- cheminée préfabriquée
c = CHEMINEE
box("A-CHEMINEE", c["x0"], c["x1"], c["y0"], c["y1"], toit_z(r, c["y1"]) - TOIT_E, c["ztop"])
box("A-CHEMINEE", c["x0"] - 2, c["x1"] + 2, c["y0"] - 2, c["y1"] + 2, c["ztop"], c["ztop"] + 2)
box("A-CHEMINEE", c["x0"] + 8, c["x1"] - 8, c["y0"] + 8, c["y1"] - 8, c["ztop"] + 2, c["ztop"] + 12)
box("A-CHEMINEE", c["x0"] + 4, c["x1"] - 4, c["y0"] + 4, c["y1"] - 4, c["ztop"] + 12, c["ztop"] + 14)
box("A-CHEMINEE", c["x0"], c["x1"], c["y0"], c["y1"], Z_PLANCHER, Z_PLANCHER + 34)   # poêle (volume simplifié)

# ---------------------------------------------------------------- perron, auvent, abri
p = PERRON
box("A-FONDATION", p["x0"], p["x1"], p["y0"], p["y1"], -0.5, Z_PERRON)
m = MARCHES_PERRON
hstep = Z_PERRON / m["n"]
for i in range(m["n"] - 1):
    box("A-FONDATION", m["x0"], m["x1"], m["y1"] - m["giron"] * (i + 1), m["y1"] - m["giron"] * i, -0.5, Z_PERRON - hstep * (i + 1))
for (px, py) in POTEAUX_AUVENT + POTEAUX_ABRI:
    box("A-POTEAUX", px - 3, px + 3, py - 3, py + 3, Z_PERRON if (px, py) in POTEAUX_AUVENT and p["x0"] <= px <= p["x1"] else 0,
        Z_TOIT_PLAT - E_TOIT_PLAT)
box("A-FONDATION", X_ANN1, X_ABRI1, 0, PROF - 6, -0.5, 1.0)                 # abri : sol de gravier compacté
for i in range(6):                                                          # bois de chauffage cordé (simplifié)
    box("A-GALERIE", X_ANN1 + 8, X_ANN1 + 30, 200 + i * 16, 214 + i * 16, 1, 48)

# ---------------------------------------------------------------- terrasse, escalier, garde-corps de verre
t = TERRASSE
box("A-GALERIE", t["x0"], t["x1"], t["y0"], t["y1"], Z_TERRASSE - 10, Z_TERRASSE)
for py in (30.0, 156.0, 282.0):
    box("A-GALERIE", -141.0, -135.0, py - 3, py + 3, 0, Z_TERRASSE - 10)
et = ESC_TERRASSE
hs_ = Z_TERRASSE / et["n"]
for i in range(et["n"] - 1):
    box("A-GALERIE", et["x0"], et["x1"], et["y1"] - et["giron"] * (i + 1), et["y1"] - et["giron"] * i, 0, Z_TERRASSE - hs_ * (i + 1))


def garde_corps(x0, y0, x1, y1, z0=Z_TERRASSE, hgc=36.0, pas=48.0):
    Lg = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(math.ceil(Lg / pas)))
    dx, dy = (x1 - x0) / Lg, (y1 - y0) / Lg
    for i in range(n + 1):
        tt = min(Lg, i * Lg / n)
        bx, by = x0 + dx * tt, y0 + dy * tt
        box("A-GARDE-CORPS", bx - 1.2, bx + 1.2, by - 1.2, by + 1.2, z0, z0 + hgc)
    box("A-GARDE-CORPS", min(x0, x1) - 1.3, max(x0, x1) + 1.3, min(y0, y1) - 1.3, max(y0, y1) + 1.3, z0 + hgc - 1.5, z0 + hgc + 0.5)
    box("A-VITRAGE", min(x0, x1) - 0.3, max(x0, x1) + 0.3, min(y0, y1) - 0.3, max(y0, y1) + 0.3, z0 + 3, z0 + hgc - 2)


garde_corps(t["x0"] + 2, t["y0"] + 2, et["x0"], t["y0"] + 2)
garde_corps(et["x1"], t["y0"] + 2, t["x1"] - 2, t["y0"] + 2)
garde_corps(t["x0"] + 2, t["y0"] + 2, t["x0"] + 2, t["y1"] - 2)
garde_corps(t["x0"] + 2, t["y1"] - 2, t["x1"] - 2, t["y1"] - 2)
# garde-corps du perron (36") et mains courantes des escaliers extérieurs (36" au-dessus du nez des marches)
for (x0_, y0_, x1_, y1_) in GARDE_CORPS_PERRON:
    ix = 1.5 if x0_ == x1_ == PERRON["x0"] else (-1.5 if x0_ == x1_ == PERRON["x1"] else 0.0)
    iy = 1.5 if y0_ == y1_ == PERRON["y0"] else 0.0
    garde_corps(x0_ + ix, y0_ + iy, x1_ + ix, y1_ + iy, z0=Z_PERRON)


def main_courante(x, yh, yb, zh, zb, hmc=36.0, n=12):
    for (yy, zz) in ((yh, zh), (yb, zb)):
        box("A-GARDE-CORPS", x - 1.0, x + 1.0, min(yy, yy + 1) - 1.0, max(yy, yy + 1), zz, zz + hmc)
    for i in range(n):
        ya, yb_ = yh + (yb - yh) * i / n, yh + (yb - yh) * (i + 1) / n
        za = zh + (zb - zh) * (i + 0.5) / n + hmc
        box("A-GARDE-CORPS", x - 0.8, x + 0.8, min(ya, yb_), max(ya, yb_), za - 0.8, za + 0.8)


for (x_, yh_, yb_, zh_, zb_) in MAINS_COURANTES:
    main_courante(x_, yh_, yb_, zh_, zb_)
# murets de 36" autour de la trémie de l'escalier (RDC) et murs de la cage au sous-sol
for (x0_, x1_, y0_, y1_) in MURETS:
    box("A-MURS-INT", x0_, x1_, y0_, y1_, Z_PLANCHER, Z_PLANCHER + 36)
for (x0_, x1_, y0_, y1_) in CAGE_SS:
    box("A-MURS-INT", x0_, x1_, y0_, y1_, Z_DALLE, Z_PLANCHER - 12)

# ---------------------------------------------------------------- bilan
bat = np.array([v for k in faces if k != "A-TERRAIN" for f in faces[k] for v in f])
bmn, bmx = bat.min(0), bat.max(0)
ntris = sum(sum(1 if len(f) == 3 else 2 for f in fs_) for fs_ in faces.values())
print("bbox bâtiment (po)", bmn.round(1), bmx.round(1), "faces", sum(len(f) for f in faces.values()), "tris", ntris, stats)

# ---------------------------------------------------------------- DXF 3D (pouces)
doc = ezdxf.new("R2010", setup=True)
doc.units = 1
doc.header["$INSUNITS"] = 1
from feuille import empreinte
doc.header.custom_vars.append("EMPREINTE_MODELE", empreinte())   # même empreinte que le jeu 2D
msp = doc.modelspace()
for name, (desc, real, code, alpha) in LAYERS.items():
    lay = doc.layers.add(name); lay.rgb = code; lay.description = desc
for name, fs_ in faces.items():
    for f in fs_:
        vs = list(f) + ([f[-1]] if len(f) == 3 else [])
        msp.add_3dface(vs, dxfattribs={"layer": name})
doc.saveas(f"{OUT}/maison-exemple_3d.dxf")
aud = ezdxf.readfile(f"{OUT}/maison-exemple_3d.dxf").audit()
print("DXF 3D audit erreurs:", len(aud.errors))

# ---------------------------------------------------------------- GLB (mètres, axes x, z, -y)
KM = 0.0254
names = list(LAYERS)
buf = bytearray()
bviews, accs, meshes, nodes, mats = [], [], [], [], []
def align4(b):
    while len(b) % 4:
        b.append(0)
lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
for mi, name in enumerate(names):
    desc, real, code, alpha = LAYERS[name]
    pos, idx = [], []
    for f in faces[name]:
        base = len(pos)
        for (x, y, z) in f:
            pos.append((x * KM, z * KM, -y * KM))
        idx += [base, base + 1, base + 2] if len(f) == 3 else [base, base + 1, base + 2, base, base + 2, base + 3]
    pa = np.array(pos, dtype=np.float32); ia = np.array(idx, dtype=np.uint32)
    off = len(buf); buf += pa.tobytes(); align4(buf)
    bviews.append({"buffer": 0, "byteOffset": off, "byteLength": pa.nbytes, "target": 34962})
    accs.append({"bufferView": len(bviews) - 1, "componentType": 5126, "count": len(pa), "type": "VEC3",
                 "min": pa.min(0).tolist(), "max": pa.max(0).tolist()})
    pacc = len(accs) - 1
    off = len(buf); buf += ia.tobytes(); align4(buf)
    bviews.append({"buffer": 0, "byteOffset": off, "byteLength": ia.nbytes, "target": 34963})
    accs.append({"bufferView": len(bviews) - 1, "componentType": 5125, "count": len(ia), "type": "SCALAR"})
    mt = {"name": name, "doubleSided": True,
          "pbrMetallicRoughness": {"baseColorFactor": [lin(real[0]), lin(real[1]), lin(real[2]), alpha],
                                   "metallicFactor": METAL.get(name, 0.0), "roughnessFactor": ROUGH.get(name, 0.75)}}
    if alpha < 1:
        mt["alphaMode"] = "BLEND"
    mats.append(mt)
    meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": pacc}, "indices": len(accs) - 1, "material": mi}]})
    nodes.append({"mesh": mi, "name": name})
gltf = {"asset": {"version": "2.0", "generator": "Trousse CAO - maison exemple"}, "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "materials": mats,
        "accessors": accs, "bufferViews": bviews, "buffers": [{"byteLength": len(buf)}]}
js = json.dumps(gltf, separators=(",", ":")).encode()
while len(js) % 4:
    js += b" "
total = 12 + 8 + len(js) + 8 + len(buf)
glb = struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js \
      + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf)
open(f"{OUT}/maison-exemple.glb", "wb").write(glb)
meta = {"layers": [{"name": n, "desc": LAYERS[n][0], "real": LAYERS[n][1], "code": [v / 255 for v in LAYERS[n][2]],
                    "alpha": LAYERS[n][3], "count": len(faces[n])} for n in names],
        "bbox_in": [bmn.round(1).tolist(), bmx.round(1).tolist()], "faces": sum(len(f) for f in faces.values()),
        "tris": ntris, "fen": stats["fen"], "portes": stats["portes"]}
json.dump(meta, open(f"{OUT}/meta3d.json", "w", encoding="utf-8"), ensure_ascii=False)
import pickle
pickle.dump({k: v for k, v in faces.items()}, open(f"{OUT}/faces.pkl", "wb"))
print("ok", len(glb) // 1024, "Ko GLB")
