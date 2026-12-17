"""Géométrie des murs en plan (commune au plan, aux nomenclatures et aux contrôles)."""
from shapely.geometry import box
from shapely.ops import unary_union
from modele import *


def en_xy(axe, a0, a1, u0, u1):
    return (u0, u1, a0, a1) if axe == "x" else (a0, a1, u0, u1)


def pleins(spec):
    (u0, u1) = spec["u"]
    out, u = [], u0
    for (o0, o1, *_r) in sorted(spec["ouv"]):
        if o0 > u:
            out.append((u, o0))
        u = max(u, o1)
    if u < u1:
        out.append((u, u1))
    return out


def murs_ext_union():
    ext = []
    for spec in MURS_EXT + [MUR_ABRI]:
        axe, (a0, a1) = spec["axe"], spec["a"]
        for s0, s1 in pleins(spec):
            x0, x1, y0, y1 = en_xy(axe, a0, a1, s0, s1)
            ext.append(box(x0, y0, x1, y1))
    return unary_union(ext)


def cloisons_union():
    return unary_union([box(x0, y0, x1, y1) for (x0, x1, y0, y1) in CLOISONS]).difference(murs_ext_union())


def escalier_u(f, niveau, K):
    """Escalier du sous-sol en U (ESC_SS) : niveau « rdc » (descend) ou « ss » (monte). Deux volées, palier, flèche de
    parcours depuis le niveau du plan, mention E.B. / E.H. 14 C.M."""
    e = ESC_SS
    v1, v2 = e["volees"]
    p = e["palier"]
    for v in (v1, v2):
        f.rect(v["x0"], v["x1"], min(v["y_haut"], v["y_bas"]), max(v["y_haut"], v["y_bas"]), "A-ESCALIER")
        y0 = min(v["y_haut"], v["y_bas"])
        for k in range(1, v["n_cm"] - 1):
            f.line((v["x0"], y0 + e["giron"] * k), (v["x1"], y0 + e["giron"] * k), "A-ESCALIER")
    f.rect(p["x0"], p["x1"], p["y0"], p["y1"], "A-ESCALIER")
    f.text("PALIER", (p["x0"] + p["x1"]) / 2, (p["y0"] + p["y1"]) / 2 + 8, 2.8 * K)
    xa, xb = (v1["x0"] + v1["x1"]) / 2, (v2["x0"] + v2["x1"]) / 2
    ym = (p["y0"] + p["y1"]) / 2 - 6
    if niveau == "rdc":       # parcours : volée 1 vers le nord, palier, volée 2 vers le sud
        pts, txt, pos = [(xa, v1["y_haut"] + 4), (xa, ym), (xb, ym), (xb, v2["y_bas"] + 8)], "E.B. 14 C.M.", (xa, v1["y_haut"] - 8)
    else:                     # depuis le sous-sol : volée 2 vers le nord, palier, volée 1 vers le sud
        pts, txt, pos = [(xb, v2["y_bas"] + 4), (xb, ym), (xa, ym), (xa, v1["y_haut"] + 8)], "E.H. 14 C.M.", (xb, v2["y_bas"] - 8)
        f.line((v1["x0"], v1["y_haut"] + 34), (v1["x1"], v1["y_haut"] + 26), "A-ESCALIER")   # coupure (au-dessus du plan)
    for a, b in zip(pts, pts[1:]):
        f.line(a, b, "A-ESCALIER")
    (xe, ye), (xp, yp) = pts[-1], pts[-2]
    s = 1 if ye > yp else -1
    f.hatch([(xe, ye), (xe - 3, ye - s * 9), (xe + 3, ye - s * 9)], "A-ESCALIER")
    f.text(txt, pos[0], pos[1], 2.6 * K)
    f.text("7 C.M. 7-7/16\" · GIRON 9-1/4\"", (p["x0"] + p["x1"]) / 2, (p["y0"] + p["y1"]) / 2 - 2, 2.2 * K)
