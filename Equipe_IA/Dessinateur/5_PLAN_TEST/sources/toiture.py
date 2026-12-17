#!/usr/bin/env python3
"""A-104 — Plan de toiture et de charpente (3/16" = 1'-0"), dessiné à partir de modele.py.
Toiture en T : corps principal 10:12 (fermes à ciseaux), aile 5:12, noues, auvents, fermes, tableau et liste pour l'ingénieur."""
import sys
from feuille import *
from feuille import TA
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
f = Feuille(doc, ox=379.0, oy=372.0)
msp = f.msp
r = TOITS["P"]
a = TOIT_A
YN_R = y_noue(a["xr"])                                              # rencontre des faîtages

# ---------------------------------------------------------------- murs sous la toiture (tirets)
f.poly([(0, Y_P0), (X_A0, Y_P0), (X_A0, 0), (X_A1, 0), (X_A1, Y_P1), (0, Y_P1)], "A-TOIT-PROJ", linetype="TIRETS")

# ---------------------------------------------------------------- fermes du corps principal (trait fin, @ 24" c/c), interrompues par les noues
xs = [float(x) for x in range(0, int(L_PRINC) + 1, 24)]
for x in xs:
    if x == 0 or x == L_PRINC:
        continue
    yb = y_noue(x) if X_A0 - DEB <= x <= X_A1 + DEB else r["ys"]
    f.line((x, yb), (x, r["yn"]), "S-FERMES")
# ---------------------------------------------------------------- fermes de l'aile (@ 24" c/c) et fermes de remplissage entre les noues
ysa = [float(y) for y in range(0, int(YN_R), 24)]
n_aile = n_rempl = 0
for y in ysa:
    if y <= Y_P0:
        f.line((a["xe0"], y), (a["xe1"], y), "S-FERMES"); n_aile += 1
    else:
        d = (y - Y_P0) * PENTE / PENTE_A
        f.line((X_A0 + d, y), (X_A1 - d, y), "S-FERMES"); n_rempl += 1

# ---------------------------------------------------------------- corps principal : contour, faîtage
y_c = y_noue(a["xe0"])
f.poly([(r["x0"], r["ys"]), (a["xe0"], r["ys"]), (a["xe0"], y_c)], "A-TOIT", close=False)
f.poly([(a["xe1"], y_c), (a["xe1"], r["yn"]), (r["x0"], r["yn"]), (r["x0"], r["ys"])], "A-TOIT", close=False)
f.line((r["x0"], r["yr"]), (r["x1"], r["yr"]), "A-TOIT", lineweight=50)
f.text("FAÎTAGE (AÉRATEUR DE FAÎTE)", 120, r["yr"] + 7, 3.0 * K)
# ---------------------------------------------------------------- aile : contour, faîtage, noues
f.poly([(a["xe0"], y_c), (a["xe0"], a["ys"]), (a["xe1"], a["ys"]), (a["xe1"], y_c)], "A-TOIT", close=False)
f.line((a["xr"], a["ys"]), (a["xr"], YN_R), "A-TOIT", lineweight=50)
f.line((a["xe0"], y_c), (a["xr"], YN_R), "A-TOIT", lineweight=50)
f.line((a["xe1"], y_c), (a["xr"], YN_R), "A-TOIT", lineweight=50)
f.renvoi((190, y_noue(190)), 110, 262, ["NOUE MÉTALLIQUE"], h=3.0 * K, cote="g")
# ---------------------------------------------------------------- cheminée
c = CHEMINEE
f.rect(c["x0"], c["x1"], c["y0"], c["y1"], "A-TOIT")
f.line((c["x0"], c["y0"]), (c["x1"], c["y1"]), "A-TOIT"); f.line((c["x0"], c["y1"]), (c["x1"], c["y0"]), "A-TOIT")
f.renvoi((c["x1"], c["y1"]), 340, 118, ["CAISSON DE PIERRE, SOLIN ET CRIQUET", "CHEVÊTRE DANS LES FERMES"], h=2.8 * K)
# ---------------------------------------------------------------- auvents
av = AUVENT
f.rect(av["x0"], av["x1"], av["y0"], av["y1"], "A-TOIT")
f.text("AUVENT D'ENTRÉE", -15, (av["y0"] + av["y1"]) / 2, 2.6 * K, rot=90)
av = AUVENT_AILE
f.rect(av["x0"], av["x1"], av["y0"], av["y1"], "A-TOIT")
f.text("BANDEAU", (av["x0"] + av["x1"]) / 2, 84, 2.4 * K, rot=90)
# ---------------------------------------------------------------- terrasse (projection)
t = TERRASSE
f.rect(t["x0"], X_A0 - 24, t["y0"], r["ys"], "A-TOIT-PROJ", linetype="TIRETS")
f.text("TERRASSE AU-DESSOUS", 48, 60, 2.6 * K, layer="A-TOIT-PROJ", rot=90)
# ---------------------------------------------------------------- pentes et étiquettes des toits
f.pente(60, 440, 10, 12, 1)
f.pente(60, 228, 10, 12, 1)
f.pente(a["xr"] - 120, 48, 5, 12, 1)
for (x, y0_, y1_) in ((50, r["yr"] + 12, r["yn"] - 6), (50, r["yr"] - 12, r["ys"] + 6), (400, r["yr"] + 12, r["yn"] - 6), (400, r["yr"] - 12, y_noue(400) + 8)):
    f.line((x, y0_), (x, y1_), "A-TOIT")
    f.hatch([(x, y1_), (x - 3, y1_ + (8 if y1_ < y0_ else -8)), (x + 3, y1_ + (8 if y1_ < y0_ else -8))], "A-TOIT")


def etiquette_toit(x, y, titre, lignes):
    f.text(titre, x, y, 6.0 * K, layer="A-TITRES")
    for i, s in enumerate(lignes):
        f.text(s, x, y - 11 - 6.4 * i, 2.8 * K)


etiquette_toit(216, 450, "TOIT A", ["VERSANTS 10:12 · TÔLE À JOINTS DEBOUT", "FERMES À CISEAUX @ 24\" C/C"])
etiquette_toit(180, 300, "TOIT A", ["VERSANTS 10:12", "FERMES À CISEAUX @ 24\" C/C"])
etiquette_toit(200, 110, "TOIT B", ["AILE · VERSANTS 5:12", "FERMES @ 24\" C/C"])
f.text("FERME DE PIGNON", 10, 440, 2.4 * K, rot=90)
f.text("FERME DE PIGNON", L_PRINC - 10, 440, 2.4 * K, rot=90)
f.text("GOUTTIÈRES ET DESCENTES : EMPLACEMENT À CONFIRMER", 216, r["yn"] + 12, 2.6 * K)

# ---------------------------------------------------------------- grille d'axes et cotes
f.grille(AXES_X, AXES_Y, 0, L_PRINC, 0, Y_P1, bx=(-130, 664), by=(-150, 632))
f.chaine([r["x0"], 0, L_PRINC, r["x1"]], Y_P1 + 40, att=r["yn"])
f.cote(r["x0"], r["x1"], Y_P1 + 66, att=r["yn"])
f.chaine([a["xe0"], X_A0, a["xr"], X_A1, a["xe1"]], -44, att=a["ys"])
f.chaine([r["ys"], Y_P0, r["yr"], Y_P1, r["yn"]], -48, vertical=True, att=r["x0"])
f.cote(r["ys"], r["yn"], -72, vertical=True, att=r["x0"])
f.chaine([a["ys"], 0, Y_P0, YN_R], 490, vertical=True, att=a["xe1"])

# ---------------------------------------------------------------- tableau des fermes
RANG = 8.6 * K
cols = [("TYPE", 20), ("PORTÉE", 30), ("PENTE", 44), ("TALON", 18), ("DÉBORDS", 22), ("ESPAC.", 24), ("QTÉ", 14), ("ZONE", 88)]
lignes = [("A", "30'-0\"", "10:12 / INT. 5:12", "14\"", "18\"", "24\" C/C", f"{len(xs) - 2}", "CORPS PRINCIPAL, À CISEAUX"),
          ("A-P", "30'-0\"", "10:12", "14\"", "18\"", "—", "2", "PIGNONS OUEST ET EST"),
          ("B", "26'-0\"", "5:12 / INT. 2,5:12", "14\"", "18\"", "24\" C/C", f"{n_aile}", "AILE, À CISEAUX"),
          ("B-R", "VARIABLE", "5:12", "—", "—", "24\" C/C", f"{n_rempl}", "REMPLISSAGE ENTRE LES NOUES")]
x0, ytop = MARGE + 14 * K, MARGE + 148 * K
msp.add_text("FERMES DE TOIT", height=5.6 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"}).set_placement((x0, ytop + 9 * K), align=TA.LEFT)
larg = sum(w for _, w in cols) * K
y = ytop
for j, row in enumerate([tuple(c_ for c_, _ in cols)] + lignes):
    xx = x0
    for (val, (_, w)) in zip(row, cols):
        msp.add_text(str(val), height=(3.1 if j == 0 else 3.2) * K, dxfattribs={"layer": "A-TITRES" if j == 0 else "A-TEXTE", "style": "PLAN"}).set_placement(
            (xx + 1.6 * K, y - RANG / 2), align=TA.MIDDLE_LEFT)
        xx += w * K
    y -= RANG
    msp.add_line((x0, y), (x0 + larg, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
xx = x0
for (_, w) in cols + [("", 0)]:
    msp.add_line((xx, ytop), (xx, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    xx += w * K
msp.add_lwpolyline([(x0, ytop), (x0 + larg, ytop), (x0 + larg, y), (x0, y)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})
notes = ["FERMES PRÉFABRIQUÉES À TALON SURÉLEVÉ : DESSINS SCELLÉS DU FABRICANT, CONTREVENTEMENT ET ANCRAGES",
         "SELON LE FABRICANT. CHARGES DE NEIGE ET ACCUMULATION AUX NOUES ET CONTRE LE CORPS PRINCIPAL : CNB 4.1.6."]
for i, s in enumerate(notes):
    msp.add_text(s, height=3.0 * K, dxfattribs={"layer": "A-TEXTE", "style": "PLAN"}).set_placement((x0, y - 6 * K - 5.2 * K * i), align=TA.LEFT)
ING = ["POUTRE LVL DU PORCHE (15'-3\", POTEAU INTERMÉDIAIRE) : ELLE PORTE LE PIGNON OUEST ET L'ÉTAGE.",
       "LINTEAUX DE B01 (10'-0\"), DE LA PORTE-PATIO (8'-0\") ET DES VITRAGES F02 ET F11 (8'-6\").",
       "CONTREVENTEMENT : FAÇADE OUEST TRÈS OUVERTE, PORCHE EN RETRAIT, MURS NAINS DE 5'-0\".",
       "FERMES À CISEAUX DE 30'-0\" : POUSSÉE HORIZONTALE ET APPUIS SUR LES MURS NAINS.",
       "MUR DE PIGNON OUEST DE PLUS DE 16'-0\" DE HAUT AUTOUR DU VITRAGE F12 (OSSATURE CONTINUE).",
       "TERRASSE : POTEAUX DE 7'-0\", CONTREVENTEMENT, ATTACHE AU MUR, GARDE-CORPS DE 42\".",
       "SEMELLES EN GRADINS, POUSSÉE DES TERRES SUR SOL EN PENTE, ÉTUDE DE SOL ET DRAINAGE."]
ying = y - 6 * K - 5.2 * K * len(notes) - 10 * K
msp.add_text("POINTS À FAIRE VALIDER PAR UN INGÉNIEUR", height=4.6 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"}).set_placement((x0, ying), align=TA.LEFT)
for i, s in enumerate(ING):
    msp.add_text(f"{i + 1}. {s}", height=3.0 * K, dxfattribs={"layer": "A-TEXTE", "style": "PLAN"}).set_placement((x0, ying - 8 * K - 5.2 * K * i), align=TA.LEFT)

nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DE TOITURE ET DE CHARPENTE", "ÉCH. : 3/16\" = 1'-0\"", x0 + larg + 18 * K, MARGE + 30 * K)
echelle_graphique(f, x0 + larg + 18 * K, MARGE + 8 * K)
n_, fo_ = folio("A-104")
cadre(f, ["PLAN DE TOITURE", "ET DE CHARPENTE"], n_, fo_, "3/16\"=1'-0\"",
      blocs=[bloc_notes(["PENTES : CORPS PRINCIPAL 10:12 ;", "AILE 5:12 (ESTIMÉES SUR LA PHOTO).", "",
                         "VENTILATION DES COMBLES : 1/300 DE", "LA SURFACE ISOLÉE, SOFFITES PERFORÉS", "ET AÉRATEUR DE FAÎTE.", "",
                         "TÔLE À JOINTS DEBOUT SELON LA PHOTO ;", "EN GAMME ÉCONOMIQUE : BARDEAUX", "D'ASPHALTE (À CONFIRMER).", "",
                         "MEMBRANE AUTOCOLLANTE AUX", "AVANT-TOITS ET AUX NOUES.", "",
                         "STRUCTURE : CONCEPTION SCHÉMATIQUE,", "À VALIDER PAR UN INGÉNIEUR."], titre="NOTES :")])
print("A-104 audit:", sauver(doc, f"{OUT}/A-104_plan-toiture-charpente.dxf"), len(msp))
