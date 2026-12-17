#!/usr/bin/env python3
"""A-101 et A-102 — Plans du rez-de-chaussée et de l'étage (style feuille de permis), dessinés à partir de modele.py."""
import math, sys
from shapely.geometry import box
from shapely.ops import unary_union
from feuille import *
from feuille import TA
from modele import *
from nomenclature import ouvertures, pieces
from plan_geom import pleins, en_xy, escalier_u, murs_ext_union, cloisons_union

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
OX, OY = 379.0, 320.0


def contour(f, geom, layer):
    for g in (list(geom.geoms) if hasattr(geom, "geoms") else [geom]):
        if g.is_empty or g.geom_type != "Polygon":
            continue
        f.poly(list(g.exterior.coords)[:-1], layer)
        for r in g.interiors:
            f.poly(list(r.coords)[:-1], layer)


def dessiner_murs(f, murs, niveau):
    ext = unary_union([box(*(lambda t: (t[0], t[2], t[1], t[3]))(en_xy(s["axe"], *s["a"], s0, s1)))
                       for s in murs if not s.get("porteur") for (s0, s1) in pleins(s)])
    por = unary_union([box(*(lambda t: (t[0], t[2], t[1], t[3]))(en_xy(s["axe"], *s["a"], s0, s1)))
                       for s in murs if s.get("porteur") for (s0, s1) in pleins(s)]).difference(ext)
    inte = cloisons_union(niveau)
    contour(f, ext, "A-MURS-EXT")
    contour(f, por, "A-MURS-EXT")
    contour(f, inte, "A-MURS-INT")
    for g in (list(por.geoms) if hasattr(por, "geoms") else [por]):                # mur porteur : hachure de la légende de structure
        if g.geom_type == "Polygon":
            f.motif(list(g.exterior.coords)[:-1], "A-MURS-INT", "ANSI37", 14)


def dessiner_ouvertures(f, murs):
    for spec in murs:
        axe, (a0, a1) = spec["axe"], spec["a"]
        ix, iy = spec["ins"]
        ext_face = a0 if (iy == 1 or ix == 1) else a1        # face extérieure du mur
        sgn_out = -1 if (iy == 1 or ix == 1) else 1
        for (o0, o1, sill, head, kind, tag) in spec["ouv"]:
            def seg(ua, aa, ub, ab, layer, **kw):
                if axe == "x":
                    f.line((ua, aa), (ub, ab), layer, **kw)
                else:
                    f.line((aa, ua), (ab, ub), layer, **kw)

            def rct(ua, ub, aa, ab, layer):
                if axe == "x":
                    f.rect(ua, ub, min(aa, ab), max(aa, ab), layer)
                else:
                    f.rect(min(aa, ab), max(aa, ab), ua, ub, layer)
            am = (a0 + a1) / 2
            if kind in ("fen", "patio"):
                rct(o0, o1, am - 2.0, am + 2.0, "A-FENETRES")                 # cadre
                seg(o0, am, o1, am, "A-FENETRES")                              # vitrage
                rct(o0 - 1.5, o1 + 1.5, ext_face, ext_face + sgn_out * 1.6, "A-FENETRES")   # allège extérieure
                if kind == "patio":
                    c = (o0 + o1) / 2
                    seg(o0, am - 1.0, c + 2, am - 1.0, "A-FENETRES"); seg(c - 2, am + 1.0, o1, am + 1.0, "A-FENETRES")
            elif kind == "porte":
                rct(o0 - 1.5, o1 + 1.5, ext_face, ext_face + sgn_out * 2.0, "A-PORTES")     # seuil
            x0, x1, y0, y1 = en_xy(axe, a0, a1, o0, o1)
            if tag and kind not in ("porte", "patio"):
                tx = (x0 + x1) / 2 - ix * 17
                ty = (y0 + y1) / 2 - iy * 17
                f.text(tag.replace("LX", "Lx"), tx, ty, 3.0 * K, rot=90 if axe == "y" else 0)


def coulissantes(f, liste):
    for (c, a, b, axe) in liste:                          # portes coulissantes (deux vantaux décalés)
        m_ = (a + b) / 2
        if axe == "y":
            f.rect(c - 2.4, c - 1.0, a, m_ + 2, "A-PORTES"); f.rect(c + 1.0, c + 2.4, m_ - 2, b, "A-PORTES")
        else:
            f.rect(a, m_ + 2, c - 2.4, c - 1.0, "A-PORTES"); f.rect(m_ - 2, b, c + 1.0, c + 2.4, "A-PORTES")


def reperes(f, niv, pos):
    for o in ouvertures():
        if o["niv"] != niv:
            continue
        if o["rep"] in pos:
            x_, y_ = pos[o["rep"]]
        elif o.get("charniere"):
            hx, hy, cx, cy, ox_, oy_ = o["charniere"]
            L_ = math.hypot(ox_ - hx, oy_ - hy)                 # du côté opposé au battant, au milieu de la baie
            x_ = (hx + cx) / 2 - (ox_ - hx) / L_ * 11
            y_ = (hy + cy) / 2 - (oy_ - hy) / L_ * 11
        elif o.get("ins"):
            ix, iy = o["ins"]
            x_ = o["centre"][0] - ix * 31
            y_ = o["centre"][1] - iy * 31
        else:
            x_, y_ = o["centre"][0], o["centre"][1] + 8
        f.repere(x_, y_, o["rep"])


def locaux(f, niv, sauter=("ESCALIER",), petit=45):
    for p in pieces(niv):
        noms = p["noms"]
        if noms[0][0] in sauter:
            continue
        gx, gy = p["geom"].centroid.x, p["geom"].centroid.y
        principal = min(noms, key=lambda n: (n[1] - gx) ** 2 + (n[2] - gy) ** 2)
        for (nom, x_, y_) in noms:
            f.titre_local(nom, x_, y_, 4.0 * K if p["aire"] > petit else 3.2 * K)
            if (nom, x_, y_) != principal:
                continue
            lx, ly = p["dims"]
            l1 = (f"{fmt(lx)} X {fmt(ly)}") if (min(lx, ly) >= 60 and nom != "CORRIDOR") else None
            pl = ""
            if p["aire"] > 60 and nom != "CORRIDOR":
                pl = f" · PLAF. {fmt(round(p['plafond']))}" if niv == "RDC" else " · PLAF. EN PENTE"
            l2 = (("AIRE OUVERTE " if len(noms) > 1 else "") + f"{p['aire']:.0f} PI²" + pl)
            for i, l in enumerate([l for l in (l1, l2) if l]):
                f.text(l, x_, y_ - 9.5 - 6.2 * i, 2.5 * K)


def appareil_wc(f, x, y, sens=1):
    """Toilette adossée à un mur horizontal : réservoir sur le mur, cuvette vers le sens donné (-1 = vers le sud)."""
    f.rect(x - 10, x + 10, y, y + sens * 9, "A-MOBILIER")
    f.msp.add_ellipse(f.P(x, y + sens * 19), major_axis=(0, 10, 0), ratio=0.7, dxfattribs={"layer": "A-MOBILIER"})


def lavabo(f, x0, x1, y0, y1):
    f.rect(x0, x1, y0, y1, "A-MOBILIER")
    f.msp.add_ellipse(f.P((x0 + x1) / 2, (y0 + y1) / 2), major_axis=(8, 0, 0), ratio=0.7, dxfattribs={"layer": "A-MOBILIER"})


def grille_et_coupes(f):
    f.coupe((232, -178), (232, 664), "1", "A-301", 180)
    f.coupe((-138, 396), (590, 396), "2", "A-302", 90)
    f.grille(AXES_X, AXES_Y, 0, L_PRINC, 0, Y_P1, bx=(-212, 702), by=(-172, 632))


BLOC_SUP = bloc_superficies([("REZ-DE-CHAUSSÉE :", f"{SUP_RDC:.0f} PI²"), ("ÉTAGE :", f"{SUP_ETAGE:.0f} PI²"), ("SOUS-SOL :", f"{SUP_SOUS_SOL:.0f} PI²"),
                             ("TERRASSE (EXCLUE) :", f"{SUP_TERRASSE:.0f} PI²")])

# ====================================================================== A-101 : rez-de-chaussée
doc = nouveau()
f = Feuille(doc, ox=OX, oy=OY)
msp = f.msp
dessiner_murs(f, MURS_EXT, "RDC")
dessiner_ouvertures(f, MURS_EXT)
f.porte(X_RET + T_EXT, 414, X_RET + T_EXT, 378, X_RET + T_EXT + 36, 414)     # porte d'entrée 36"
f.porte(L_PRINC - T_EXT, 354, L_PRINC - T_EXT, 318, L_PRINC - T_EXT - 36, 354)   # porte arrière 36"
for (hx, hy, cx, cy, ox_, oy_) in PORTES_INT:
    f.porte(hx, hy, cx, cy, ox_, oy_)
coulissantes(f, COULISSANTES)
reperes(f, "RDC", {"P01": (18, 396), "P02": (96, 84), "P03": (452, 336), "B01": (210, 190), "P13": (110, 478), "F01": (18, 363), "P05": (344, 133)})
f.text("PORTE 36\"", 36, 396, 2.8 * K, rot=90)
f.text("PORTE-PATIO 96\"Lx80H", 108, 84, 2.8 * K, rot=90)
f.text("PORTE 36\"", 416, 336, 2.6 * K, rot=90)

# ---------------------------------------------------------------- cuisine : armoires, comptoir, appareils
yn = Y_P1 - T_EXT
f.rect(254.25, 286, yn - 30, yn, "A-MOBILIER"); f.text("FRIGO", 270, yn - 15, 2.8 * K)
f.rect(286, L_PRINC - T_EXT, yn - 25, yn, "A-MOBILIER")                         # armoires basses et comptoir
f.line((286, yn - 12), (L_PRINC - T_EXT, yn - 12), "A-MOBILIER", linetype="TIRETS")  # armoires hautes
f.rect(292, 322, yn - 24, yn - 1, "A-MOBILIER"); f.text("CUIS.", 307, yn - 31, 2.6 * K)
for (cx, cy) in ((300, yn - 8), (314, yn - 8), (300, yn - 18), (314, yn - 18)):
    msp.add_circle(f.P(cx, cy), 4.0, dxfattribs={"layer": "A-MOBILIER"})
f.rect(328, 362, yn - 20, yn - 3, "A-MOBILIER"); f.line((345, yn - 20), (345, yn - 3), "A-MOBILIER")   # évier double
f.rect(362, 386, yn - 24, yn - 1, "A-MOBILIER"); f.line((362, yn - 24), (386, yn - 1), "A-MOBILIER"); f.line((362, yn - 1), (386, yn - 24), "A-MOBILIER")
f.text("L-V", 374, yn - 31, 2.6 * K)
f.rect(300, 396, 412, 448, "A-MOBILIER"); f.text("ÎLOT 36\"X96\"", 348, 430, 2.8 * K)
# ---------------------------------------------------------------- poêle et cheminée (séjour)
c = POELE
f.rect(c["x0"], c["x1"], c["y0"], c["y1"], "A-EXTERIEUR")
msp.add_circle(f.P((c["x0"] + c["x1"]) / 2, (c["y0"] + c["y1"]) / 2), 6, dxfattribs={"layer": "A-EXTERIEUR"})
f.rect(c["x0"] - 8, c["x1"] + 8, c["y0"] - 6, c["y1"] + 22, "A-EXTERIEUR", linetype="TIRETS")
f.text("POÊLE", (c["x0"] + c["x1"]) / 2, c["y1"] + 8, 2.8 * K)
f.text("ÂTRE ET DÉGAGEMENTS", (c["x0"] + c["x1"]) / 2, c["y0"] - 14, 2.3 * K); f.text("SELON FABRICANT", (c["x0"] + c["x1"]) / 2, c["y0"] - 21, 2.3 * K)
# ---------------------------------------------------------------- salle d'eau, vestiaire
appareil_wc(f, 218, yn, -1)
lavabo(f, 172, 196, yn - 22, yn)
f.line((62, yn - 13), (146, yn - 13), "A-MOBILIER", linetype="TIRETS")
f.detecteur(120, 440)
# ---------------------------------------------------------------- escalier
escalier_u(f, "rdc", K)
# ---------------------------------------------------------------- extérieur : porche, marches, terrasse, perron arrière
p = PERRON
f.rect(p["x0"], p["x1"], p["y0"], p["y1"], "A-EXTERIEUR")
m = MARCHES_PERRON
for i in range(m["n"] - 1):
    f.rect(m["x1"] - m["giron"] * (i + 1), m["x1"] - m["giron"] * i, m["y0"], m["y1"], "A-EXTERIEUR")
f.titre_local("PORCHE", 28, 480, 3.4 * K)
f.text("3 C.M.", -11, 462, 2.4 * K, rot=90)
for (px, py) in POTEAUX_AUVENT:
    f.rect(px - 2.5, px + 2.5, py - 2.5, py + 2.5, "A-EXTERIEUR")
    f.hatch([(px - 2.5, py - 2.5), (px + 2.5, py - 2.5), (px + 2.5, py + 2.5), (px - 2.5, py + 2.5)], "A-EXTERIEUR")
f.line((0, Y_RET0), (0, Y_P1), "S-POUTRES", linetype="TRAITMIXTE")
f.text("POUTRE LVL", 25, 345, 2.2 * K)
av = AUVENT
f.poly([(0, av["y0"]), (av["x0"], av["y0"]), (av["x0"], av["y1"]), (0, av["y1"])], "A-TOIT-PROJ", close=False, linetype="TIRETS")
f.text("AUVENT", -36, 410, 2.4 * K, layer="A-TOIT-PROJ", rot=90)
t = TERRASSE
f.rect(t["x0"], t["x1"], t["y0"], Y_P0, "A-EXTERIEUR")
for (x0_, y0_, x1_, y1_) in GARDE_CORPS_T:
    f.rect(min(x0_, x1_) - 0.9, max(x0_, x1_) + 0.9, min(y0_, y1_) - 0.9, max(y0_, y1_) + 0.9, "A-EXTERIEUR")
f.titre_local("TERRASSE", 60, 110, 4.0 * K)
f.text("GARDE-CORPS 42\"", 60, 96, 2.6 * K)
f.text("SOLIVES 2\"X8\" @ 16\" C/C", 60, 86, 2.6 * K)
f.text("CHUTE > 5'-11\" AU SUD", 60, 76, 2.6 * K)
for (px, py) in POTEAUX_TERRASSE:
    f.rect(px - 3.5, px + 3.5, py - 3.5, py + 3.5, "A-EXTERIEUR", linetype="TIRETS")
f.line((6, -48), (6, Y_P0), "S-POUTRES", linetype="TRAITMIXTE")
pe = PERRON_E
f.rect(pe["x0"], pe["x1"], pe["y0"], pe["y1"], "A-EXTERIEUR")
me = MARCHES_E
for i in range(me["n"] - 1):
    f.rect(me["x0"] + me["giron"] * i, me["x0"] + me["giron"] * (i + 1), me["y0"], me["y1"], "A-EXTERIEUR")
f.text("PERRON", 453, 372, 2.4 * K); f.text("3 C.M.", 465, 298, 2.4 * K)
# ---------------------------------------------------------------- sens des poutrelles de l'étage
fleche(f, (390, 184), (390, 340), "A-TOIT-PROJ")
f.text("POUTRELLES DE L'ÉTAGE @ 16\" C/C", 397, 262, 2.3 * K, layer="A-TOIT-PROJ", rot=90)
locaux(f, "RDC")
for (tag, x_, y_) in (("M1", 24, 300), ("M2", 200, 22), ("C1", 330, 30), ("C2", 330, 190)):
    f.hexagone(x_, y_, tag)
grille_et_coupes(f)
# ---------------------------------------------------------------- cotation
BAS = lambda v: 0.0 if v >= X_A0 else t["y0"]
f.chaine([0, X_A0, 170, 242, 354, 402, L_PRINC], -100, att=BAS)
f.chaine([0, X_A0, 330, L_PRINC], -126, att=BAS)
f.cote(0, L_PRINC, -152, att=BAS)
f.chaine([0, X_RET, 300, 324, 348, 372, L_PRINC], Y_P1 + 60, att=Y_P1)
f.chaine([X_RET, ESC_X0, ESC_X1, L_PRINC], Y_P1 + 86, att=Y_P1)
f.cote(0, L_PRINC, Y_P1 + 112, att=Y_P1)
f.chaine([Y_P0, 204, 306, 354, 414, Y_P1], -72, vertical=True, att=0)
f.chaine([-48, Y_P0, Y_RET0, Y_P1], -98, vertical=True, att=0)
f.cote(-48, Y_P1, -124, vertical=True, att=0)
f.chaine([0, 60, 108, Y_P0, 230, 302, 318, 354, 404, 452, Y_P1], 524, vertical=True, att=L_PRINC)
f.chaine([0, Y_P0, Y_MID, Y_P1], 550, vertical=True, att=L_PRINC)
f.cote(0, Y_P1, 576, vertical=True, att=L_PRINC)
nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DU REZ-DE-CHAUSSÉE", "ÉCH. : 3/16\" = 1'-0\"", MARGE + 22 * K, MARGE + 30 * K)
echelle_graphique(f, MARGE + 150 * K, MARGE + 12 * K)
n_, fo_ = folio("A-101")
cadre(f, ["PLAN DU REZ-DE-CHAUSSÉE"], n_, fo_, "3/16\"=1'-0\"",
      blocs=[BLOC_SUP,
             bloc_notes(["REPÈRES F, P, B : VOIR LE TABLEAU", "DES OUVERTURES (A-401).", "TYPES DE MURS M, C : VOIR A-401.", "",
                         "SAUF INDICATION, LES LINTEAUX", "SONT COMPOSÉS DE (2) 2\"X10\"", "AVEC LAINE ; BAIES B01 ET PORTE-",
                         "PATIO : LVL SELON LE FABRICANT.", "", "MURS EXTÉRIEURS 2\"X6\" @ 16\" C/C.",
                         "CLOISONS 2\"X4\" @ 16\" C/C.", "GARDE-CORPS DE LA TERRASSE 42\" :",
                         "CHUTE > 5'-11\" (CCQ 9.8.8).", "PORCHE ET PERRONS : 3 C.M., CHUTE",
                         "< 24\" : NI GARDE-CORPS NI M.C."], h=3.6 * K),
             bloc_legende_structure(), bloc_diagramme_coupes()])
print("A-101 audit:", sauver(doc, f"{OUT}/A-101_plan-rez-de-chaussee.dxf"), "entités:", len(msp))

# ====================================================================== A-102 : étage
doc = nouveau()
f = Feuille(doc, ox=OX, oy=OY)
msp = f.msp
dessiner_murs(f, MURS_E2, "E2")
dessiner_ouvertures(f, MURS_E2)
for (hx, hy, cx, cy, ox_, oy_) in PORTES_E2:
    f.porte(hx, hy, cx, cy, ox_, oy_)
coulissantes(f, COULISSANTES_E2)
reperes(f, "E2", {"B02": (322, 190), "P14": (60, 476), "P15": (65, 296), "P16": (296, 466)})
# murets et garde-corps de la trémie
for (x0_, x1_, y0_, y1_) in MURETS_E2:
    f.rect(x0_, x1_, y0_, y1_, "A-MURS-INT")
f.text("MURET 36\"", 231, 342, 2.2 * K)
escalier_u(f, "e2", K)
# ---------------------------------------------------------------- appareils
yn = Y_P1 - T_EXT
# buanderie : laveuse et sécheuse, sur le mur nord
for (x0_, nom) in ((172, "LAV."), (199, "SÉCH.")):
    f.rect(x0_, x0_ + 27, yn - 27, yn, "A-MOBILIER")
    msp.add_circle(f.P(x0_ + 13.5, yn - 13.5), 9.5, dxfattribs={"layer": "A-MOBILIER"})
    f.text(nom, x0_ + 13.5, yn - 13.5, 2.2 * K)
# salle de bain commune : baignoire contre x = 350, toilette et lavabo sur le mur nord de la pièce (y = 412)
f.rect(317.75, 347.75, 350.25, 409.75, "A-MOBILIER"); f.rect(321.75, 343.75, 354.25, 405.75, "A-MOBILIER"); f.text("BAIN", 332.75, 380, 2.2 * K, rot=90)
appareil_wc(f, 296, 409.75, -1)
lavabo(f, 256, 280, 386, 409.75)
# salle de bain principale : douche, toilette, lavabo double
f.rect(261.75, 297.75, 177, 213, "A-MOBILIER"); f.line((261.75, 213), (297.75, 177), "A-MOBILIER"); f.text("DOUCHE", 279.75, 200, 2.2 * K)
appareil_wc(f, 256, 305.75, -1)
lavabo(f, 212, 236, 240, 300)
# tringles de garde-robes
f.line((14, 328), (116, 328), "A-MOBILIER", linetype="TIRETS"); f.line((14, 504), (116, 504), "A-MOBILIER", linetype="TIRETS")
f.line((268, 420), (268, 512), "A-MOBILIER", linetype="TIRETS")
# chasse de la cheminée
c = CHEMINEE
f.rect(c["x0"], c["x1"], c["y0"], c["y1"], "A-EXTERIEUR")
f.line((c["x0"], c["y0"]), (c["x1"], c["y1"]), "A-EXTERIEUR"); f.line((c["x0"], c["y1"]), (c["x1"], c["y0"]), "A-EXTERIEUR")
f.text("CHASSE DE CHEMINÉE", (c["x0"] + c["x1"]) / 2, c["y0"] - 8, 2.3 * K)
for (x_, y_) in ((70, 260), (392, 470), (60, 450), (300, 332), (250, 110)):
    f.detecteur(x_, y_)
# ---------------------------------------------------------------- projections du niveau inférieur et de la toiture
av = AUVENT
f.poly([(0, av["y0"]), (av["x0"], av["y0"]), (av["x0"], av["y1"]), (0, av["y1"])], "A-TOIT-PROJ", close=False, linetype="TIRETS")
f.text("AUVENT AU-DESSOUS", -36, 430, 2.4 * K, layer="A-TOIT-PROJ", rot=90)
t = TERRASSE
f.rect(t["x0"], t["x1"], t["y0"], Y_P0, "A-TOIT-PROJ", linetype="TIRETS")
f.text("TERRASSE AU-DESSOUS", 60, 80, 2.6 * K, layer="A-TOIT-PROJ")
r = TOITS["P"]
f.poly([(r["x0"], Y_P0 - DEB), (r["x0"], r["yn"]), (r["x1"], r["yn"]), (r["x1"], Y_P0 - DEB), (X_A1, Y_P0 - DEB)], "A-TOIT-PROJ", close=False, linetype="TIRETS")
f.line((r["x0"], Y_P0 - DEB), (X_A0 - DEB, Y_P0 - DEB), "A-TOIT-PROJ", linetype="TIRETS")
f.poly([(X_A0 - DEB, Y_P0 - DEB), (X_A0 - DEB, -DEB), (X_A1 + DEB, -DEB), (X_A1 + DEB, Y_P0 - DEB)], "A-TOIT-PROJ", close=False, linetype="TIRETS")
f.line((0, Y_MID), (ESC_X0, Y_MID), "A-TOIT-PROJ", linetype="TRAITMIXTE")
# mur nain : plafond en pente sous les fermes à ciseaux
locaux(f, "E2", sauter=("ESCALIER",), petit=60)
for (tag, x_, y_) in (("M1", 24, 200), ("M2", 200, 22), ("C1", 300, 262), ("C2", 150, 190)):
    f.hexagone(x_, y_, tag)
grille_et_coupes(f)
BAS = lambda v: 0.0 if v >= X_A0 else Y_P0
f.chaine([0, 40, 88, X_A0, 170, 242, 354, 402, L_PRINC], -100, att=BAS)
f.chaine([0, X_A0, 208, 300, 344, L_PRINC], -126, att=BAS)
f.cote(0, L_PRINC, -152, att=BAS)
f.chaine([0, 123, ESC_X0, ESC_X1, 283, 350, L_PRINC], Y_P1 + 60, att=Y_P1)
f.cote(0, L_PRINC, Y_P1 + 86, att=Y_P1)
f.chaine([Y_P0, 204, 306, 352, 414, Y_P1], -72, vertical=True, att=0)
f.chaine([Y_P0, 308, Y_MID, 488, Y_P1], -98, vertical=True, att=0)
f.cote(Y_P0, Y_P1, -124, vertical=True, att=0)
f.chaine([0, 60, 108, Y_P0, 220, 268, 314, 342, 404, 452, Y_P1], 524, vertical=True, att=L_PRINC)
f.chaine([0, Y_P0, 308, Y_MID, 412, Y_P1], 550, vertical=True, att=L_PRINC)
f.cote(0, Y_P1, 576, vertical=True, att=L_PRINC)
nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DE L'ÉTAGE", "ÉCH. : 3/16\" = 1'-0\"", MARGE + 22 * K, MARGE + 30 * K)
echelle_graphique(f, MARGE + 150 * K, MARGE + 12 * K)
n_, fo_ = folio("A-102")
cadre(f, ["PLAN DE L'ÉTAGE"], n_, fo_, "3/16\"=1'-0\"",
      blocs=[BLOC_SUP,
             bloc_notes(["REPÈRES F, P, B : VOIR LE TABLEAU", "DES OUVERTURES (A-401).", "",
                         "CHAMBRES : OUVERTURE D'ÉVACUATION", "DE 0,35 M² MIN. (CCQ 9.9.10) ; LE", "GRAND VITRAGE F12 DOIT COMPORTER",
                         "UN OUVRANT INFÉRIEUR.", "", "FERMES À CISEAUX : PLAFOND 5:12", "DEPUIS LES MURS NAINS DE 5'-0\".",
                         "HAUTEUR DE 2,3 M SUR 50 % DE L'AIRE", "MINIMALE DES CHAMBRES À VÉRIFIER",
                         "(CCQ 9.5.3)."], h=3.6 * K),
             bloc_legende_structure(), bloc_diagramme_coupes()])
print("A-102 audit:", sauver(doc, f"{OUT}/A-102_plan-etage.dxf"), "entités:", len(msp))
