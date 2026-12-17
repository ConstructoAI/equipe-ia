#!/usr/bin/env python3
"""A-000 — Page de garde : titre du projet, perspectives du modèle 3D, index des feuilles (avec échelles), notes
générales encadrées, hypothèses retenues et plan clé (renvois des élévations et des coupes)."""
import sys, os, json
from PIL import Image
from feuille import *
from feuille import TA
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
msp = doc.modelspace()
f = Feuille(doc)
IMAGES = []


def T(s, x, y, h, layer="A-TEXTE", al=TA.LEFT):
    t = msp.add_text(s.upper(), height=h, dxfattribs={"layer": layer, "style": "PLAN"})
    t.set_placement((x, y), align=al)


def image(fichier, x, y, larg):
    im = Image.open(fichier)
    w, h = im.size
    idef = doc.add_image_def(filename=os.path.basename(fichier), size_in_pixel=(w, h))
    haut = larg * h / w
    msp.add_image(idef, insert=(x, y), size_in_units=(larg, haut), dxfattribs={"layer": "A-IMAGES"})
    msp.add_lwpolyline([(x, y), (x + larg, y), (x + larg, y + haut), (x, y + haut)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})
    IMAGES.append(dict(fichier=os.path.basename(fichier), x=x, y=y, larg=larg))
    return haut


# ---------------------------------------------------------------- titre du projet
X0 = MARGE + 20 * K
T("CHALET À PIGNON : PLAN TEST", X0, H - MARGE - 24 * K, 13 * K, "A-TITRES")
T("RÉSIDENCE UNIFAMILIALE NEUVE (RDC ET ÉTAGE SUR SOUS-SOL, AILE LATÉRALE ET TERRASSE)", X0, H - MARGE - 36 * K, 5.0 * K)
T("123 RUE DES ÉRABLES, VILLE-EXEMPLE (QC) · CLIENTS : MARIE TREMBLAY ET JEAN GAGNON (DONNÉES FICTIVES)", X0, H - MARGE - 45 * K, 4.0 * K)
T("JEU DE PLANS DE CONCEPTION SCHÉMATIQUE TIRÉ D'UNE SEULE PHOTOGRAPHIE — DOCUMENT DE TRAVAIL, À VALIDER ET À SCELLER PAR UN PROFESSIONNEL. AUCUN SCEAU.",
  X0, H - MARGE - 54 * K, 3.6 * K, "A-TITRES")

# ---------------------------------------------------------------- perspectives
ytop = H - MARGE - 66 * K
LARG1 = 560.0
_w, _h = Image.open(f"{OUT}/persp_no_c.png").size
h1 = image(f"{OUT}/persp_no_c.png", X0, ytop - LARG1 * _h / _w, LARG1)
T("PERSPECTIVE NORD-OUEST (FAÇADE PRINCIPALE, MÊME POINT DE VUE QUE LA PHOTO)", X0, ytop - h1 - 9 * K, 4.0 * K)
x2 = X0 + LARG1 + 22
l2 = 500.0
_w, _h = Image.open(f"{OUT}/persp_se_c.png").size
h2 = image(f"{OUT}/persp_se_c.png", x2, ytop - l2 * _h / _w, l2)
T("PERSPECTIVE SUD-EST (FAÇADES NON VISIBLES SUR LA PHOTO : PROPOSITION)", x2, ytop - h2 - 9 * K, 4.0 * K)
T("ILLUSTRATIONS TIRÉES DE LA MAQUETTE 3D SCHÉMATIQUE : TEINTES ET TEXTURES INDICATIVES.", x2, ytop - h2 - 17 * K, 3.2 * K)

# ---------------------------------------------------------------- index des feuilles (avec échelles)
ECH = {"A-000": "SANS ÉCHELLE", "A-101": "3/16\" = 1'-0\"", "A-102": "3/16\" = 1'-0\"", "A-103": "3/16\" = 1'-0\"", "A-104": "3/16\" = 1'-0\"",
       "A-201": "3/16\" = 1'-0\"", "A-202": "3/16\" = 1'-0\"", "A-301": "3/16\" = 1'-0\"", "A-302": "3/16\" = 1'-0\"", "A-303": "INDIQUÉE", "A-401": "SANS ÉCHELLE"}
yi = ytop - h1 - 26 * K
T("INDEX DES FEUILLES", X0, yi, 5.6 * K, "A-TITRES")
cols = [("FEUILLE", 30 * K), ("TITRE", 112 * K), ("ÉCHELLE", 42 * K)]
y = yi - 6 * K
R = 7.2 * K
larg = sum(w for _, w in cols)
rows = [tuple(n for n, _ in cols)] + [(c, t, ECH[c]) for (_n, c, t) in INDEX_FEUILLES]
for j, row in enumerate(rows):
    xx = X0
    for (val, (_, w)) in zip(row, cols):
        T(val, xx + 2.2 * K, y - R / 2, (3.2 if j == 0 else 3.4) * K, "A-TITRES" if j == 0 else "A-TEXTE", TA.MIDDLE_LEFT)
        xx += w
    msp.add_line((X0, y - R), (X0 + larg, y - R), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    y -= R
xx = X0
for (_, w) in cols + [("", 0)]:
    msp.add_line((xx, yi - 6 * K), (xx, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    xx += w
msp.add_lwpolyline([(X0, yi - 6 * K), (X0 + larg, yi - 6 * K), (X0 + larg, y), (X0, y)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})

# ---------------------------------------------------------------- notes générales (encadrées, avec ombre)
NOTES = ["LES COTES ÉCRITES ONT PRIORITÉ SUR LE DESSIN : NE PAS MESURER À L'ÉCHELLE.",
         "L'ENTREPRENEUR DOIT VÉRIFIER LES DIMENSIONS ET LES CONDITIONS AU CHANTIER AVANT LES TRAVAUX.",
         "TRAVAUX CONFORMES AU CODE DE CONSTRUCTION DU QUÉBEC ET AUX RÈGLEMENTS DE LA MUNICIPALITÉ.",
         "FERMES, POUTRES LVL ET POUTRELLES : DESSINS SCELLÉS DU FABRICANT.",
         "CAPACITÉ PORTANTE DU SOL À CONFIRMER ; SEMELLES À L'ABRI DU GEL, EN GRADINS SELON LE TERRAIN.",
         "RADON : TUYAU DE DÉPRESSURISATION SOUS LA DALLE, BOUCHÉ ET IDENTIFIÉ (CCQ 9.13.4).",
         "DÉTECTEURS DE FUMÉE ET DE CO RELIÉS ; POÊLE ET CHEMINÉE HOMOLOGUÉS, DÉGAGEMENTS DU FABRICANT.",
         "VENTILATION MÉCANIQUE : VRC SELON LA SECTION 9.32 ; EFFICACITÉ ÉNERGÉTIQUE : PARTIE 11.",
         "GARDE-CORPS 36\" MIN. (42\" SI LA CHUTE DÉPASSE 5'-11\") ; MAINS COURANTES 34\" À 38\".",
         "FENÊTRES DES CHAMBRES : OUVERTURE D'ÉVACUATION CONFORME (CCQ 9.9.10)."]
yn = y - 18 * K
T("NOTES GÉNÉRALES", X0, yn, 5.6 * K, "A-TITRES")
hb = 8 * K + len(NOTES) * 7.0 * K
bx0, bx1, by1 = X0, X0 + 252 * K, yn - 5 * K
msp.add_lwpolyline([(bx0 + 2 * K, by1 - hb - 2 * K), (bx1 + 2 * K, by1 - hb - 2 * K), (bx1 + 2 * K, by1 - 2 * K)], close=False,
                   dxfattribs={"layer": "A-CARTOUCHE", "lineweight": 70})                       # ombre portée
msp.add_lwpolyline([(bx0, by1), (bx1, by1), (bx1, by1 - hb), (bx0, by1 - hb)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})
for i, s in enumerate(NOTES):
    T(f"{i + 1}.", bx0 + 4 * K, by1 - 7 * K - 7.0 * K * i, 3.3 * K)
    T(s, bx0 + 13 * K, by1 - 7 * K - 7.0 * K * i, 3.3 * K)

# ---------------------------------------------------------------- hypothèses retenues
HYP = ["CONCEPTION D'APRÈS UNE SEULE PHOTOGRAPHIE : DIMENSIONS, PENTES (10:12, 5:12)",
       "ET AMÉNAGEMENT INTÉRIEUR SONT DES CHOIX DE CONCEPTION, PAS DES RELEVÉS.",
       "ORIENTATION SUPPOSÉE : PIGNON PRINCIPAL À L'OUEST, AILE ET TERRASSE AU SUD.",
       "FAÇADES SUD ET EST NON VISIBLES SUR LA PHOTO : OUVERTURES PROPOSÉES.",
       "TERRAIN EN PENTE VERS LE SUD, ESTIMÉ ; AUCUN CERTIFICAT DE LOCALISATION.",
       "MATÉRIAUX SELON LA PHOTO ; TOUTE ESTIMATION PARTIRA DE LA GAMME ÉCONOMIQUE.",
       "SOUS-SOL NON FINI ; FONDATION STANDARD, PIEUX SOUS LA TERRASSE ET LE PORCHE.",
       "AUCUN CALCUL DE STRUCTURE : PORTÉES, LINTEAUX ET FERMES À FAIRE VALIDER",
       "PAR UN INGÉNIEUR."]
xh = X0 + 275 * K
yh = ytop - h1 - 26 * K
T("HYPOTHÈSES RETENUES", xh, yh, 5.6 * K, "A-TITRES")
for i, s in enumerate(HYP):
    T(s, xh, yh - 11 * K - 6.2 * K * i, 3.3 * K)

# ---------------------------------------------------------------- plan clé (1/16" = 1'-0") : renvois des élévations et des coupes
g = 64.0 / 192.0
xk, yk = xh + 130, MARGE + 92
pk = Feuille(doc, ox=xk, oy=yk, g=g)
pk.poly([(X_RET, Y_P1), (X_RET, Y_RET0), (0, Y_RET0), (0, Y_P0), (X_A0, Y_P0), (X_A0, 0), (X_A1, 0), (X_A1, Y_P1)], "A-MURS-EXT")
pk.line((X_A0, Y_P0), (X_A1, Y_P0), "A-EXTERIEUR", linetype="TIRETS")
pk.rect(TERRASSE["x0"], TERRASSE["x1"], TERRASSE["y0"], TERRASSE["y1"], "A-EXTERIEUR", linetype="TIRETS")
pk.rect(PERRON["x0"], PERRON["x1"], PERRON["y0"], PERRON["y1"] + T_EXT, "A-EXTERIEUR", linetype="TIRETS")
pk.text("CORPS PRINCIPAL", L_PRINC / 2 + 24, Y_MID + 30, 3.0 * K, layer="A-TITRES")
pk.text("TOIT 10:12", L_PRINC / 2 + 24, Y_MID - 6, 2.6 * K)
pk.text("AILE 5:12", (X_A0 + X_A1) / 2, Y_P0 / 2, 3.0 * K, layer="A-TITRES")
pk.text("TERRASSE", X_A0 / 2, 60, 2.4 * K, rot=90)
pk.text("PORCHE", X_RET / 2, 428, 2.4 * K, rot=90)
for (nom, x) in AXES_X:
    pk.axe(x, Y_P1, x, Y_P1 + 100, nom, r=4.6 * K)
for (nom, y_) in AXES_Y:
    pk.axe(0 if y_ >= Y_P0 else X_A0, y_, -130, y_, nom, r=4.6 * K)
for (nom, ref, x, y_, d) in (("SUD", "A-202", 240, -215, 90), ("NORD", "A-202", 380, Y_P1 + 185, -90),
                             ("OUEST", "A-201", -270, 300, 0), ("EST", "A-201", L_PRINC + 210, 250, 180)):
    pk.marqueur_coupe(x, y_, "É", ref, d, r=6.5 * K)
    pk.text("FAÇADE " + nom, x, y_ - (34 if d != -90 else -34), 2.8 * K, layer="A-TITRES")
pk.coupe((150, -118), (150, Y_P1 + 118), "1", "A-301", 180) if False else None
pk.coupe((232, -118), (232, Y_P1 + 172), "1", "A-301", 180)
pk.coupe((-190, 396), (L_PRINC + 130, 396), "2", "A-302", 90)
T("PLAN CLÉ", xh, yk + (Y_P1 + 230) * g, 5.6 * K, "A-TITRES")
T("RENVOIS DES ÉLÉVATIONS (É) ET DES COUPES · ÉCH. : 1/16\" = 1'-0\"", xh, yk + (Y_P1 + 230) * g - 9 * K, 3.2 * K)

n_, fo_ = folio("A-000")
cadre(f, ["PAGE DE GARDE", "ET PERSPECTIVES"], n_, fo_, "SANS ÉCHELLE",
      blocs=[bloc_superficies([("REZ-DE-CHAUSSÉE :", f"{SUP_RDC:.0f} PI²"), ("ÉTAGE :", f"{SUP_ETAGE:.0f} PI²"), ("SOUS-SOL :", f"{SUP_SOUS_SOL:.0f} PI²"),
                               ("TERRASSE (EXCLUE) :", f"{SUP_TERRASSE:.0f} PI²")])])
json.dump(IMAGES, open(f"{OUT}/images_A-000.json", "w", encoding="utf-8"))
print("A-000 audit:", sauver(doc, f"{OUT}/A-000_perspectives.dxf"), len(msp))
