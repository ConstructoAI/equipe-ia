#!/usr/bin/env python3
"""Modèle 3D : DXF en 3DFACE (pouces, par calques) et GLB glTF 2.0 (mètres), à partir de modele.py.

Adapté de la trousse pour le plan test : deux niveaux, toiture en T avec noues, terrain en pente, porche en retrait."""
import json, math, os, struct, sys
import numpy as np
import ezdxf
from modele import *
from build3d_layers import LAYERS

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

ROUGH = {"A-VITRAGE": 0.05, "A-TOIT": 0.4, "A-FONDATION": 0.95, "A-TERRAIN": 1.0, "A-REV-PIERRE": 0.95, "A-REV-METAL": 0.5}
METAL = {"A-TOIT": 0.55, "A-CHEMINEE": 0.5, "A-POTEAUX": 0.4, "A-REV-METAL": 0.3, "A-RIVE": 0.3}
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


def plaque(layer, pts, zf, e):
    """Plaque d'épaisseur e sous la surface z = zf(x, y) ; pts = polygone convexe en plan, sens antihoraire."""
    n = len(pts)
    top = [(x, y, zf(x, y)) for x, y in pts]
    bot = [(x, y, zf(x, y) - e) for x, y in pts]
    for i in range(1, n - 1):
        faces[layer].append([top[0], top[i], top[i + 1]])
        faces[layer].append([bot[0], bot[i + 1], bot[i]])
    for i in range(n):
        j = (i + 1) % n
        quad(layer, bot[i], bot[j], top[j], top[i])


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


def remplir(axe, a0, a1, u0, u1, zb, zt, kind, tag=""):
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
    n_div = MENEAUX.get(tag, 3 if (u1 - u0) >= 90 else (2 if (u1 - u0) > 40 else 1))   # meneaux
    for i in range(1, n_div):
        c = u0 + (u1 - u0) * i / n_div
        Bx("A-FENETRES", c - 1.5, c + 1.5, zb + fw, zt - fw, mid - 2.4, mid + 2.4)
    Bx("A-VITRAGE", u0 + fw, u1 - fw, zb + fw, zt - fw, mid - 0.4, mid + 0.4)
    stats["portes" if kind == "patio" else "fen"] += 1


def mur(spec, layer_haut="A-REV-PIGNON"):
    axe, (a0, a1), (u0, u1) = spec["axe"], spec["a"], spec["u"]
    zb, am = spec["zb"], (spec["a"][0] + spec["a"][1]) / 2
    zr_ = spec["zref"]
    def top(u):
        if spec["zt"] == "toit":
            return z_sous_toit(u, am) if axe == "x" else z_sous_toit(am, u)
        return spec["zt"]
    holes = []
    for (o0, o1, sill, head, kind, tag) in spec["ouv"]:
        holes.append((o0, o1, zr_ + sill, zr_ + head))
        remplir(axe, a0, a1, o0, o1, zr_ + sill, zr_ + head, kind, tag)
    brk = {u0, u1}
    for (o0, o1, *_r) in holes:
        brk.update([o0, o1])
    brk.update(spec.get("brk", []))
    if axe == "y" and spec["zt"] == "toit" and u0 < TOITS["P"]["yr"] < u1:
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
            if is_top and axe == "y" and spec["zt"] == "toit" and spec["rev"] == "A-REV-BOIS" and max(ta, tb) > Z_SABLIERE + 1e-6:
                lo_p, hi_p = clip(poly, Z_SABLIERE, True), clip(poly, Z_SABLIERE, False)
                if lo_p: prism(spec["rev"], axe, a0, a1, lo_p)
                if hi_p: prism(layer_haut, axe, a0, a1, hi_p)
            else:
                prism(spec["rev"], axe, a0, a1, poly)


def mur_troue(layer, axe, a0, a1, u0, u1, z0, z1, trous):
    """Mur rectangulaire percé de trous (u0, u1, zlo, zhi)."""
    brk = sorted({u0, u1, *[t[0] for t in trous if u0 <= t[0] <= u1], *[t[1] for t in trous if u0 <= t[1] <= u1]})
    for ua, ub in zip(brk, brk[1:]):
        mu = (ua + ub) / 2
        z = z0
        for (t0, t1, lo, hi) in sorted([t for t in trous if t[0] <= mu <= t[1]], key=lambda t: t[2]):
            if lo > z:
                prism(layer, axe, a0, a1, [(ua, z), (ub, z), (ub, lo), (ua, lo)])
            z = max(z, hi)
        if z < z1:
            prism(layer, axe, a0, a1, [(ua, z), (ub, z), (ub, z1), (ua, z1)])


# ---------------------------------------------------------------- terrain en pente (maillage, marge d'environ 100 po)
TX = [-190.0, -60.0, 0.0, L_PRINC, L_PRINC + 110.0]
TY = sorted({-150.0, -48.0, 0.0, Y_P0, Y_RET0, Y_P1, Y_P1 + 110.0})


def z_terrain(x, y):
    z = z_sol(y)
    if x < -60.0:                                   # le sol descend aussi vers l'ouest, devant le porche
        z -= (-60.0 - x) / 6.0
    return z - 0.5


for xa, xb in zip(TX, TX[1:]):
    for ya, yb in zip(TY, TY[1:]):
        quad("A-TERRAIN", (xa, ya, z_terrain(xa, ya)), (xb, ya, z_terrain(xb, ya)), (xb, yb, z_terrain(xb, yb)), (xa, yb, z_terrain(xa, yb)))
# jupes et fond : le terrain forme un bloc plein, sinon la fondation enterrée se voit sous le bord du maillage
Z_JUPE = Z_SEM_AILE_BAS - 8
for xa, xb in zip(TX, TX[1:]):
    for y_ in (TY[0], TY[-1]):
        quad("A-TERRAIN", (xa, y_, z_terrain(xa, y_)), (xb, y_, z_terrain(xb, y_)), (xb, y_, Z_JUPE), (xa, y_, Z_JUPE))
for ya, yb in zip(TY, TY[1:]):
    for x_ in (TX[0], TX[-1]):
        quad("A-TERRAIN", (x_, ya, z_terrain(x_, ya)), (x_, yb, z_terrain(x_, yb)), (x_, yb, Z_JUPE), (x_, ya, Z_JUPE))
quad("A-TERRAIN", (TX[0], TY[0], Z_JUPE), (TX[-1], TY[0], Z_JUPE), (TX[-1], TY[-1], Z_JUPE), (TX[0], TY[-1], Z_JUPE))

# ---------------------------------------------------------------- fondations (fenêtres de sous-sol découpées)
ZF0 = Z_SEM_AILE_HAUT
fsS = [(u0, u1, z0, z1) for (m_, u0, u1, z0, z1) in FENETRES_SS if m_ == "S"]
fsN = [(u0, u1, z0, z1) for (m_, u0, u1, z0, z1) in FENETRES_SS if m_ == "N"]
fsO = [(u0, u1, z0, z1) for (m_, u0, u1, z0, z1) in FENETRES_SS if m_ == "O"]
fsE = [(u0, u1, z0, z1) for (m_, u0, u1, z0, z1) in FENETRES_SS if m_ == "E"]
mur_troue("A-FONDATION", "x", 0, T_FOND, X_A0, X_A1, ZF0, Z_FOND, fsS)
mur_troue("A-FONDATION", "y", X_A0, X_A0 + T_FOND, T_FOND, Y_P0, ZF0, Z_FOND, [])
mur_troue("A-FONDATION", "y", X_A1 - T_FOND, X_A1, T_FOND, Y_P1 - T_FOND, ZF0, Z_FOND, fsE)
mur_troue("A-FONDATION", "x", Y_P0, Y_P0 + T_FOND, 0, X_A0 + T_FOND, ZF0, Z_FOND, [])
mur_troue("A-FONDATION", "y", 0, T_FOND, Y_P0 + T_FOND, Y_RET0, Z_SEMELLE_HAUT, Z_FOND, fsO)
mur_troue("A-FONDATION", "x", Y_RET0, Y_RET0 + T_FOND, 0, X_RET + T_FOND, Z_SEMELLE_HAUT, Z_FOND, [])
mur_troue("A-FONDATION", "y", X_RET, X_RET + T_FOND, Y_RET0 + T_FOND, Y_P1 - T_FOND, Z_SEMELLE_HAUT, Z_FOND, [])
mur_troue("A-FONDATION", "x", Y_P1 - T_FOND, Y_P1, 0, X_A1, Z_SEMELLE_HAUT, Z_FOND, fsN)
for (m_, u0, u1, z0, z1) in FENETRES_SS:
    if m_ == "S":
        remplir("x", 0, T_FOND, u0, u1, z0, z1, "fen")
    elif m_ == "N":
        remplir("x", Y_P1 - T_FOND, Y_P1, u0, u1, z0, z1, "fen")
    elif m_ == "O":
        remplir("y", 0, T_FOND, u0, u1, z0, z1, "fen")
    else:
        remplir("y", X_A1 - T_FOND, X_A1, u0, u1, z0, z1, "fen")

# ---------------------------------------------------------------- planchers
for (x0_, x1_, y0_, y1_) in ((T_FOND, X_A1 - T_FOND, Y_P0 + T_FOND, Y_RET0 - 4.5), (X_RET + T_FOND, X_A1 - T_FOND, Y_RET0 - 4.5, Y_P1 - T_FOND),
                             (X_A0 + T_FOND, X_A1 - T_FOND, T_FOND, Y_P0 + T_FOND)):
    box("A-PLANCHER", x0_, x1_, y0_, y1_, Z_FOND, Z_PLANCHER)
for (x0_, x1_, y0_, y1_) in ((4.5, X_A1 - 4.5, Y_P0 + 4.5, Y_P1 - 4.5), (X_A0 + 4.5, X_A1 - 4.5, 4.5, Y_P0 + 4.5)):
    box("A-PLANCHER-E2", x0_, x1_, y0_, y1_, Z_E2 - 14.0, Z_E2)

# ---------------------------------------------------------------- murs extérieurs et cloisons
for m in MURS_EXT + MURS_E2:
    mur(m)
for (x0, x1, y0, y1) in CLOISONS:
    box("A-MURS-INT", x0, x1, y0, y1, Z_PLANCHER, Z_PLANCHER + 97.0)
for (x0, x1, y0, y1) in CLOISONS_E2:
    box("A-MURS-INT-E2", x0, x1, y0, y1, Z_E2, Z_E2 + 80.0)
for (x0, x1, y0, y1) in MURETS_E2:
    box("A-MURS-INT-E2", x0, x1, y0, y1, Z_E2, Z_E2 + 36.0)
for (c_, a_, b_, axe_) in COULISSANTES + COULISSANTES_E2:
    pass

# ---------------------------------------------------------------- bandeaux et colonnes d'acier noir (photo)
for (lay, x0, x1, y0, y1, z0, z1) in BANDES:
    box(lay, x0, x1, y0, y1, z0, z1)

# ---------------------------------------------------------------- toiture du corps principal (versants 10:12)
r = TOITS["P"]
zp = lambda x, y: toit_z(r, y)
plaque("A-TOIT", [(r["x0"], r["ys"]), (r["x1"], r["ys"]), (r["x1"], r["yr"]), (r["x0"], r["yr"])], zp, TOIT_E)
plaque("A-TOIT", [(r["x0"], r["yr"]), (r["x1"], r["yr"]), (r["x1"], r["yn"]), (r["x0"], r["yn"])], zp, TOIT_E)
# ---------------------------------------------------------------- toiture de l'aile (versants 5:12, noues sur le versant sud)
a = TOIT_A
za = lambda x, y: toit_aile_z(x)
plaque("A-TOIT", [(a["xe0"], a["ys"]), (a["xr"], a["ys"]), (a["xr"], y_noue(a["xr"])), (a["xe0"], y_noue(a["xe0"]))], za, TOIT_E)
plaque("A-TOIT", [(a["xr"], a["ys"]), (a["xe1"], a["ys"]), (a["xe1"], y_noue(a["xe1"])), (a["xr"], y_noue(a["xr"]))], za, TOIT_E)
# rives et fascias noirs
EP_R = 1.5
for x in (r["x0"] - EP_R, r["x1"]):
    for (ya, yb) in ((r["ys"], r["yr"]), (r["yr"], r["yn"])):
        z_a, z_b = toit_z(r, ya), toit_z(r, yb)
        prism("A-RIVE", "y", x, x + EP_R, [(ya, z_a - TOIT_E - 8), (yb, z_b - TOIT_E - 8), (yb, z_b + 0.5), (ya, z_a + 0.5)])
box("A-RIVE", r["x0"] - EP_R, a["xe0"], r["ys"] - EP_R, r["ys"], r["ze"] - TOIT_E - 8, r["ze"] + 0.5)
box("A-RIVE", r["x0"] - EP_R, r["x1"] + EP_R, r["yn"], r["yn"] + EP_R, r["ze"] - TOIT_E - 8, r["ze"] + 0.5)
for (xa_, xb_) in ((a["xe0"], a["xr"]), (a["xr"], a["xe1"])):
    prism("A-RIVE", "x", a["ys"] - EP_R, a["ys"], [(xa_, toit_aile_z(xa_) - TOIT_E - 6), (xb_, toit_aile_z(xb_) - TOIT_E - 6),
                                                   (xb_, toit_aile_z(xb_) + 0.5), (xa_, toit_aile_z(xa_) + 0.5)])
box("A-RIVE", a["xe0"] - EP_R, a["xe0"], a["ys"] - EP_R, y_noue(a["xe0"]), a["ze"] - TOIT_E - 6, a["ze"] + 0.5)
box("A-RIVE", a["xe1"], a["xe1"] + EP_R, a["ys"] - EP_R, y_noue(a["xe1"]), a["ze"] - TOIT_E - 6, a["ze"] + 0.5)
# auvents
av = AUVENT
box("A-RIVE", av["x0"], av["x1"], av["y0"], av["y1"], av["z0"], av["z1"])
av = AUVENT_AILE
box("A-RIVE", av["x0"], av["x1"], av["y0"], av["y1"], av["z0"], av["z1"])

# ---------------------------------------------------------------- cheminée (caisson de pierre au-dessus du toit, poêle au RDC)
c = CHEMINEE
box("A-REV-PIERRE", c["x0"], c["x1"], c["y0"], c["y1"], toit_aile_z(c["x1"]) - TOIT_E, c["ztop"])
box("A-CHEMINEE", c["x0"] - 2, c["x1"] + 2, c["y0"] - 2, c["y1"] + 2, c["ztop"], c["ztop"] + 2)
box("A-CHEMINEE", c["x0"] + 14, c["x1"] - 14, c["y0"] + 14, c["y1"] - 14, c["ztop"] + 2, c["ztop"] + 12)
box("A-MURS-INT-E2", c["x0"], c["x1"], c["y0"], c["y1"], Z_E2, toit_aile_z(c["x1"]) - TOIT_E)   # chasse à l'étage
box("A-CHEMINEE", c["x0"] + 4, c["x1"] - 4, c["y0"] + 4, c["y1"] - 4, Z_PLANCHER, Z_PLANCHER + 34)   # poêle (volume simplifié)

# ---------------------------------------------------------------- porche, marches, perron arrière
p = PERRON
box("A-GALERIE", p["x0"], p["x1"], p["y0"], p["y1"], Z_PERRON - 8, Z_PERRON)
m = MARCHES_PERRON
hstep = Z_PERRON / m["n"]
for i in range(m["n"] - 1):
    box("A-GALERIE", m["x1"] - m["giron"] * (i + 1), m["x1"] - m["giron"] * i, m["y0"], m["y1"], 0, Z_PERRON - hstep * (i + 1))
for (px, py) in POTEAUX_AUVENT:
    box("A-POTEAUX", px - 2.5, px + 2.5, py - 2.5, py + 2.5, Z_PERRON, AUVENT["z0"])
pe = PERRON_E
box("A-GALERIE", pe["x0"], pe["x1"], pe["y0"], pe["y1"], Z_PERRON - 8, Z_PERRON)
for py in (pe["y0"] + 3, pe["y1"] - 3):
    box("A-GALERIE", pe["x1"] - 6, pe["x1"], py - 3, py + 3, z_sol(py) - 1, Z_PERRON - 8)
me = MARCHES_E
for i in range(me["n"] - 1):
    box("A-GALERIE", me["x0"] + me["giron"] * i, me["x0"] + me["giron"] * (i + 1), me["y0"], me["y1"], z_sol((me["y0"] + me["y1"]) / 2) - 1,
        Z_PERRON - (Z_PERRON - z_sol((me["y0"] + me["y1"]) / 2)) * (i + 1) / me["n"])

# ---------------------------------------------------------------- terrasse sur poteaux de bois, garde-corps 42"
t = TERRASSE
box("A-GALERIE", t["x0"], t["x1"], t["y0"], t["y1"], Z_TERRASSE - 2, Z_TERRASSE)              # platelage
box("A-GALERIE", t["x0"], t["x1"], t["y0"], t["y1"], Z_TERRASSE - 11, Z_TERRASSE - 2)         # solives et rives
box("A-GALERIE", 3.0, 9.0, t["y0"], t["y1"], Z_TERRASSE - 20, Z_TERRASSE - 11)                # poutre ouest
box("A-GALERIE", 3.0, X_A0 - 3, -45.0, -39.0, Z_TERRASSE - 20, Z_TERRASSE - 11)               # poutre sud
for (px, py) in POTEAUX_TERRASSE:
    box("A-GALERIE", px - 3.5, px + 3.5, py - 3.5, py + 3.5, z_sol(py) - 1, Z_TERRASSE - 20)


def garde_corps(x0, y0, x1, y1, z0, hgc=H_GC, pas=60.0):
    Lg = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(math.ceil(Lg / pas)))
    dx, dy = (x1 - x0) / Lg, (y1 - y0) / Lg
    for i in range(n + 1):
        tt = min(Lg, i * Lg / n)
        bx, by = x0 + dx * tt, y0 + dy * tt
        box("A-GARDE-CORPS", bx - 1.0, bx + 1.0, by - 1.0, by + 1.0, z0, z0 + hgc)
    box("A-GARDE-CORPS", min(x0, x1) - 1.2, max(x0, x1) + 1.2, min(y0, y1) - 1.2, max(y0, y1) + 1.2, z0 + hgc - 1.5, z0 + hgc + 0.5)
    box("A-VITRAGE", min(x0, x1) - 0.3, max(x0, x1) + 0.3, min(y0, y1) - 0.3, max(y0, y1) + 0.3, z0 + 3, z0 + hgc - 2)


for (x0_, y0_, x1_, y1_) in GARDE_CORPS_T:
    garde_corps(x0_, y0_, x1_, y1_, Z_TERRASSE)

# ---------------------------------------------------------------- escalier en U (volumes simplifiés)
e = ESC
hb, hh_ = e["h_bas"], e["h_haut"]
for i in range(8):        # RDC -> palier : volée est, vers le nord
    box("A-ESCALIER", e["xe0"], e["xe1"], e["y0"] + GIRON * i, e["y0"] + GIRON * (i + 1) if i < 7 else e["y_n"],
        Z_PLANCHER + hh_ * (i + 1) - 2, Z_PLANCHER + hh_ * (i + 1))
box("A-ESCALIER", e["xo0"], e["xe1"], e["y_pal"], e["y_n"], Z_PLANCHER + hh_ * 8 - 2, Z_PLANCHER + hh_ * 8)
for i in range(6):        # palier -> étage : volée ouest, vers le sud
    y1_ = e["y_pal"] - GIRON * i
    box("A-ESCALIER", e["xo0"], e["xo1"], y1_ - GIRON, y1_, Z_PLANCHER + hh_ * (9 + i) - 2, Z_PLANCHER + hh_ * (9 + i))
for (x0_, x1_, y0_, y1_) in CAGE_SS:
    box("A-MURS-INT", x0_, x1_, y0_, y1_, Z_DALLE, Z_FOND)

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
doc.saveas(f"{OUT}/plan-test_3d.dxf")
aud = ezdxf.readfile(f"{OUT}/plan-test_3d.dxf").audit()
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
gltf = {"asset": {"version": "2.0", "generator": "Trousse CAO - plan test"}, "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "materials": mats,
        "accessors": accs, "bufferViews": bviews, "buffers": [{"byteLength": len(buf)}]}
js = json.dumps(gltf, separators=(",", ":")).encode()
while len(js) % 4:
    js += b" "
total = 12 + 8 + len(js) + 8 + len(buf)
glb = struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js \
      + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf)
open(f"{OUT}/plan-test.glb", "wb").write(glb)
meta = {"layers": [{"name": n, "desc": LAYERS[n][0], "real": LAYERS[n][1], "code": [v / 255 for v in LAYERS[n][2]],
                    "alpha": LAYERS[n][3], "count": len(faces[n])} for n in names],
        "bbox_in": [bmn.round(1).tolist(), bmx.round(1).tolist()], "faces": sum(len(f) for f in faces.values()),
        "tris": ntris, "fen": stats["fen"], "portes": stats["portes"]}
json.dump(meta, open(f"{OUT}/meta3d.json", "w", encoding="utf-8"), ensure_ascii=False)
import pickle
pickle.dump({k: v for k, v in faces.items()}, open(f"{OUT}/faces.pkl", "wb"))
print("ok", len(glb) // 1024, "Ko GLB")
