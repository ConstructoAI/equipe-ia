#!/usr/bin/env python3
"""Nomenclatures tirées de modele.py : ouvertures (repères F, P, B, FS), pièces (aires calculées sur la géométrie),
types de murs. Une seule source pour le plan, les élévations, la feuille de tableaux et les contrôles."""
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from modele import *
from feuille import fmt

FACADE = {"S-PRINC": "SUD", "S-HALL": "SUD", "S-BUAND": "SUD", "O-PRINC": "OUEST", "N-PRINC": "NORD", "N-ANNEXE": "NORD",
          "E-ANNEXE": "EST", "E-PRINC": "INTÉRIEUR"}
ORDRE = ["S-PRINC", "S-HALL", "S-BUAND", "O-PRINC", "N-PRINC", "N-ANNEXE", "E-ANNEXE", "E-PRINC"]
LARG_PORTES_INT = [30, 30, 30, 24, 30, 28]
LOCAL_PORTES_INT = ["CHAMBRE 2", "SALLE DE BAIN", "CHAMBRE PRINC.", "W.-I.", "BUANDERIE", "BUREAU"]


def ouvertures():
    """Liste ordonnée : dict(rep, genre, larg, haut, allege, tete, niveau, facade, mur, centre (x, y), axe, ins)."""
    murs = {m["id"]: m for m in MURS_EXT}
    res, nf, np_, nb = [], 0, 0, 0
    portes = []
    for mid in ORDRE:
        m = murs[mid]
        axe, (a0, a1) = m["axe"], m["a"]
        am = (a0 + a1) / 2
        for (o0, o1, sill, head, kind, tag) in m["ouv"]:
            c = ((o0 + o1) / 2, am) if axe == "x" else (am, (o0 + o1) / 2)
            d = dict(larg=o1 - o0, haut=head - sill, allege=sill, tete=head, niveau="REZ-DE-CHAUSSÉE",
                     facade=FACADE[mid], mur=mid, centre=c, axe=axe, ins=m.get("ins", (0, 0)), u=(o0, o1))
            if kind == "fen":
                nf += 1
                d.update(rep=f"F{nf:02d}", genre="FENÊTRE")
                res.append(d)
            elif kind == "baie":
                nb += 1
                d.update(rep=f"B{nb:02d}", genre="BAIE LIBRE (MUR PORTEUR)")
                portes.append(d)
            else:
                d.update(genre="PORTE-PATIO COULISSANTE" if kind == "patio" else "PORTE EXTÉRIEURE ISOLÉE")
                portes.append(d)
    ext = [p for p in portes if p["genre"].startswith("PORTE")]
    for p in ext:
        np_ += 1
        p["rep"] = f"P{np_:02d}"
    res += ext
    for (hx, hy, cx, cy, ox_, oy_), w, loc in zip(PORTES_INT, LARG_PORTES_INT, LOCAL_PORTES_INT):
        np_ += 1
        res.append(dict(rep=f"P{np_:02d}", genre="PORTE INTÉRIEURE BATTANTE", larg=w, haut=80, allege=0, tete=80,
                        niveau="REZ-DE-CHAUSSÉE", facade=loc, mur="", centre=((hx + cx) / 2, (hy + cy) / 2), axe=None,
                        charniere=(hx, hy, cx, cy, ox_, oy_)))
    for (c, a, b, axe), loc in zip(COULISSANTES, ["G.-R. CHAMBRE 2"]):
        np_ += 1
        res.append(dict(rep=f"P{np_:02d}", genre="PORTE COULISSANTE (2 VANTAUX)", larg=b - a, haut=80, allege=0, tete=80,
                        niveau="REZ-DE-CHAUSSÉE", facade=loc, mur="", centre=(c, (a + b) / 2) if axe == "y" else ((a + b) / 2, c),
                        axe=axe))
    res += [p for p in portes if p["rep"].startswith("B")]
    for i, (mur, u0, u1) in enumerate(FENETRES_SS, 1):
        res.append(dict(rep=f"FS{i}", genre="FENÊTRE DE SOUS-SOL", larg=u1 - u0, haut=Z_FEN_SS[1] - Z_FEN_SS[0],
                        allege=Z_FEN_SS[0] - Z_DALLE, tete=Z_FEN_SS[1] - Z_DALLE, niveau="SOUS-SOL",
                        facade={"S": "SUD", "N": "NORD", "O": "OUEST", "E": "EST"}[mur], mur=mur, u=(u0, u1)))
    return res


# ---------------------------------------------------------------- pièces : espace libre entre les murs, portes fermées
FINIS = {  # hypothèses de gamme Économique (à confirmer)
    "SALLE DE BAIN": "VINYLE EN ROULEAU", "BUANDERIE": "VINYLE EN ROULEAU", "HALL": "VINYLE EN ROULEAU",
}
FINI_DEFAUT = "VINYLE EN LATTES"
H_PLAF_PRINC = Z_SABLIERE - Z_PLANCHER - 1.0      # gypse sous la sablière double (≈ 10'-0")
H_PLAF_ANNEXE = Z_SAB_ANNEXE - Z_PLANCHER - 1.0   # ≈ 8'-0"


def pieces():
    from plan_geom import murs_ext_union, cloisons_union
    h = T_INT / 2
    inter = box(T_EXT, T_EXT, X_ANN1 - T_EXT, PROF - T_EXT)
    fermetures = [box(324 - h, 140, 324 + h, 190),                          # passage séjour / corridor
                  box(L_PRINC - T_EXT, 140, L_PRINC, 186)]                    # baie B01 (corridor / hall)
    for (hx, hy, cx, cy, *_r) in PORTES_INT:
        fermetures.append(LineString([(hx, hy), (cx, cy)]).buffer(h, cap_style=2))
    for (c, a, b, axe) in COULISSANTES:
        fermetures.append(box(c - h, a - 1, c + h, b + 1) if axe == "y" else box(a - 1, c - h, b + 1, c + h))
    libre = inter.difference(unary_union([murs_ext_union(), cloisons_union()] + fermetures))
    comps = [g for g in (libre.geoms if hasattr(libre, "geoms") else [libre]) if g.area > 144]
    res = []
    for g in comps:
        noms = [(n, x * 12, y * 12) for (n, x, y) in PIECES if g.buffer(3).contains(Point(x * 12, y * 12))]
        x0, y0, x1, y1 = g.bounds
        if not noms:
            nom = "G.-R." if x1 < L_PRINC else "RANGEMENT"
            noms = [(nom, g.representative_point().x, g.representative_point().y)]
        annexe = x0 >= L_PRINC - 1
        res.append(dict(noms=noms, aire=g.area / 144.0, dims=(x1 - x0, y1 - y0), geom=g,
                        plafond=H_PLAF_ANNEXE if annexe else H_PLAF_PRINC,
                        fini=FINIS.get(noms[0][0], FINI_DEFAUT)))
    res.sort(key=lambda r: (r["geom"].bounds[0], -r["geom"].bounds[1]))
    return res


TYPES_MURS = [
    ("M1", "MUR EXTÉRIEUR, REVÊTEMENT D'ASPECT BOIS (VOIR A-301)"),
    ("M2", "MUR EXTÉRIEUR, PLACAGE DE PIERRE (VOIR A-301)"),
    ("C1", "CLOISON : GYPSE 1/2\" ; MONTANTS 2\"X4\" @ 16\" C/C ; GYPSE 1/2\""),
    ("C2", "MUR PORTEUR INTÉRIEUR : 2\"X6\" @ 16\" C/C ; GYPSE 1/2\" 2 FACES"),
    ("F1", "MUR DE FONDATION EN BÉTON 8\" (VOIR A-301)"),
]


if __name__ == "__main__":
    for o in ouvertures():
        print(o["rep"], o["genre"], fmt(o["larg"]), fmt(o["haut"]), o["facade"])
    t = 0
    for p in pieces():
        t += p["aire"]
        print([n for n, *_ in p["noms"]], round(p["aire"], 1), fmt(p["dims"][0]), fmt(p["dims"][1]), fmt(p["plafond"]))
    print("aire nette totale", round(t, 1))
