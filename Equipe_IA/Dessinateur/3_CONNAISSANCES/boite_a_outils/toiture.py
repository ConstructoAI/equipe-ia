#!/usr/bin/env python3
"""A-103 — Plan de toiture et de charpente (3/16" = 1'-0"), dessiné à partir de modele.py.
Versants, faîtage, pentes, toits plats et leurs pentes d'écoulement, fermes (sens, espacement, types), solives du
toit plat, poutres, grille d'axes, tableau des fermes et des solives. Structure à valider par un ingénieur."""
import sys
from feuille import *
from feuille import TA
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
f = Feuille(doc, ox=292.0, oy=448.0)
msp = f.msp
r = TOITS["P"]
TP, AUV = TOITS_PLATS[0], TOITS_PLATS[1]

# ---------------------------------------------------------------- murs sous la toiture (tirets)
f.rect(0, X_ANN1, 0, PROF, "A-TOIT-PROJ", linetype="TIRETS")
f.line((L_PRINC, 0), (L_PRINC, PROF), "A-TOIT-PROJ", linetype="TIRETS")

# ---------------------------------------------------------------- fermes du toit principal (trait fin, @ 24" c/c)
xs = [float(x) for x in range(0, int(L_PRINC) + 1, 24)]
for x in xs:
    f.line((x, r["ys"]), (x, r["yn"]), "S-FERMES")
# ---------------------------------------------------------------- toit A : contour, faîtage, noue de raccord
f.rect(r["x0"], r["x1"], r["ys"], r["yn"], "A-TOIT")
f.line((r["x0"], r["yr"]), (r["x1"], r["yr"]), "A-TOIT", lineweight=50)
c = CHEMINEE
f.rect(c["x0"], c["x1"], c["y0"], c["y1"], "A-TOIT")
f.line((c["x0"], c["y0"]), (c["x1"], c["y1"]), "A-TOIT"); f.line((c["x0"], c["y1"]), (c["x1"], c["y0"]), "A-TOIT")
f.renvoi((c["x1"], c["y1"]), 334, 246, ["CHEMINÉE PRÉFABRIQUÉE ; SOLIN ET CRIQUET", "CHEVÊTRE DANS LES FERMES (FABRICANT)"], h=3.0 * K)

# ---------------------------------------------------------------- toits plats B (annexe et abri) et C (auvent)
f.rect(TP["x0"], TP["x1"], TP["y0"], TP["y1"], "A-TOIT")
for y in [float(v) for v in range(16, int(PROF), 16)]:              # solives 2"x10" @ 16" c/c
    f.line((L_PRINC, y), (X_ABRI1, y), "S-FERMES")
f.line((X_ABRI1 - 3, TP["y0"]), (X_ABRI1 - 3, TP["y1"]), "S-POUTRES", linetype="TRAITMIXTE")
f.rect(AUV["x0"], AUV["x1"], AUV["y0"], AUV["y1"], "A-TOIT")
f.line((AUV["x0"], -66), (AUV["x1"], -66), "S-POUTRES", linetype="TRAITMIXTE")
for (px, py) in POTEAUX_AUVENT + POTEAUX_ABRI:
    f.rect(px - 3, px + 3, py - 3, py + 3, "S-POUTRES")
    f.hatch([(px - 3, py - 3), (px + 3, py - 3), (px + 3, py + 3), (px - 3, py + 3)], "S-POUTRES")
# écoulement du toit plat vers le nord et dalots (emplacement à confirmer)
for y in (60.0, 250.0):                                            # portée des solives : est-ouest
    fleche(f, (L_PRINC + 8, y), (X_ABRI1 - 8, y), "S-FERMES")
for x in (590.0, 720.0):
    f.rect(x - 6, x + 6, TP["y1"] - 4, TP["y1"] + 2, "A-TOIT")
f.renvoi((590, TP["y1"] - 4), 556, 292, ["DALOTS ET DESCENTES PLUVIALES", "(EMPLACEMENT À CONFIRMER)"], h=3.0 * K)

# ---------------------------------------------------------------- pentes et étiquettes des toits
f.pente(60, 230, 10, 12, 1)
f.pente(60, 70, 10, 12, 1)
for (x, y0, y1) in ((120, r["yr"] + 10, r["yn"] - 6), (120, r["yr"] - 10, r["ys"] + 6), (460, r["yr"] + 10, r["yn"] - 6),
                    (460, r["yr"] - 10, r["ys"] + 6)):
    f.line((x, y0), (x, y1), "A-TOIT")
    f.hatch([(x, y1), (x - 3, y1 + (8 if y1 < y0 else -8)), (x + 3, y1 + (8 if y1 < y0 else -8))], "A-TOIT")

def etiquette_toit(x, y, titre, lignes):
    f.text(titre, x, y, 6.0 * K, layer="A-TITRES")
    for i, s in enumerate(lignes):
        f.text(s, x, y - 11 - 6.4 * i, 2.9 * K, layer="A-TEXTE")

etiquette_toit(264, 232, "TOIT A", ["VERSANTS 10:12 · BARDEAUX D'ASPHALTE", "FERMES TYPE A @ 24\" C/C"])
etiquette_toit(264, 90, "TOIT A", ["VERSANTS 10:12 · BARDEAUX D'ASPHALTE", "FERMES TYPE A @ 24\" C/C"])
f.text("FAÎTAGE (AÉRATEUR DE FAÎTE)", 264, r["yr"] + 5, 3.0 * K, layer="A-TEXTE")
etiquette_toit(650, 200, "TOIT B", ["TOIT PLAT · MEMBRANE", "ÉLASTOMÈRE 2 PLIS", "PENTE 1/4\" : 12\" VERS LE NORD"])
f.text("SOLIVES 2\"X10\" @ 16\" C/C", 650, 110, 2.9 * K, layer="A-TEXTE")
f.text("PORTÉES 13'-7 1/2\" ET 6'-1 1/2\"", 650, 101, 2.9 * K, layer="A-TEXTE")
f.text("TOIT C — AUVENT", 476, -20, 3.4 * K, layer="A-TITRES")
f.text("TOIT PLAT · MEMBRANE", 476, -32, 2.6 * K, layer="A-TEXTE")
f.text("STRUCTURE : VOIR INGÉNIEUR", 476, -42, 2.6 * K, layer="A-TEXTE")
f.text("POUTRE LVL", 570, -60, 2.6 * K, layer="A-TEXTE")
f.text("POUTRE LVL SUR POTEAUX D'ACIER", X_ABRI1 - 12, 236, 2.6 * K, layer="A-TEXTE", rot=90)
f.text("FERME DE PIGNON", 6, 250, 2.6 * K, layer="A-TEXTE", rot=90)
f.text("FERME DE PIGNON", L_PRINC - 6, 250, 2.6 * K, layer="A-TEXTE", rot=90)
f.text("SOLIVES SUR ÉTRIERS, LISSE D'APPUI AU MUR PORTEUR (AXE 2)", 590, 30, 2.4 * K, layer="A-TEXTE")

# ---------------------------------------------------------------- grille d'axes et cotes
f.grille(AXES_X, AXES_Y, 0, X_ABRI1, 0, PROF, bx=(-130, 420), by=(-110, 884))
f.chaine([r["x0"], 0, L_PRINC], 370, att=r["yn"])
f.chaine([L_PRINC, X_ANN1, X_ABRI1, TP["x1"]], 370, att=TP["y1"])
f.cote(r["x0"], TP["x1"], 396, att=PROF + 12)
f.chaine([r["ys"], 0, r["yr"], PROF, r["yn"]], -60, vertical=True, att=r["x0"])
f.cote(r["ys"], r["yn"], -84, vertical=True, att=r["x0"])
f.chaine([TP["y0"], 0, PROF, TP["y1"]], 850, vertical=True, att=TP["x1"])

# ---------------------------------------------------------------- tableau des fermes et solives
RANG = 8.6 * K
cols = [("TYPE", 22), ("PORTÉE", 50), ("PENTE", 22), ("TALON", 20), ("DÉBORDS", 30), ("ESPAC.", 24), ("QTÉ", 16), ("ZONE", 112)]
lignes = [("A", "26'-0\"", "10:12", "11\"", "12\" / 6\"", "24\" C/C", f"{len(xs) - 2}", "TOIT PRINCIPAL (AXES 1 À 2)"),
          ("A-P", "26'-0\"", "10:12", "11\"", "12\" / 6\"", "—", "2", "PIGNONS OUEST ET EST (AXES 1 ET 2)"),
          ("SOL. B", "13'-7 1/2\" + 6'-1 1/2\"", "1/4\":12\"", "S.O.", "12\"", "16\" C/C", f"{len(range(int(TP['y0']), int(TP['y1']) + 1, 16))}", "TOIT PLAT (AXES 2 À 4), 2\"X10\""),
          ("C", "13'-6\" (POUTRE)", "PLAT", "S.O.", "S.O.", "—", "—", "AUVENT : SELON L'INGÉNIEUR")]
x0, ytop = MARGE + 22 * K, MARGE + 210 * K
msp.add_text("FERMES ET SOLIVES DE TOIT", height=5.6 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"}).set_placement((x0, ytop + 9 * K), align=TA.LEFT)
larg = sum(w for _, w in cols) * K
y = ytop
for j, row in enumerate([tuple(c for c, _ in cols)] + lignes):
    xx = x0
    for (val, (_, w)) in zip(row, cols):
        msp.add_text(str(val), height=(3.3 if j == 0 else 3.6) * K, dxfattribs={"layer": "A-TITRES" if j == 0 else "A-TEXTE", "style": "PLAN"}).set_placement(
            (xx + 2 * K, y - RANG / 2), align=TA.MIDDLE_LEFT)
        xx += w * K
    y -= RANG
    msp.add_line((x0, y), (x0 + larg, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
xx = x0
for (_, w) in cols + [("", 0)]:
    msp.add_line((xx, ytop), (xx, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    xx += w * K
msp.add_lwpolyline([(x0, ytop), (x0 + larg, ytop), (x0 + larg, y), (x0, y)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})
notes = ["FERMES PRÉFABRIQUÉES À TALON SURÉLEVÉ : DESSINS SCELLÉS DU FABRICANT, CONTREVENTEMENT ET ANCRAGES (ÉTRIERS",
         "ANTI-SOULÈVEMENT) SELON LE FABRICANT. PORTÉES DES SOLIVES DU TOIT PLAT ET STRUCTURE DE L'AUVENT : À VALIDER PAR",
         "UN INGÉNIEUR (CHARGES DE NEIGE ET ACCUMULATION CONTRE LE MUR DU CORPS PRINCIPAL, CNB 4.1.6)."]
for i, s in enumerate(notes):
    msp.add_text(s, height=3.2 * K, dxfattribs={"layer": "A-TEXTE", "style": "PLAN"}).set_placement((x0, y - 7 * K - 5.8 * K * i), align=TA.LEFT)
ING = ["LINTEAUX DES BAIES F01 ET F02 (120\") DU MUR SUD QUI PORTE LES FERMES ; TRUMEAU DE 36\" ENTRE ELLES.",
       "CONTREVENTEMENT : OUVERTURES ≈ 59 % DU MUR SUD ET ≈ 62 % DU MUR OUEST.",
       "SOLIVES 2\"X10\" DU TOIT PLAT (13'-7 1/2\") ET ACCUMULATION DE NEIGE CONTRE LE CORPS PRINCIPAL.",
       "SOLIVE TRIPLE SOUS LE MUR PORTEUR (AXE 2) ET CHARGE PONCTUELLE SUR LA POUTRE CENTRALE.",
       "POUTRE ET SOLIVES DE L'AUVENT ; RELEVÉ DE MEMBRANE SOUS L'AVANT-TOIT (DÉTAIL À PRÉPARER).",
       "PERRON DE BÉTON ARMÉ SUR PIEUX ; LINTEAUX DES FENÊTRES DE SOUS-SOL (4\" DE BÉTON AU-DESSUS).",
       "CHEVÊTRE DES FERMES AU DROIT DE LA CHEMINÉE ; HAUBANAGE SELON LE FABRICANT."]
ying = y - 7 * K - 5.8 * K * len(notes) - 14 * K
msp.add_text("POINTS À FAIRE VALIDER PAR UN INGÉNIEUR", height=4.6 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"}).set_placement((x0, ying), align=TA.LEFT)
for i, s in enumerate(ING):
    msp.add_text(f"{i + 1}. {s}", height=3.2 * K, dxfattribs={"layer": "A-TEXTE", "style": "PLAN"}).set_placement((x0, ying - 9 * K - 5.8 * K * i), align=TA.LEFT)

nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DE TOITURE ET DE CHARPENTE", "ÉCH. : 3/16\" = 1'-0\"", x0 + larg + 30 * K, MARGE + 30 * K)
echelle_graphique(f, x0 + larg + 30 * K, MARGE + 8 * K)
cadre(f, ["PLAN DE TOITURE", "ET DE CHARPENTE"], "4", "A-103 · 4 DE 9", "3/16\"=1'-0\"",
      blocs=[bloc_notes(["PENTES : VERSANTS 10:12 ; TOITS PLATS", "1/4\" : 12\" MIN. VERS LES DALOTS.", "",
                         "VENTILATION DES COMBLES : 1/300 DE", "LA SURFACE ISOLÉE, SOFFITES PERFORÉS", "ET AÉRATEUR DE FAÎTE.", "",
                         "MEMBRANE AUTOCOLLANTE AUX", "AVANT-TOITS ET AUX RACCORDS.", "",
                         "STRUCTURE : CONCEPTION SCHÉMATIQUE,", "À VALIDER PAR UN INGÉNIEUR."], titre="NOTES :")])
print("A-103 audit:", sauver(doc, f"{OUT}/A-103_plan-toiture-charpente.dxf"), len(msp))
