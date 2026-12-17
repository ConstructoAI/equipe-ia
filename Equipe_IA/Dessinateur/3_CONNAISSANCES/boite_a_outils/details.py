#!/usr/bin/env python3
"""A-302 — Détails : coupe de mur type (1/2" = 1'-0"), fermes de toit, solives du toit plat, escalier, notes générales."""
import math, sys
from feuille import *
from feuille import TA, NOIR, _T, _B
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
msp = doc.modelspace()
r = TOITS["P"]

# ====================================================================== COUPE DE MUR TYPE (mur sud, 1/2" = 1'-0")
G = 64.0 / 24.0
fm = Feuille(doc, ox=905.0, oy=MARGE + 70 + 74 * G, g=G)


def R(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


HI = 62.0                                    # limite intérieure dessinée (trait de coupure)
# --- sol, remblai, pierre concassée, drain
fm.line((-46, 0), (-0.6, 0), "C-SOL")
fm.motif(R(-46, -0.6, Z_SEMELLE_BAS - 6, 0), "C-REMBLAI", "EARTH", 28)
pierre = [(-26, Z_SEMELLE_BAS - 4), (-6, Z_SEMELLE_BAS - 4), (-6, Z_SEMELLE_HAUT), (-0.6, Z_SEMELLE_HAUT), (-0.6, -40), (-14, -40)]
fm.hatch(pierre, "E-REMPLISSAGE", (255, 255, 255)); fm.motif(pierre, "C-REMBLAI", "GRAVEL", 6); fm.poly(pierre, "C-COUPE")
msp.add_circle(fm.P(-13, Z_SEMELLE_BAS + 3), 2.0 * G, dxfattribs={"layer": "C-COUPE"})
msp.add_circle(fm.P(-13, Z_SEMELLE_BAS + 3), 1.6 * G, dxfattribs={"layer": "C-COUPE"})
# --- semelle, mur de fondation, membrane, isolant, dalle
fm.beton(R(-6, T_FOND + 6, Z_SEMELLE_BAS, Z_SEMELLE_HAUT), sc=0.7); fm.poly(R(-6, T_FOND + 6, Z_SEMELLE_BAS, Z_SEMELLE_HAUT), "C-COUPE")
fm.rect(T_FOND / 2 - 2.5, T_FOND / 2 + 2.5, Z_SEMELLE_HAUT, Z_SEMELLE_HAUT + 1.5, "C-COUPE")          # clé
fm.beton(R(0, T_FOND, Z_SEMELLE_HAUT, Z_FOND), sc=0.7); fm.poly(R(0, T_FOND, Z_SEMELLE_HAUT, Z_FOND), "C-COUPE")
for z in (Z_SEMELLE_BAS + 2.5, Z_SEMELLE_BAS + 2.5):
    for h_ in (-2, 4, 10):
        msp.add_circle(fm.P(h_, z), 0.35 * G, dxfattribs={"layer": "C-COUPE"})
fm.rect(-0.6, 0, Z_SEMELLE_HAUT, 0, "C-COUPE")                                               # membrane de drainage
fm.motif(R(T_FOND, T_FOND + 2, Z_DALLE, Z_FOND), "C-ISOLANT", "ANSI37", 10); fm.poly(R(T_FOND, T_FOND + 2, Z_DALLE, Z_FOND), "C-COUPE")
for z in range(int(Z_DALLE), int(Z_FOND), 16):
    fm.bois(T_FOND + 2, T_FOND + 4.5, z, z + 1.5)
fm.motif(R(T_FOND + 2, T_FOND + 4.5, Z_DALLE, Z_FOND), "C-ISOLANT", "INSUL", 5)
fm.rect(T_FOND + 4.5, T_FOND + 5, Z_DALLE, Z_FOND, "C-COUPE")
fm.beton(R(T_FOND, HI, Z_DALLE - 4, Z_DALLE), sc=0.7); fm.poly(R(T_FOND, HI, Z_DALLE - 4, Z_DALLE), "C-COUPE")
fm.line((T_FOND, Z_DALLE - 4.3), (HI, Z_DALLE - 4.3), "C-COUPE")
fm.motif(R(T_FOND + 6, HI, Z_SEMELLE_HAUT - 6, Z_DALLE - 4.3), "C-REMBLAI", "GRAVEL", 6)
fm.poly(R(T_FOND + 6, HI, Z_SEMELLE_HAUT - 6, Z_DALLE - 4.3), "C-VU")
# --- placage de pierre et solin
fm.motif(R(-T_PIERRE - 1, -0.6, 0, Z_PLANCHER - 1), "C-ISOLANT", "AR-SAND", 1.2); fm.poly(R(-T_PIERRE - 1, -0.6, 0, Z_PLANCHER - 1), "C-COUPE")
fm.poly([(-T_PIERRE - 2, Z_PLANCHER - 1), (0, Z_PLANCHER + 1.5), (0, Z_PLANCHER + 3)], "C-COUPE", close=False)
# --- lisse d'assise, solive de rive, poutrelle, sous-plancher
fm.bois(0, 5.5, Z_FOND, Z_FOND + 1.5)
fm.bois(0, 1.5, Z_FOND + 1.5, Z_FOND + 11)
fm.motif(R(1.5, 6, Z_FOND + 1.5, Z_FOND + 11), "C-ISOLANT", "AR-SAND", 0.8); fm.poly(R(1.5, 6, Z_FOND + 1.5, Z_FOND + 11), "C-COUPE")
fm.rect(1.5, HI, Z_FOND + 1.5, Z_FOND + 3.0, "C-BOIS"); fm.rect(1.5, HI, Z_FOND + 9.5, Z_FOND + 11, "C-BOIS")
fm.rect(1.5, HI, Z_FOND + 3.0, Z_FOND + 9.5, "C-VU")
fm.rect(0, HI, Z_PLANCHER - 1.0, Z_PLANCHER, "C-COUPE")
# --- mur M1 (revêtement, lame d'air, isolant rigide, OSB, montants + laine, pare-vapeur, gypse)
Z0, Z1 = Z_PLANCHER, Z_SABLIERE
fm.rect(-0.75, 0, Z0 - 2, Z1 + 2, "C-COUPE")                                                # revêtement
for z in range(int(Z0), int(Z1), 16):
    fm.rect(0, 0.75, z, z + 2.5, "C-BOIS")                                                    # fourrures 1"x3"
fm.motif(R(0.75, 1.75, Z0, Z1), "C-ISOLANT", "ANSI37", 8); fm.poly(R(0.75, 1.75, Z0, Z1), "C-COUPE")
fm.rect(1.75, 2.19, Z0, Z1, "C-COUPE")                                                       # OSB 7/16"
fm.motif(R(2.19, 7.69, Z0 + 1.5, Z1 - 3), "C-ISOLANT", "INSUL", 6); fm.poly(R(2.19, 7.69, Z0 + 1.5, Z1 - 3), "C-COUPE")
fm.line((7.75, Z0 + 1.5), (7.75, Z1 - 3), "C-COUPE", linetype="TIRETSFINS")                   # polyéthylène
fm.rect(7.75, 8.25, Z0, Z1 - 0.5, "C-COUPE")                                                 # gypse 1/2"
fm.bois(2.19, 7.69, Z0, Z0 + 1.5)                                                            # lisse
fm.bois(2.19, 7.69, Z1 - 3, Z1 - 1.5); fm.bois(2.19, 7.69, Z1 - 1.5, Z1)                      # double sablière
fm.line((8.25, Z0), (HI, Z0), "C-COUPE")
# traits de coupure du mur (hauteur raccourcie visuellement ? non : mur complet à l'échelle)
# --- ferme à talon surélevé, plafond, isolant soufflé, déflecteur, couverture, avant-toit
zt = lambda h: r["ze"] + (h + 12) * PENTE                                                   # dessus de couverture (h = 0 au parement)
zc = Z_SABLIERE + 3.5
fm.rect(0, HI, Z_SABLIERE, zc, "C-BOIS")                                                     # entrait
fm.rect(-0.5, HI, Z_SABLIERE - 1.25, Z_SABLIERE - 0.75, "C-COUPE")                            # fourrures + gypse du plafond
fm.rect(8.25, HI, Z_SABLIERE - 1.75, Z_SABLIERE - 1.25, "C-COUPE")
tch = lambda h: zt(h) - 1.0                                                                   # dessous du pontage
fm.poly([(-12, zt(-12)), (HI, zt(HI))], "C-SOL", close=False)                                 # bardeaux
fm.poly([(-12, tch(-12)), (HI, tch(HI))], "C-COUPE", close=False)                             # pontage OSB
fm.poly([(-12, tch(-12) - 4.2), (HI, tch(HI) - 4.2)], "C-BOIS", close=False)                  # membrure supérieure 2"x4"
fm.line((-12, tch(-12)), (-12, tch(-12) - 7), "C-BOIS"); fm.line((-13, tch(-12) + 0.5), (-13, tch(-12) - 7.5), "C-COUPE")   # bordure
fm.rect(-12, 0, Z_SABLIERE - 4, Z_SABLIERE - 3.4, "C-COUPE")                                  # soffite perforé
fm.line((0, zc), (0, tch(0) - 4.2), "C-BOIS"); fm.line((3.5, zc), (3.5, tch(3.5) - 4.2), "C-BOIS")   # talon
fm.line((5.5, tch(5.5) - 7.5), (HI, tch(HI) - 7.5), "C-COUPE")                               # déflecteur (3" d'aération)
fm.motif([(5.5, zc), (HI, zc), (HI, min(zc + 16, tch(HI) - 7.5)), (12, zc + 16) if tch(12) - 7.5 > zc + 16 else (12, tch(12) - 7.5),
          (5.5, tch(5.5) - 7.5)], "C-ISOLANT", "INSUL", 7)
fm.poly([(5.5, zc), (HI, zc), (HI, zc + 16)], "C-VU", close=False)
# trait de coupure intérieur
for (a, b) in (((HI, Z_DALLE - 8), (HI, Z_PLANCHER + 6)), ((HI, Z_SABLIERE - 6), (HI, zt(HI) + 4))):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    fm.poly([a, (m[0], m[1] - 3), (m[0] + 2, m[1] - 1), (m[0] - 2, m[1] + 1), (m[0], m[1] + 3), b], "C-VU", close=False)
fm.pente(30, zt(30) + 12, 10, 12, 1)
# --- renvois (notes de composition)
RV = [
    ((20, zt(20)), -205, zt(20) + 26, ["TOITURE T1 :", "BARDEAUX D'ASPHALTE (TÔLE EN OPTION)", "MEMBRANE AUTOCOLLANTE AUX AVANT-TOITS",
                                         "SOUS-COUCHE SYNTHÉTIQUE", "OSB 7/16\"", "FERMES PRÉFAB. @ 24\" C/C"], "g"),
    ((40, zc + 8), 72, zc + 46, ["PLAFOND G1 :", "LAINE SOUFFLÉE RSI 8,81 (R-50)", "DÉFLECTEUR : 3\" D'AÉRATION MIN.",
                                  "ENTRAIT DE FERME", "POLYÉTHYLÈNE 6 MIL", "FOURRURES 1\"X3\" @ 16\" C/C", "GYPSE 1/2\""], "d"),
    ((-6, Z_SABLIERE - 3.7), -205, Z_SABLIERE - 18, ["SOFFITE PERFORÉ SUR MOULURE EN J"], "g"),
    ((5, Z_SABLIERE - 1.5), 72, Z_SABLIERE - 18, ["DOUBLE SABLIÈRE 2\"X6\""], "d"),
    ((1.2, 110), -205, 120, ["MUR EXTÉRIEUR M1 :", "REVÊTEMENT VERTICAL D'ASPECT BOIS", "FOURRURES 1\"X3\" @ 16\" C/C (LAME D'AIR)",
                             "PARE-INTEMPÉRIES", "ISOLANT RIGIDE 1\" (RSI 0,88)", "OSB 7/16\"", "MONTANTS 2\"X6\" @ 16\" C/C",
                             "LAINE RSI 4,23 (R-24)", "POLYÉTHYLÈNE 6 MIL", "GYPSE 1/2\""], "g"),
    ((30, Z_PLANCHER - 0.5), 72, Z_PLANCHER + 30, ["PLANCHER P1 :", "REVÊTEMENT DE SOL (FINITION)", "CONTREPLAQUÉ 3/4\" EMBOUVETÉ,",
                                                    "COLLÉ ET VISSÉ", "POUTRELLES EN I 9-1/2\" @ 16\" C/C"], "d"),
    ((3, Z_FOND + 6), 72, Z_FOND - 2, ["SOLIVE DE RIVE ET URÉTHANE GICLÉ", "LISSE D'ASSISE 2\"X6\" + COUPE-FROID"], "d"),
    ((-1.5, 28), -205, 46, ["PLACAGE DE PIERRE MANUFACTURÉE", "SOLIN AU-DESSUS"], "g"),
    ((-46, 0), -205, 8, ["LIGNE DE SOL"], "g"),
    ((4, -20), -205, -12, ["MUR DE FONDATION F1 :", "BÉTON 25 MPA 8\"", "MEMBRANE DE DRAINAGE EXTÉRIEURE"], "g"),
    ((T_FOND + 2, -20), 72, -14, ["ISOLANT RIGIDE 2\" + OSSATURE 2\"X3\"", "ET LAINE (RSI 2,99 MIN.)"], "d"),
    ((30, Z_DALLE - 2), 72, Z_DALLE + 16, ["DALLE D1 :", "BÉTON 25 MPA 4\"", "POLYÉTHYLÈNE 6 MIL", "PIERRE CONCASSÉE 0-3/4\" 6\""], "d"),
    ((-13, Z_SEMELLE_BAS + 3), -205, Z_SEMELLE_BAS - 10, ["DRAIN FRANÇAIS 4\" PERFORÉ AVEC FILTRE", "12\" DE PIERRE NETTE 3/4\""], "g"),
    ((6, Z_SEMELLE_BAS + 2.5), 72, Z_SEMELLE_BAS - 12, ["SEMELLE 20\"X8\", (2) BARRES 10M"], "d"),
]
for cible, xt, zt_, lignes, cote in RV:
    fm.renvoi(cible, -52 if cote == "g" else 70, zt_, lignes, h=3.2 * K, cote=cote, pile="classique")
fm.cote(-6, T_FOND + 6, Z_SEMELLE_BAS - 22, att=Z_SEMELLE_BAS)
fm.cote(Z_SEMELLE_BAS, Z_SEMELLE_HAUT, -36, vertical=True, att=-6)
fm.cote(Z_SEMELLE_HAUT, 0, -36, vertical=True, att=-6)
fm.cote(0, Z_FOND, -36, vertical=True, att=-1)
fm.titre_vue("COUPE DE MUR TYPE", "ÉCH. : 1/2\" = 1'-0\"", 660.0, H - MARGE - 30 * K)

# ====================================================================== FERMES DE TOIT ET SOLIVES (1/8" = 1'-0")
g8 = 64.0 / 96.0
ff = Feuille(doc, ox=70.0, oy=820.0, g=g8)
y0, y1 = -12.0, PROF + 12.0
talon = 11.0
ze_ = Z_SABLIERE + talon
pts = [(y0, ze_ - 12 * PENTE), (PROF / 2, ze_ + PROF / 2 * PENTE), (y1, ze_ - 12 * PENTE)]
ff.poly([(0, Z_SABLIERE), (0, ze_)] + [(PROF / 2, ze_ + PROF / 2 * PENTE), (PROF, ze_), (PROF, Z_SABLIERE)], "C-COUPE")
ff.line((y0, ze_ - 12 * PENTE), (0, ze_), "C-COUPE"); ff.line((PROF, ze_), (y1, ze_ - 12 * PENTE), "C-COUPE")
for (a, b) in (((PROF / 4, Z_SABLIERE), (PROF / 2, ze_ + PROF / 2 * PENTE)), ((3 * PROF / 4, Z_SABLIERE), (PROF / 2, ze_ + PROF / 2 * PENTE)),
               ((PROF / 4, Z_SABLIERE), (PROF / 8, ze_ + PROF / 8 * PENTE)), ((3 * PROF / 4, Z_SABLIERE), (7 * PROF / 8, ze_ + PROF / 8 * PENTE))):
    ff.line(a, b, "C-VU")
for x in (0, PROF):
    fleche(ff, (x, Z_SABLIERE - 26), (x, Z_SABLIERE - 2), "C-COMPOSITIONS")
ff.cote(0, PROF, Z_SABLIERE - 40, att=Z_SABLIERE - 6, txt="26'-0\" (PORTÉE)")
ff.cote(y0, y1, Z_SABLIERE - 72, att=Z_SABLIERE - 6, txt="28'-0\" HORS TOUT")
ff.cote(Z_SABLIERE, ze_, PROF + 50, vertical=True, att=PROF, txt="TALON 11\"")

ff.pente(PROF / 2 + 30, ze_ + (PROF / 2 - 30) * PENTE + 18, 10, 12, 1)
ff.titre_vue("FERMES DE TOIT TYPE A", "PORTÉE 26'-0\" · PENTE 10:12 · TALON 11\" · DÉBORDS 12\" · @ 24\" C/C SELON LE FABRICANT",
             ff.P(y0, 0)[0], ff.P(0, Z_SABLIERE - 120)[1])

fs = Feuille(doc, ox=70.0, oy=712.0, g=1.0)
L_s = X_ABRI1 + 12 - X_ANN0
fs.rect(0, L_s, 0, 9.25, "C-COUPE")
fs.line((0, 9.25 + 2.5), (L_s, 9.25 + 2.5 - L_s / 48), "C-COUPE")
for (x, lab) in ((0, "MUR E-PRINC"), (L_ANNEXE - T_EXT / 2 + 0.0, "MUR EST ANNEXE"), (X_ABRI1 - 3 - X_ANN0, "POUTRE LVL / POTEAUX")):
    fleche(fs, (x, -22), (x, -2), "C-COMPOSITIONS")
    fs.text(lab, x, -28 - (8 if lab.startswith("MUR EST") else 0), 2.8 * K)
fs.chaine([0, L_ANNEXE - T_EXT / 2, X_ABRI1 - 3 - X_ANN0, L_s], 36, att=12)          # portées aux appuis réels, débord
fs.titre_vue("SOLIVES DE TOIT PLAT 2\"X10\" @ 16\" C/C", "ANNEXE ET ABRI · PENTE 1/4\" : 12\" VERS LE NORD (ISOLANT EN PENTE)",
             fs.P(0, 0)[0] + 290, fs.P(0, 0)[1] + 6)

# ====================================================================== ESCALIER DU SOUS-SOL (1/4" = 1'-0")
g4 = 64.0 / 48.0
fe = Feuille(doc, ox=90.0, oy=150.0, g=g4)
hcm, gir = (Z_PLANCHER - Z_DALLE) / 14, 9.25
pal = ESC_SS["palier"]["y1"] - ESC_SS["palier"]["y0"]            # profondeur du palier (développé)
Ht = Z_PLANCHER - Z_DALLE
# développé de l'escalier en U : volée 2 (du sous-sol au palier), palier, volée 1 (du palier au RDC)
pts, x, z = [(-20, 0), (0, 0)], 0.0, 0.0
for k in range(7):                                               # volée 2 : 7 contremarches, 6 girons
    z += hcm; pts.append((x, z))
    if k < 6:
        x += gir; pts.append((x, z))
x_pal0 = x; x += pal; pts.append((x, z)); x_pal1 = x
for k in range(7):                                               # volée 1
    z += hcm; pts.append((x, z))
    if k < 6:
        x += gir; pts.append((x, z))
pts.append((x + 30, z))
fe.poly(pts, "C-COUPE", close=False)
fe.poly([(4, 0), (x_pal0 - 2, 7 * hcm - 9)], "C-BOIS", close=False)                 # limons (schématiques)
fe.poly([(x_pal1 + 4, 7 * hcm), (x - 2, Ht - 9)], "C-BOIS", close=False)
fe.rect(x_pal0, x_pal1, 7 * hcm - 9.25, 7 * hcm, "C-BOIS")                            # plateforme du palier
for (xa, za, xb, zb) in ((0, 34, x_pal0, 34 + 6 * hcm), (x_pal1, 34 + 7 * hcm, x, 34 + Ht - hcm)):
    fe.line((xa, za), (xb, zb), "C-VU", linetype="TIRETS")
fe.text("MAIN COURANTE 34\" À 38\"", x_pal0 / 2, 34 + 3 * hcm + 12, 2.6 * K, rot=math.degrees(math.atan2(hcm, gir)))
fe.chaine([0, x_pal0, x_pal1, x - 0.0], -14, att=0)
fe.cote(0, Ht, x + 50, vertical=True, att=x + 30)
fe.cote(0, 7 * hcm, -40, vertical=True, att=-20)
fe.text("PALIER", (x_pal0 + x_pal1) / 2, 7 * hcm + 8, 2.8 * K)
fe.text("ESCALIER EN U, DÉVELOPPÉ : 2 VOLÉES DE 7 C.M. À 7-7/16\" · GIRONS 9-1/4\"", x / 2, -34, 3.2 * K)
fe.text("PALIER " + fmt(pal) + " · LARGEUR 3'-3 3/4\" · ÉCHAPPÉE 6'-5\" MIN. (CCQ 9.8.2)", x / 2, -44, 3.0 * K)
fe.text("MURS DE CAGE AU SOUS-SOL ; MURETS DE 36\" AU RDC", x / 2, -54, 3.0 * K)
fe.titre_vue("ESCALIER DU SOUS-SOL (EN U)", "ÉCH. : 1/4\" = 1'-0\"", fe.P(0, 0)[0], MARGE + 34 * K)

# ====================================================================== TABLEAU DES NIVEAUX (depuis le sol fini et le plancher)
NIVX = [("DESSOUS DE LA SEMELLE", Z_SEMELLE_BAS, "CHOIX : HORS GEL (6'-2\" SOUS LE SOL)"),
        ("DESSUS DE LA SEMELLE", Z_SEMELLE_HAUT, "SEMELLE 20\"X8\""),
        ("DESSUS DE LA DALLE DU SOUS-SOL", Z_DALLE, "DALLE 4\" SUR SEMELLE (CALCULÉ)"),
        ("SOL FINI (TERRAIN SUPPOSÉ PLAT)", 0.0, "ORIGINE DES NIVEAUX"),
        ("DESSUS DES MURS DE FONDATION", Z_FOND, "CHOIX : 2'-6\" HORS SOL"),
        ("DESSUS DU PERRON", Z_PERRON, "UNE CONTREMARCHE SOUS LE SEUIL"),
        ("DESSUS DE LA TERRASSE", Z_TERRASSE, "CHOIX DE CONCEPTION"),
        ("DESSUS DU PLANCHER DU RDC", Z_PLANCHER, "FONDATION + LISSE + POUTRELLES (CALCULÉ)"),
        ("DESSUS DE LA SABLIÈRE DE L'ANNEXE", Z_SAB_ANNEXE, "MURS DE 8'-1\""),
        ("DESSUS DU TOIT PLAT", Z_TOIT_PLAT, "SOLIVES 2\"X10\" + ISOLANT EN PENTE"),
        ("DESSUS DE LA SABLIÈRE PRINCIPALE", Z_SABLIERE, "MURS DE 10'-1\""),
        ("FAÎTAGE", TOITS["P"]["zr"], "CALCULÉ : PENTE 10:12, TALON 11\""),
        ("SOMMET DU CAISSON DE CHEMINÉE", CHEMINEE["ztop"], "CHAPEAU EN SUS ; SELON LE FABRICANT")]
x0n, y1n = 40.0, 616.0
cols_n = [("NIVEAU", 168.0), ("/ SOL FINI", 60.0), ("/ PLANCHER", 60.0), ("ORIGINE DE LA VALEUR", 192.0)]
_T(msp, "TABLEAU DES NIVEAUX", x0n, y1n + 9 * K, 5.6 * K, layer="A-TITRES")
rg = 8.2 * K
yy = y1n
for j, row in enumerate([tuple(c for c, _ in cols_n)] + [(n_, fmt_z(z_), fmt_z(z_ - Z_PLANCHER), o_) for (n_, z_, o_) in NIVX]):
    xx = x0n
    for (val, (_, w)) in zip(row, cols_n):
        _T(msp, val, xx + 2.5 * K, yy - rg / 2 - 1.5 * K, (3.1 if j == 0 else 3.4) * K, layer="A-TITRES" if j == 0 else "A-TEXTE")
        xx += w
    yy -= rg
    msp.add_line((x0n, yy), (x0n + sum(w for _, w in cols_n), yy), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
xx = x0n
for (_, w) in cols_n + [("", 0)]:
    msp.add_line((xx, y1n), (xx, yy), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    xx += w
msp.add_lwpolyline([(x0n, y1n), (x0n + sum(w for _, w in cols_n), y1n), (x0n + sum(w for _, w in cols_n), yy), (x0n, yy)], close=True,
                   dxfattribs={"layer": "A-CARTOUCHE"})

cadre(Feuille(doc), ["DÉTAILS DE CONSTRUCTION"], "8", "A-302 · 8 DE 9", "INDIQUÉE",
      blocs=[bloc_notes(["VALEURS ISOLANTES INDICATIVES À", "VALIDER SELON LA PARTIE 11 DU CCQ",
                         "ET LA ZONE CLIMATIQUE DU TERRAIN.", "", "AUCUN CALCUL DE STRUCTURE :", "SECTIONS, PORTÉES ET ANCRAGES À",
                         "CONFIRMER PAR UN INGÉNIEUR OU", "SELON LES TABLEAUX DU CCQ."], titre="NOTES :", h=3.5 * K)])
print("A-302 audit:", sauver(doc, f"{OUT}/A-302_details.dxf"), len(msp))
