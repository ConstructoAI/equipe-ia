"""Géométrie des murs en plan (commune aux plans, aux nomenclatures et aux contrôles). Adapté : deux niveaux, escalier superposé."""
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


def murs_niveau(niveau="RDC"):
    return MURS_EXT if niveau == "RDC" else MURS_E2


def murs_ext_union(niveau="RDC"):
    ext = []
    for spec in murs_niveau(niveau):
        axe, (a0, a1) = spec["axe"], spec["a"]
        for s0, s1 in pleins(spec):
            x0, x1, y0, y1 = en_xy(axe, a0, a1, s0, s1)
            ext.append(box(x0, y0, x1, y1))
    return unary_union(ext)


def cloisons_union(niveau="RDC"):
    liste = CLOISONS if niveau == "RDC" else CLOISONS_E2
    return unary_union([box(x0, y0, x1, y1) for (x0, x1, y0, y1) in liste]).difference(murs_ext_union(niveau))


def escalier_u(f, niveau, K):
    """Escalier en U superposé : niveau « rdc » (monte et descend), « e2 » (descend) ou « ss » (monte).
    Volée est : 7 girons depuis ESC_Y0 ; volée ouest : 6 girons ; palier au nord ; flèches de parcours depuis le plan."""
    e = ESC
    y0, yp, yn = e["y0"], e["y_pal"], e["y_n"]
    y1 = y0 + GIRON                                  # départ de la volée ouest
    cxo, cxe = (e["xo0"] + e["xo1"]) / 2, (e["xe0"] + e["xe1"]) / 2
    ymp = (yp + yn) / 2                              # milieu du palier
    # volée ouest
    f.rect(e["xo0"], e["xo1"], y1, yp, "A-ESCALIER")
    for k in range(1, 6):
        f.line((e["xo0"], y1 + GIRON * k), (e["xo1"], y1 + GIRON * k), "A-ESCALIER")
    # volée est (au RDC, coupée au-dessus du plan de coupe)
    ycoupe = y0 + 4.2 * GIRON
    if niveau == "rdc":
        f.rect(e["xe0"], e["xe1"], y0, yp, "A-ESCALIER", linetype="TIRETS")
        for k in range(1, 5):
            f.line((e["xe0"], y0 + GIRON * k), (e["xe1"], y0 + GIRON * k), "A-ESCALIER")
        f.line((e["xe0"], ycoupe - 7), (e["xe1"], ycoupe + 7), "A-ESCALIER")     # coupure
        f.line((e["xe0"], y0), (e["xe1"], y0), "A-ESCALIER")
    elif niveau == "e2":
        f.rect(e["xe0"], e["xe1"], y0, yp, "A-ESCALIER")
        for k in range(1, 7):
            f.line((e["xe0"], y0 + GIRON * k), (e["xe1"], y0 + GIRON * k), "A-ESCALIER")
    else:
        f.rect(e["xe0"], e["xe1"], y1, yp, "A-ESCALIER")
        for k in range(1, 6):
            f.line((e["xe0"], y1 + GIRON * k), (e["xe1"], y1 + GIRON * k), "A-ESCALIER")
    # palier
    f.rect(e["xo0"], e["xe1"], yp, yn, "A-ESCALIER", **({"linetype": "TIRETS"} if niveau == "rdc" else {}))
    f.text("PALIER", (e["xo0"] + e["xe1"]) / 2, ymp + 6, 2.8 * K)

    def fleche_parcours(pts):
        for a, b in zip(pts, pts[1:]):
            f.line(a, b, "A-ESCALIER")
        (xe, ye), (xp, yp_) = pts[-1], pts[-2]
        if abs(ye - yp_) >= abs(xe - xp):
            s_ = 1 if ye > yp_ else -1
            f.hatch([(xe, ye), (xe - 3, ye - s_ * 9), (xe + 3, ye - s_ * 9)], "A-ESCALIER")
        else:
            s_ = 1 if xe > xp else -1
            f.hatch([(xe, ye), (xe - s_ * 9, ye - 3), (xe - s_ * 9, ye + 3)], "A-ESCALIER")

    if niveau == "rdc":
        fleche_parcours([(cxe, y0 + 5), (cxe, ycoupe - 9)])
        fleche_parcours([(cxo, y1 + 5), (cxo, yp - 3)])
        f.text("E.H. 15", cxe, y0 - 7, 2.5 * K); f.text("E.B. 14", cxo, y0 - 7, 2.5 * K)
    elif niveau == "e2":
        fleche_parcours([(cxo, y1 + 3), (cxo, ymp - 7), (cxe, ymp - 7), (cxe, y0 + 6)])
        f.text("E.B. 15 C.M.", cxo, y0 + 2, 2.5 * K)
    else:
        fleche_parcours([(cxe, y1 + 3), (cxe, ymp - 7), (cxo, ymp - 7), (cxo, y1 + 6)])
        f.text("E.H. 14 C.M.", cxe, y1 - 7, 2.5 * K)
