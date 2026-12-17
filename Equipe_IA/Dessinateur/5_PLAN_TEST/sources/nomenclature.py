#!/usr/bin/env python3
"""Nomenclatures tirées de modele.py : ouvertures (repères F, P, B, FS), pièces (aires calculées sur la géométrie),
types de murs. Une seule source pour les plans, les élévations, la feuille de tableaux et les contrôles.
Adapté de la trousse : deux niveaux ; les largeurs de portes sont lues sur la géométrie au lieu d'être recopiées."""
import math
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from modele import *
from feuille import fmt

FACADE = {"O-RETRAIT": "OUEST", "O-SUD": "OUEST", "O-AILE": "OUEST", "O-E2": "OUEST", "O-AILE-E2": "OUEST",
          "S-OUEST": "SUD", "S-AILE": "SUD", "S-RETOUR": "SUD", "S-OUEST-E2": "SUD", "S-AILE-E2": "SUD",
          "E-AILE": "EST", "E-PRINC": "EST", "E-AILE-E2": "EST", "E-E2": "EST",
          "N-RDC": "NORD", "N-E2": "NORD", "INT-S": "INTÉRIEUR", "INT-S-E2": "INTÉRIEUR"}
ORDRE = ["O-RETRAIT", "O-SUD", "O-AILE", "S-OUEST", "S-AILE", "E-AILE", "E-PRINC", "N-RDC", "INT-S",
         "O-E2", "O-AILE-E2", "S-OUEST-E2", "S-AILE-E2", "E-AILE-E2", "E-E2", "N-E2", "INT-S-E2"]
LOCAL_PORTES_INT = ["SALLE D'EAU", "BUREAU"]
LOCAL_COUL = ["VESTIAIRE"]
LOCAL_PORTES_E2 = ["BUANDERIE", "CHAMBRE 3", "CHAMBRE PRINC.", "S. DE B. PRINC.", "BUREAU 2", "S. DE B.", "CHAMBRE 2"]
LOCAL_COUL_E2 = ["G.-R. CH. 3", "G.-R. PRINC.", "G.-R. CH. 2"]
NOM_NIV = {"RDC": "REZ-DE-CHAUSSÉE", "E2": "ÉTAGE"}


def ouvertures():
    """Liste ordonnée : dict(rep, genre, larg, haut, allege, tete, niveau, facade, mur, centre (x, y), axe, ins)."""
    murs = {m["id"]: m for m in MURS_EXT + MURS_E2}
    res, nf, np_, nb = [], 0, 0, 0
    portes, baies = [], []
    for mid in ORDRE:
        m = murs[mid]
        axe, (a0, a1) = m["axe"], m["a"]
        am = (a0 + a1) / 2
        for (o0, o1, sill, head, kind, tag) in m["ouv"]:
            c = ((o0 + o1) / 2, am) if axe == "x" else (am, (o0 + o1) / 2)
            d = dict(larg=o1 - o0, haut=head - sill, allege=sill, tete=head, niveau=NOM_NIV[m["niv"]], niv=m["niv"],
                     facade=FACADE[mid], mur=mid, centre=c, axe=axe, ins=m.get("ins", (0, 0)), u=(o0, o1))
            if kind == "fen":
                nf += 1
                d.update(rep=f"F{nf:02d}", genre="FENÊTRE")
                res.append(d)
            elif kind == "baie":
                nb += 1
                d.update(rep=f"B{nb:02d}", genre="BAIE LIBRE (MUR PORTEUR)")
                baies.append(d)
            else:
                d.update(genre="PORTE-PATIO COULISSANTE" if kind == "patio" else "PORTE EXTÉRIEURE ISOLÉE")
                portes.append(d)
    for p in portes:
        np_ += 1
        p["rep"] = f"P{np_:02d}"
    res += portes
    for niv, liste, locaux in (("RDC", PORTES_INT, LOCAL_PORTES_INT), ("E2", PORTES_E2, LOCAL_PORTES_E2)):
        for (hx, hy, cx, cy, ox_, oy_), loc in zip(liste, locaux):
            np_ += 1
            res.append(dict(rep=f"P{np_:02d}", genre="PORTE INTÉRIEURE BATTANTE", larg=round(math.hypot(cx - hx, cy - hy)), haut=80, allege=0, tete=80,
                            niveau=NOM_NIV[niv], niv=niv, facade=loc, mur="", centre=((hx + cx) / 2, (hy + cy) / 2), axe=None,
                            charniere=(hx, hy, cx, cy, ox_, oy_)))
    for niv, liste, locaux in (("RDC", COULISSANTES, LOCAL_COUL), ("E2", COULISSANTES_E2, LOCAL_COUL_E2)):
        for (c, a, b, axe), loc in zip(liste, locaux):
            np_ += 1
            res.append(dict(rep=f"P{np_:02d}", genre="PORTE COULISSANTE (2 VANTAUX)", larg=b - a, haut=80, allege=0, tete=80,
                            niveau=NOM_NIV[niv], niv=niv, facade=loc, mur="", centre=(c, (a + b) / 2) if axe == "y" else ((a + b) / 2, c),
                            axe=axe))
    res += baies
    for i, (mur, u0, u1, z0, z1) in enumerate(FENETRES_SS, 1):
        res.append(dict(rep=f"FS{i}", genre="FENÊTRE DE SOUS-SOL", larg=u1 - u0, haut=z1 - z0,
                        allege=z0 - Z_DALLE, tete=z1 - Z_DALLE, niveau="SOUS-SOL", niv="SS",
                        facade={"S": "SUD", "N": "NORD", "O": "OUEST", "E": "EST"}[mur], mur=mur, u=(u0, u1)))
    return res


# ---------------------------------------------------------------- pièces : espace libre entre les murs, portes fermées
FINIS = {  # hypothèses de gamme Économique (à confirmer)
    "SALLE D'EAU": "VINYLE EN ROULEAU", "S. DE B.": "VINYLE EN ROULEAU", "S. DE B. PRINC.": "VINYLE EN ROULEAU",
    "HALL": "VINYLE EN ROULEAU", "BUANDERIE": "VINYLE EN ROULEAU", "VESTIAIRE": "VINYLE EN ROULEAU",
}
FINI_DEFAUT = "VINYLE EN LATTES"
H_PLAF_RDC = FTF - 14.125 - 1.0                  # sous l'étage : plancher à plancher moins poutrelles et gypse (environ 8'-1")


def pieces(niveau="RDC"):
    from plan_geom import murs_ext_union, cloisons_union
    rdc = niveau == "RDC"
    inter = enveloppe(niveau).buffer(-T_EXT, join_style=2)
    ferm = [box(a, c, b, d) for (a, b, c, d) in (FERMETURES_RDC if rdc else FERMETURES_E2)]
    for (hx, hy, cx, cy, *_r) in (PORTES_INT if rdc else PORTES_E2):
        ferm.append(LineString([(hx, hy), (cx, cy)]).buffer(h, cap_style=2))
    for (c, a, b, axe) in (COULISSANTES if rdc else COULISSANTES_E2):
        ferm.append(box(c - h, a - 1, c + h, b + 1) if axe == "y" else box(a - 1, c - h, b + 1, c + h))
    if not rdc:
        ferm.append(box(CHEMINEE["x0"], CHEMINEE["y0"], CHEMINEE["x1"], CHEMINEE["y1"]))     # chasse de la cheminée
    libre = inter.difference(unary_union([murs_ext_union(niveau), cloisons_union(niveau)] + ferm))
    comps = [g for g in (libre.geoms if hasattr(libre, "geoms") else [libre]) if g.area > 144]
    res = []
    for g in comps:
        noms = [(n, x * 12, y * 12) for (n, x, y) in (PIECES_RDC if rdc else PIECES_E2) if g.buffer(3).contains(Point(x * 12, y * 12))]
        x0, y0, x1, y1 = g.bounds
        if not noms:
            noms = [("(LOCAL SANS NOM)", g.representative_point().x, g.representative_point().y)]
        res.append(dict(noms=noms, aire=g.area / 144.0, dims=(x1 - x0, y1 - y0), geom=g, niveau=niveau,
                        plafond=H_PLAF_RDC if rdc else None, fini=FINIS.get(noms[0][0], FINI_DEFAUT)))
    res.sort(key=lambda r: (r["geom"].bounds[0], -r["geom"].bounds[1]))
    return res


TYPES_MURS = [
    ("M1", "MUR EXTÉRIEUR, REVÊTEMENT D'ASPECT CÈDRE (VOIR A-301)"),
    ("M2", "MUR EXTÉRIEUR, PAREMENT D'ACIER NOIR (VOIR A-301)"),
    ("C1", "CLOISON : GYPSE 1/2\" ; MONTANTS 2\"X4\" @ 16\" C/C ; GYPSE 1/2\""),
    ("C2", "MUR PORTEUR INTÉRIEUR : 2\"X6\" @ 16\" C/C ; GYPSE 1/2\" 2 FACES"),
    ("F1", "MUR DE FONDATION EN BÉTON 8\" (VOIR A-301)"),
]


if __name__ == "__main__":
    for o in ouvertures():
        print(o["rep"], o["genre"], fmt(o["larg"]), fmt(o["haut"]), o["facade"], o["niveau"])
    for niv in ("RDC", "E2"):
        t = 0
        print("--", niv)
        for p in pieces(niv):
            t += p["aire"]
            print([n for n, *_ in p["noms"]], round(p["aire"], 1), fmt(p["dims"][0]), fmt(p["dims"][1]))
        print("aire nette totale", round(t, 1))
