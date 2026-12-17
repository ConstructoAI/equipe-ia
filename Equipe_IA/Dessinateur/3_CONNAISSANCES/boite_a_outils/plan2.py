#!/usr/bin/env python3
"""A-102 — Plan des fondations et du sous-sol (style feuille de permis), dessiné à partir de modele.py."""
import sys
from shapely.geometry import box
from shapely.ops import unary_union
from feuille import *
from feuille import TA
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
f = Feuille(doc, ox=292.0, oy=448.0)
msp = f.msp


def polys(geom):
    return [g for g in (list(geom.geoms) if hasattr(geom, "geoms") else [geom]) if g.geom_type == "Polygon" and not g.is_empty]


# ---------------------------------------------------------------- murs de béton (double trait + pointillé), isolant intérieur
trous = []
for (mur, u0, u1) in FENETRES_SS:
    if mur == "S": trous.append(box(u0, 0, u1, T_FOND))
    if mur == "N": trous.append(box(u0, PROF - T_FOND, u1, PROF))
    if mur == "O": trous.append(box(0, u0, T_FOND, u1))
    if mur == "E": trous.append(box(X_ANN1 - T_FOND, u0, X_ANN1, u1))
murs = unary_union([box(x0, y0, x1, y1) for (x0, x1, y0, y1) in FOND])
for g in polys(murs):
    ring = list(g.exterior.coords)[:-1]
    holes = [list(r.coords)[:-1] for r in g.interiors]
    f.beton(ring, holes)
    f.poly(ring, "S-FONDATION")
    for r in holes:
        f.poly(r, "S-FONDATION")
for t_ in trous:                                         # fenêtres : cadre dans le mur
    x0, y0, x1, y1 = t_.bounds
    f.rect(x0, x1, y0, y1, "A-FENETRES")
    if x1 - x0 > y1 - y0:
        f.line((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), "A-FENETRES")
    else:
        f.line(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), "A-FENETRES")
for i, (mur, u0, u1) in enumerate(FENETRES_SS, 1):
    if mur in "SN":
        f.text("32Lx18H", (u0 + u1) / 2, (-14 if mur == "S" else PROF + 14), 3.2 * K)
        f.repere((u0 + u1) / 2, (-27 if mur == "S" else PROF + 27), f"FS{i}")
    else:
        f.text("32Lx18H", (-14 if mur == "O" else X_ANN1 + 14), (u0 + u1) / 2, 3.2 * K, rot=90)
        f.repere((-29 if mur == "O" else X_ANN1 + 29), (u0 + u1) / 2, f"FS{i}")
# isolant intérieur 2" + fourrures (trait fin)
f.rect(T_FOND + 2.5, X_ANN1 - T_FOND - 2.5, T_FOND + 2.5, PROF - T_FOND - 2.5, "C-ISOLANT")

# ---------------------------------------------------------------- semelles (tirets), semelles isolées, pieux
sem = unary_union([box(x0 - 6, y0 - 6, x1 + 6, y1 + 6) for (x0, x1, y0, y1) in FOND])
for g in polys(sem):
    for ring in [g.exterior] + list(g.interiors):
        f.poly(list(ring.coords)[:-1], "S-SEMELLES", linetype="TIRETS")
pb = POUTRE
f.line((pb["x0"], pb["y"]), (pb["x1"], pb["y"]), "S-POUTRES", linetype="TRAITMIXTE")
f.text("POUTRE (3) 1-3/4\"X11-7/8\" LVL", 136, pb["y"] + 7, 3.2 * K, align=TA.LEFT)
for x in COLONNES:
    s2 = SEMELLE_ISOLEE / 2
    f.rect(x - s2, x + s2, pb["y"] - s2, pb["y"] + s2, "S-SEMELLES", linetype="TIRETS")
    f.hatch([(x - 2, pb["y"] - 2), (x + 2, pb["y"] - 2), (x + 2, pb["y"] + 2), (x - 2, pb["y"] + 2)], "S-POUTRES")
f.renvoi((600 + 12, pb["y"] + 12), 617, 174, ["COLONNE D'ACIER", "AJUSTABLE SUR SEMELLE", "24\"X24\"X12\""])
for (px, py) in PIEUX:
    msp.add_circle(f.P(px, py), 5, dxfattribs={"layer": "S-PIEUX"})
    f.rect(px - 12, px + 12, py - 12, py + 12, "S-SEMELLES", linetype="TIRETS")
f.renvoi((-138 + 6, 30 + 6), -98, 74, ["PIEU DE BÉTON (TUBE 10\")", "SUR SEMELLE 24\"X24\""])

# ---------------------------------------------------------------- escalier (monte vers le sud), mécanique
from plan_geom import escalier_u
escalier_u(f, "ss", K)
for (x0_, x1_, y0_, y1_) in CAGE_SS:                         # murs de la cage d'escalier (2"x4" + gypse)
    f.rect(x0_, x1_, y0_, y1_, "A-MURS-INT")
f.text("MURS DE CAGE 2\"X4\" + GYPSE", 568, 306, 2.4 * K)
for (x_, y_) in ((24, 200), (676, 160)):
    f.hexagone(x_, y_, "F1")
msp.add_circle(f.P(660, 40), 12, dxfattribs={"layer": "A-MOBILIER"})
f.text("PUISARD", 660, 60, 2.8 * K)
msp.add_circle(f.P(652, 266), 11, dxfattribs={"layer": "A-MOBILIER"}); f.text("CE", 652, 266, 3.0 * K)
f.rect(640, 676, PROF - T_FOND - 6, PROF - T_FOND, "A-MOBILIER"); f.text("PANNEAU", 658, PROF - T_FOND - 12, 2.6 * K)
f.rect(626, 676, 200, 230, "A-MOBILIER"); f.text("VRC", 651, 215, 2.8 * K)
f.text("DRAIN DE PLANCHER", 560, 60, 2.6 * K); msp.add_circle(f.P(560, 48), 4, dxfattribs={"layer": "A-MOBILIER"})
f.detecteur(300, 220)

# ---------------------------------------------------------------- projections (tirets) : terrasse, perron, abri
for d in (PERRON, TERRASSE):
    f.rect(d["x0"], d["x1"], d["y0"], d["y1"], "A-EXTERIEUR", linetype="TIRETS")
f.rect(X_ANN1, X_ABRI1, 0, PROF, "A-EXTERIEUR", linetype="TIRETS")
f.text("TERRASSE AU-DESSUS", -72, 170, 3.4 * K); f.text("(SUR PIEUX)", -72, 160, 3.0 * K)
f.text("PERRON DE BÉTON ARMÉ", 564, -24, 2.8 * K); f.text("SUR PIEUX", 564, -33, 2.8 * K)
f.text("ABRI : GRAVIER COMPACTÉ", 732, 80, 3.0 * K, rot=90)

# ---------------------------------------------------------------- poutrelles (sens), solive triple, locaux et niveaux
for (x, y0, y1) in ((90, T_FOND + 6, pb["y"] - 8), (90, pb["y"] + 8, PROF - T_FOND - 6), (450, T_FOND + 6, pb["y"] - 8),
                    (450, pb["y"] + 8, PROF - T_FOND - 6), (684, 80, pb["y"] - 8)):
    fleche(f, (x, y0), (x, y1), "S-POUTRES")
f.text("POUTRELLES EN I 9-1/2\" @ 16\" C/C", 98, 80, 2.8 * K, rot=90)
f.text("POUTRELLES EN I 9-1/2\" @ 16\" C/C", 98, 234, 2.8 * K, rot=90)
f.line((524, T_FOND + 2.5), (524, PROF - T_FOND - 2.5), "S-POUTRES", linetype="TIRETS")
f.text("SOLIVE TRIPLE SOUS MUR PORTEUR", 532, 62, 2.6 * K, rot=90)
f.titre_local("SOUS-SOL NON FINI", 240, 80, 4.6 * K)
f.titre_local("SALLE MÉCANIQUE", 652, 246, 3.6 * K)
f.text("HAUTEUR LIBRE ENV. 7'-9\" SOUS POUTRELLES", 240, 64, 3.0 * K)
for (x, y) in ((40, 40), (390, 270)):
    f.text("NIV. DALLE", x, y + 6, 3.0 * K); f.text(fmt_z(Z_DALLE) + " / SOL", x, y - 3, 3.0 * K)
    f.line((x - 12, y + 1.5), (x + 12, y + 1.5), "C-NIVEAUX")
f.coupe((240, -186), (240, 392), "1", "A-301", 180)
f.coupe((-262, 96), (800, 96), "2", "A-301", 90)

# ---------------------------------------------------------------- grille d'axes (bulles aux deux bouts)
f.grille(AXES_X, AXES_Y, 0, X_ABRI1, 0, PROF, bx=(-206, 424), by=(-262, 884))

# ---------------------------------------------------------------- cotation (au béton)
f.chaine([0, 48, 80, 216, 248, 528, 696], -100, att=0)
f.chaine([0, 528, 696], -128, att=0)
f.cote(0, 696, -156, att=0)
f.chaine([0, 96, 128, 420, 452, 640, 672, 696], PROF + 50, att=PROF)
f.chaine([T_FOND] + COLONNES + [X_ANN1 - T_FOND], 120, att=pb["y"])
f.chaine([0, 60, 92, 156, PROF], -196, vertical=True, att=0)
f.cote(0, PROF, -226, vertical=True, att=0)
f.chaine([0, 110, 142, PROF], 830, vertical=True, att=X_ANN1)
f.cote(0, PROF, 858, vertical=True, att=X_ANN1)

nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DES FONDATIONS", "ÉCH. : 3/16\" = 1'-0\"", MARGE + 22 * K, MARGE + 30 * K)
echelle_graphique(f, MARGE + 150 * K, MARGE + 12 * K)
cadre(f, ["PLAN DES FONDATIONS"], "3", "A-102 · 3 DE 9", "3/16\"=1'-0\"",
      blocs=[bloc_legende_niveaux([("DESSUS SEMELLE -5'-6\"", ("AR-CONC", 0.7)), ("DALLE -5'-2\" / SOL", ("ANSI31", 9)),
                                   ("PIEUX -5'-0\" MIN.", None)]),
             bloc_notes(["REPÈRES FS : VOIR LE TABLEAU DES", "OUVERTURES (A-401) ; F1 : VOIR A-301.", "NIVEAUX DEPUIS LE SOL FINI (±0'-0\").", "", "MURS DE FONDATION : BÉTON 25 MPA,", "8\" D'ÉPAISSEUR, DESSUS À +2'-6\"", "DU SOL FINI.",
                         "SEMELLES CONTINUES 20\"X8\".", "DALLE 4\" SUR PIERRE 0-3/4\" 6\" ET", "POLYÉTHYLÈNE 6 MIL.",
                         "DRAIN FRANÇAIS 4\" AVEC FILTRE,", "RACCORDÉ AU PUISARD.", "ISOLANT INT. RSI 2,99 MIN.",
                         "", "TOUTES LES POUTRELLES DOIVENT", "AVOIR DES ENTRETOISES À 6'-0\"", "MAX. OU DES FOURRURES EN",
                         "DESSOUS AU 16\" C/C.", "", "CAPACITÉ DU SOL À CONFIRMER :", "AUCUNE ÉTUDE DE SOL FOURNIE.", "",
                         "FENÊTRES DE SOUS-SOL : 4\" DE BÉTON", "AU-DESSUS ; LINTEAU ARMÉ SELON", "L'INGÉNIEUR."],
                        h=3.4 * K),
             bloc_legende_structure(), bloc_diagramme_coupes()])
err = sauver(doc, f"{OUT}/A-102_plan-fondations.dxf")
print("A-102 audit:", err, "entités:", len(msp))
