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
T("CHALET CONTEMPORAIN", X0, H - MARGE - 24 * K, 13 * K, "A-TITRES")
T("RÉSIDENCE UNIFAMILIALE NEUVE (PLAIN-PIED SUR SOUS-SOL, ANNEXE ET ABRI À BOIS)", X0, H - MARGE - 36 * K, 5.0 * K)
T("123 RUE DES ÉRABLES, VILLE-EXEMPLE (QC) · CLIENTS : MARIE TREMBLAY ET JEAN GAGNON (DONNÉES FICTIVES)", X0, H - MARGE - 45 * K, 4.0 * K)
T("JEU DE PLANS DE CONCEPTION SCHÉMATIQUE — DOCUMENT DE TRAVAIL, À VALIDER ET À SCELLER PAR UN PROFESSIONNEL. AUCUN SCEAU.",
  X0, H - MARGE - 54 * K, 3.6 * K, "A-TITRES")

# ---------------------------------------------------------------- perspectives
ytop = H - MARGE - 66 * K
_w, _h = Image.open(f"{OUT}/persp_so_c.png").size
h1 = image(f"{OUT}/persp_so_c.png", X0, ytop - 600 * _h / _w, 600)
T("PERSPECTIVE SUD-OUEST (FAÇADE ET TERRASSE)", X0, ytop - h1 - 9 * K, 4.0 * K)
x2 = X0 + 600 + 22
l2 = DX1 - 20 * K - x2
_w, _h = Image.open(f"{OUT}/persp_ne_c.png").size
h2 = image(f"{OUT}/persp_ne_c.png", x2, ytop - l2 * _h / _w, l2)
T("PERSPECTIVE NORD-EST (ARRIÈRE, ANNEXE ET ABRI)", x2, ytop - h2 - 9 * K, 4.0 * K)
T("ILLUSTRATIONS TIRÉES DE LA MAQUETTE 3D SCHÉMATIQUE : TEINTES ET TEXTURES INDICATIVES.", x2, ytop - h2 - 17 * K, 3.2 * K)

# ---------------------------------------------------------------- index des feuilles (avec échelles)
ECH = {"A-000": "SANS ÉCHELLE", "A-101": "3/16\" = 1'-0\"", "A-102": "3/16\" = 1'-0\"", "A-103": "3/16\" = 1'-0\"",
       "A-201": "3/16\" = 1'-0\"", "A-202": "3/16\" = 1'-0\"", "A-301": "3/16\" = 1'-0\"", "A-302": "INDIQUÉE", "A-401": "SANS ÉCHELLE"}
yi = ytop - h1 - 34 * K
T("INDEX DES FEUILLES", X0, yi, 5.6 * K, "A-TITRES")
cols = [("FEUILLE", 30 * K), ("TITRE", 112 * K), ("ÉCHELLE", 42 * K)]
y = yi - 6 * K
R = 8.0 * K
larg = sum(w for _, w in cols)
rows = [tuple(n for n, _ in cols)] + [(c, t, ECH[c]) for (_n, c, t) in INDEX_FEUILLES]
for j, row in enumerate(rows):
    xx = X0
    for (val, (_, w)) in zip(row, cols):
        T(val, xx + 2.2 * K, y - R / 2, (3.2 if j == 0 else 3.6) * K, "A-TITRES" if j == 0 else "A-TEXTE", TA.MIDDLE_LEFT)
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
         "CAPACITÉ PORTANTE DU SOL À CONFIRMER ; SEMELLES À L'ABRI DU GEL.",
         "RADON : TUYAU DE DÉPRESSURISATION SOUS LA DALLE, BOUCHÉ ET IDENTIFIÉ (CCQ 9.13.4).",
         "DÉTECTEURS DE FUMÉE ET DE CO RELIÉS ; POÊLE ET CHEMINÉE HOMOLOGUÉS, DÉGAGEMENTS DU FABRICANT.",
         "VENTILATION MÉCANIQUE : VRC SELON LA SECTION 9.32 ; EFFICACITÉ ÉNERGÉTIQUE : PARTIE 11.",
         "GARDE-CORPS 36\" MIN. (42\" SI LA CHUTE DÉPASSE 5'-11\") ; MAINS COURANTES 34\" À 38\".",
         "FENÊTRES DES CHAMBRES : OUVERTURE D'ÉVACUATION CONFORME (CCQ 9.9.10)."]
yn = y - 22 * K
T("NOTES GÉNÉRALES", X0, yn, 5.6 * K, "A-TITRES")
hb = 10 * K + len(NOTES) * 7.6 * K
bx0, bx1, by1 = X0, X0 + 252 * K, yn - 6 * K
msp.add_lwpolyline([(bx0 + 2 * K, by1 - hb - 2 * K), (bx1 + 2 * K, by1 - hb - 2 * K), (bx1 + 2 * K, by1 - 2 * K)], close=False,
                   dxfattribs={"layer": "A-CARTOUCHE", "lineweight": 70})                       # ombre portée
msp.add_lwpolyline([(bx0, by1), (bx1, by1), (bx1, by1 - hb), (bx0, by1 - hb)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})
for i, s in enumerate(NOTES):
    T(f"{i + 1}.", bx0 + 4 * K, by1 - 8 * K - 7.6 * K * i, 3.5 * K)
    T(s, bx0 + 13 * K, by1 - 8 * K - 7.6 * K * i, 3.5 * K)

# ---------------------------------------------------------------- hypothèses retenues
HYP = ["CONCEPTION D'APRÈS UNE PHOTOGRAPHIE : DIMENSIONS, PENTE 10:12 (ESTIMÉE)",
       "ET AMÉNAGEMENT SONT DES CHOIX DE CONCEPTION.",
       "TERRAIN SUPPOSÉ PLAT ; AUCUN CERTIFICAT DE LOCALISATION FOURNI.",
       "NORD CONVENTIONNEL : FAÇADE PRINCIPALE AU SUD.",
       "GAMME ÉCONOMIQUE : BARDEAUX D'ASPHALTE, FIBRE DE BOIS, PVC, VINYLE.",
       "SOUS-SOL NON FINI ; ABRI À BOIS OUVERT ET NON CHAUFFÉ.",
       "AUCUN CALCUL DE STRUCTURE : PORTÉES, LINTEAUX ET AUVENT À FAIRE",
       "VALIDER PAR UN INGÉNIEUR."]
xh = X0 + 275 * K
yh = ytop - h1 - 34 * K
T("HYPOTHÈSES RETENUES", xh, yh, 5.6 * K, "A-TITRES")
for i, s in enumerate(HYP):
    T(s, xh, yh - 12 * K - 6.6 * K * i, 3.5 * K)

# ---------------------------------------------------------------- plan clé (1/16" = 1'-0") : renvois des élévations et des coupes
g = 64.0 / 192.0
xk, yk = xh + 120, MARGE + 150
pk = Feuille(doc, ox=xk, oy=yk, g=g)
pk.rect(0, L_PRINC, 0, PROF, "A-MURS-EXT"); pk.rect(L_PRINC, X_ANN1, 0, PROF, "A-MURS-EXT")
pk.rect(X_ANN1, X_ABRI1, 0, PROF, "A-EXTERIEUR", linetype="TIRETS")
pk.rect(TERRASSE["x0"], 0, TERRASSE["y0"], TERRASSE["y1"], "A-EXTERIEUR", linetype="TIRETS")
pk.rect(PERRON["x0"], PERRON["x1"], PERRON["y0"], 0, "A-EXTERIEUR", linetype="TIRETS")
pk.text("CORPS PRINCIPAL", L_PRINC / 2, PROF / 2 + 10, 3.2 * K, layer="A-TITRES")
pk.text("TOIT 10:12", L_PRINC / 2, PROF / 2 - 14, 2.8 * K)
pk.text("ANNEXE", (L_PRINC + X_ANN1) / 2, PROF / 2, 3.0 * K, layer="A-TITRES")
pk.text("ABRI", (X_ANN1 + X_ABRI1) / 2, PROF / 2, 2.6 * K, rot=90)
pk.text("TERRASSE", -72, PROF / 2, 2.6 * K, rot=90)
for (nom, x) in AXES_X:
    pk.axe(x, PROF, x, PROF + 140, nom, r=4.6 * K)
for (nom, y) in AXES_Y:
    pk.axe(TERRASSE["x0"], y, -330, y, nom, r=4.6 * K)
# renvois d'élévation : flèche vers la façade, feuille au-dessous du nom
for (nom, ref, x, y, d) in (("SUD", "A-201", 300, -260, 90), ("NORD", "A-201", 300, PROF + 260, -90),
                            ("OUEST", "A-202", -420, PROF / 2 + 60, 0), ("EST", "A-202", X_ABRI1 + 200, PROF / 2, 180)):
    pk.marqueur_coupe(x, y, "É", ref, d, r=6.5 * K)
    pk.text("FAÇADE " + nom, x, y - (34 if d != -90 else -34), 3.0 * K, layer="A-TITRES")
pk.coupe((240, -150), (240, PROF + 150), "1", "A-301", 180)
pk.coupe((-260, 96), (X_ABRI1 + 120, 96), "2", "A-301", 90)
T("PLAN CLÉ", xh, yk + (PROF + 230) * g, 5.6 * K, "A-TITRES")
T("RENVOIS DES ÉLÉVATIONS (É) ET DES COUPES · ÉCH. : 1/16\" = 1'-0\"", xh, yk + (PROF + 230) * g - 9 * K, 3.2 * K)

cadre(f, ["PAGE DE GARDE", "ET PERSPECTIVES"], "1", "A-000 · 1 DE 9", "SANS ÉCHELLE",
      blocs=[bloc_superficies([("REZ-DE-CHAUSSÉE :", f"{SUP_RDC:.0f} PI²"), ("SOUS-SOL :", f"{SUP_SOUS_SOL:.0f} PI²"),
                               ("ABRI (NON CHAUFFÉ) :", f"{SUP_ABRI:.0f} PI²"), ("TERRASSE (EXCLUE) :", "264 PI²")])])
json.dump(IMAGES, open(f"{OUT}/images_A-000.json", "w"))
print("A-000 audit:", sauver(doc, f"{OUT}/A-000_perspectives.dxf"), len(msp))
