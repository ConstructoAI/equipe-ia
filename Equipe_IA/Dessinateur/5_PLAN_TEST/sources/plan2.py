#!/usr/bin/env python3
"""A-103 — Plan des fondations et du sous-sol (style feuille de permis), dessiné à partir de modele.py."""
import sys
from shapely.geometry import box
from shapely.ops import unary_union
from feuille import *
from feuille import TA
from modele import *
from nomenclature import ouvertures
from plan_geom import escalier_u

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
f = Feuille(doc, ox=379.0, oy=320.0)
msp = f.msp


def polys(geom):
    return [g for g in (list(geom.geoms) if hasattr(geom, "geoms") else [geom]) if g.geom_type == "Polygon" and not g.is_empty]


# ---------------------------------------------------------------- murs de béton (double trait + pointillé), isolant intérieur
trous = []
for (mur, u0, u1, *_z) in FENETRES_SS:
    if mur == "S": trous.append(box(u0, 0, u1, T_FOND))
    if mur == "N": trous.append(box(u0, Y_P1 - T_FOND, u1, Y_P1))
    if mur == "O": trous.append(box(0, u0, T_FOND, u1))
    if mur == "E": trous.append(box(X_A1 - T_FOND, u0, X_A1, u1))
murs = unary_union([box(x0, y0, x1, y1) for (x0, x1, y0, y1) in FOND]).difference(box(PORTE_SS[0], Y_P0, PORTE_SS[1], Y_P0 + T_FOND))
for g in polys(murs):
    ring = list(g.exterior.coords)[:-1]
    holes = [list(r.coords)[:-1] for r in g.interiors]
    f.beton(ring, holes)
    f.poly(ring, "S-FONDATION")
    for r in holes:
        f.poly(r, "S-FONDATION")
f.text("BAIE 36\"", sum(PORTE_SS) / 2, Y_P0 + 16, 2.6 * K)
for t_ in trous:                                         # fenêtres : cadre dans le mur
    x0, y0, x1, y1 = t_.bounds
    f.rect(x0, x1, y0, y1, "A-FENETRES")
    if x1 - x0 > y1 - y0:
        f.line((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), "A-FENETRES")
    else:
        f.line(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), "A-FENETRES")
for i, (mur, u0, u1, z0, z1) in enumerate(FENETRES_SS, 1):
    tag = f"{u1 - u0:.0f}Lx{z1 - z0:.0f}H"
    if mur in "SN":
        f.text(tag, (u0 + u1) / 2, (-13 if mur == "S" else Y_P1 + 13), 3.0 * K)
        f.repere((u0 + u1) / 2, (-26 if mur == "S" else Y_P1 + 26), f"FS{i}")
    else:
        f.text(tag, (-13 if mur == "O" else X_A1 + 13), (u0 + u1) / 2, 3.0 * K, rot=90)
        f.repere((-27 if mur == "O" else X_A1 + 27), (u0 + u1) / 2, f"FS{i}")
# isolant intérieur 2" + fourrures (trait fin)
inter_ss = enveloppe("RDC").buffer(-(T_FOND + 2.5), join_style=2)
for g in polys(inter_ss):
    f.poly(list(g.exterior.coords)[:-1], "C-ISOLANT")

# ---------------------------------------------------------------- semelles (tirets), semelles isolées, pieux
sem = unary_union([box(x0 - 6, y0 - 6, x1 + 6, y1 + 6) for (x0, x1, y0, y1) in FOND])
for g in polys(sem):
    for ring in [g.exterior] + list(g.interiors):
        f.poly(list(ring.coords)[:-1], "S-SEMELLES", linetype="TIRETS")
pb = POUTRE
f.line((pb["x0"], pb["y"]), (pb["x1"], pb["y"]), "S-POUTRES", linetype="TRAITMIXTE")
f.text("POUTRE (3) 1-3/4\"X11-7/8\" LVL", 112, pb["y"] - 8, 2.8 * K)
for x in COLONNES:
    s2 = SEMELLE_ISOLEE / 2
    f.rect(x - s2, x + s2, pb["y"] - s2, pb["y"] + s2, "S-SEMELLES", linetype="TIRETS")
    f.hatch([(x - 2, pb["y"] - 2), (x + 2, pb["y"] - 2), (x + 2, pb["y"] + 2), (x - 2, pb["y"] + 2)], "S-POUTRES")
f.renvoi((380 + 12, pb["y"] + 12), 318, 410, ["COLONNE D'ACIER AJUSTABLE", "SEMELLE 24\"X24\"X12\""], h=3.0 * K, cote="d")
for (px, py) in PIEUX:
    msp.add_circle(f.P(px, py), 5, dxfattribs={"layer": "S-PIEUX"})
    f.rect(px - 12, px + 12, py - 12, py + 12, "S-SEMELLES", linetype="TIRETS")
f.renvoi((6 - 8, 63 + 8), -96, 112, ["PIEU DE BÉTON (TUBE 10\")", "SEMELLE 24\"X24\", 5'-0\" SOUS LE SOL"], h=3.0 * K, cote="g")

# ---------------------------------------------------------------- escalier, mécanique
escalier_u(f, "ss", K)
for (x0_, x1_, y0_, y1_) in CAGE_SS:                         # murs de la cage d'escalier (2"x4" + gypse)
    f.rect(x0_, x1_, y0_, y1_, "A-MURS-INT")
f.text("MURS DE CAGE 2\"X4\" + GYPSE", 210, ESC_YN + 12, 2.4 * K)
for (x_, y_) in ((30, 268), (150, 60)):
    f.hexagone(x_, y_, "F1")
msp.add_circle(f.P(150, 34), 12, dxfattribs={"layer": "A-MOBILIER"}); f.text("PUISARD", 150, 18 + 34, 2.6 * K) if False else None
f.text("PUISARD (POINT BAS)", 196, 34, 2.6 * K)
msp.add_circle(f.P(300, 490), 11, dxfattribs={"layer": "A-MOBILIER"}); f.text("CE", 300, 490, 3.0 * K)
f.rect(340, 376, Y_P1 - T_FOND - 8.5, Y_P1 - T_FOND - 2.5, "A-MOBILIER"); f.text("PANNEAU", 358, Y_P1 - T_FOND - 16, 2.6 * K)
f.rect(372, 412, 440, 470, "A-MOBILIER"); f.text("VRC", 392, 455, 2.8 * K)
f.text("DRAIN DE PLANCHER", 300, 230, 2.6 * K); msp.add_circle(f.P(300, 218), 4, dxfattribs={"layer": "A-MOBILIER"})
f.detecteur(120, 420)
f.detecteur(330, 110)

# ---------------------------------------------------------------- projections (tirets) : terrasse, porche, perron arrière
for d in (TERRASSE, PERRON_E):
    f.rect(d["x0"], d["x1"], d["y0"], d["y1"], "A-EXTERIEUR", linetype="TIRETS")
f.text("TERRASSE AU-DESSUS", 60, 110, 3.2 * K); f.text("(SUR POTEAUX ET PIEUX)", 60, 99, 2.8 * K)
f.text("PORCHE", 24, 490, 3.0 * K); f.text("AU-DESSUS", 24, 480, 2.6 * K)
f.text("PERRON", 453, 372, 2.4 * K)

# ---------------------------------------------------------------- poutrelles (sens), locaux et niveaux
for (x, y0, y1) in ((90, Y_P0 + T_FOND + 6, pb["y"] - 14), (340, Y_P0 + T_FOND + 6, pb["y"] - 14), (290, pb["y"] + 14, 420), (90, pb["y"] + 14, 476),
                    (240, T_FOND + 6, Y_P0 - 6)):
    fleche(f, (x, y0), (x, y1), "S-POUTRES")
f.text("POUTRELLES EN I 11-7/8\" @ 16\" C/C", 98, 260, 2.6 * K, rot=90)
f.text("POUTRELLES EN I 11-7/8\" @ 16\" C/C", 248, 88, 2.6 * K, rot=90)
f.titre_local("SOUS-SOL NON FINI", 220, 290, 4.6 * K)
f.text("HAUTEUR LIBRE ENV. 7'-7\" SOUS POUTRELLES", 220, 276, 3.0 * K)
f.titre_local("RANGEMENT", 320, 130, 4.0 * K)
f.titre_local("SALLE MÉCANIQUE", 350, 410, 3.4 * K) if False else None
f.text("MÉCANIQUE", 358, 480, 3.0 * K, layer="A-TITRES")
for (x, y) in ((60, 200), (320, 80)):
    f.text("NIV. DALLE", x, y + 6, 3.0 * K); f.text(fmt_z(Z_DALLE) + " / RÉF.", x, y - 3, 3.0 * K)
    f.line((x - 14, y + 1.5), (x + 14, y + 1.5), "C-NIVEAUX")
f.text("SEMELLE DE L'AILE EN GRADINS : DESSOUS À " + fmt_z(Z_SEM_AILE_BAS), 276, -44, 2.6 * K)
f.coupe((232, -178), (232, 664), "1", "A-301", 180)
f.coupe((-138, 396), (590, 396), "2", "A-302", 90)

# ---------------------------------------------------------------- grille d'axes (bulles aux deux bouts)
f.grille(AXES_X, AXES_Y, 0, L_PRINC, 0, Y_P1, bx=(-212, 702), by=(-172, 632))

# ---------------------------------------------------------------- cotation (au béton)
BAS = lambda v: 0.0 if v >= X_A0 else Y_P0
f.chaine([0, X_A0, 170, 218, 354, 402, L_PRINC], -76, att=BAS)
f.chaine([0, X_A0, L_PRINC], -102, att=BAS)
f.cote(0, L_PRINC, -128, att=BAS)
HAUT = lambda v: Y_P1
f.chaine([0, X_RET, L_PRINC], Y_P1 + 56, att=Y_P1)
f.cote(0, L_PRINC, Y_P1 + 82, att=Y_P1)
f.chaine([pb["x0"]] + COLONNES + [pb["x1"]], 312, att=pb["y"])
f.chaine([Y_P0, 222, 258, Y_RET0, Y_P1], -60, vertical=True, att=0)
f.cote(Y_P0, Y_P1, -86, vertical=True, att=0)
f.chaine([0, 60, 108, Y_P0, 220, 256, Y_P1], 524, vertical=True, att=L_PRINC)
f.chaine([0, Y_P0, Y_MID, Y_P1], 550, vertical=True, att=L_PRINC)
f.cote(0, Y_P1, 576, vertical=True, att=L_PRINC)

nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DES FONDATIONS", "ÉCH. : 3/16\" = 1'-0\"", MARGE + 22 * K, MARGE + 30 * K)
echelle_graphique(f, MARGE + 150 * K, MARGE + 12 * K)
n_, fo_ = folio("A-103")
cadre(f, ["PLAN DES FONDATIONS"], n_, fo_, "3/16\"=1'-0\"",
      blocs=[bloc_legende_niveaux([("DESSUS SEMELLE " + fmt_z(Z_SEMELLE_HAUT), ("AR-CONC", 0.7)), ("DALLE " + fmt_z(Z_DALLE) + " / RÉF.", ("ANSI31", 9)),
                                   ("PIEUX -5'-0\" SOUS LE SOL", None)]),
             bloc_notes(["REPÈRES FS : VOIR LE TABLEAU DES", "OUVERTURES (A-401) ; F1 : VOIR A-301.", "NIVEAUX DEPUIS LE SOL FINI DE", "RÉFÉRENCE (±0'-0\", ANGLE NORD).", "",
                         "MURS DE FONDATION : BÉTON 25 MPA,", "8\" D'ÉPAISSEUR, DESSUS À " + fmt_z(Z_FOND) + ".",
                         "SEMELLES CONTINUES 20\"X8\".", "DALLE 4\" SUR PIERRE 0-3/4\" 6\" ET", "POLYÉTHYLÈNE 6 MIL.",
                         "DRAIN FRANÇAIS 4\" AVEC FILTRE,", "RACCORDÉ AU PUISARD.", "ISOLANT INT. RSI 2,99 MIN.",
                         "", "TERRAIN EN PENTE VERS LE SUD :", "SEMELLES EN GRADINS, 5'-0\" DE", "COUVERTURE AU POINT BAS : À", "PRÉCISER SELON LE RELEVÉ.",
                         "", "CAPACITÉ DU SOL À CONFIRMER :", "AUCUNE ÉTUDE DE SOL FOURNIE."],
                        h=3.4 * K),
             bloc_legende_structure(), bloc_diagramme_coupes()])
print("A-103 audit:", sauver(doc, f"{OUT}/A-103_plan-fondations.dxf"), "entités:", len(msp))
