#!/usr/bin/env python3
"""A-303 — Détails : coupe de mur type (1/2" = 1'-0"), fermes à ciseaux, escalier développé, coupe sur la terrasse, niveaux."""
import math, sys
from feuille import *
from feuille import TA, NOIR, _T, _B
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
msp = doc.modelspace()
r = TOITS["P"]
E_PL = 12.625


def R(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ====================================================================== COUPE DE MUR TYPE (mur nord, sol à ±0, 1/2" = 1'-0")
G = 64.0 / 24.0
ZB = Z_SEMELLE_BAS
fm = Feuille(doc, ox=905.0, oy=MARGE + 58 + (-ZB) * G, g=G)
HI = 58.0                                    # limite intérieure dessinée (trait de coupure)
# --- sol, remblai, pierre, drain
fm.line((-46, 0), (-0.6, 0), "C-SOL")
fm.motif(R(-46, -0.6, ZB - 6, 0), "C-REMBLAI", "EARTH", 28)
pierre = [(-26, ZB - 4), (-6, ZB - 4), (-6, Z_SEMELLE_HAUT), (-0.6, Z_SEMELLE_HAUT), (-0.6, -68), (-14, -68)]
fm.hatch(pierre, "E-REMPLISSAGE", (255, 255, 255)); fm.motif(pierre, "C-REMBLAI", "GRAVEL", 6); fm.poly(pierre, "C-COUPE")
msp.add_circle(fm.P(-13, ZB + 3), 2.0 * G, dxfattribs={"layer": "C-COUPE"})
msp.add_circle(fm.P(-13, ZB + 3), 1.6 * G, dxfattribs={"layer": "C-COUPE"})
# --- semelle, mur de fondation, membrane, isolant, dalle
fm.beton(R(-6, T_FOND + 6, ZB, Z_SEMELLE_HAUT), sc=0.7); fm.poly(R(-6, T_FOND + 6, ZB, Z_SEMELLE_HAUT), "C-COUPE")
fm.rect(T_FOND / 2 - 2.5, T_FOND / 2 + 2.5, Z_SEMELLE_HAUT, Z_SEMELLE_HAUT + 1.5, "C-COUPE")          # clé
fm.beton(R(0, T_FOND, Z_SEMELLE_HAUT, Z_FOND), sc=0.7); fm.poly(R(0, T_FOND, Z_SEMELLE_HAUT, Z_FOND), "C-COUPE")
for h_ in (-2, 4, 10):
    msp.add_circle(fm.P(h_, ZB + 2.5), 0.35 * G, dxfattribs={"layer": "C-COUPE"})
fm.rect(-0.6, 0, Z_SEMELLE_HAUT, 0, "C-COUPE")                                               # membrane de drainage
fm.motif(R(T_FOND, T_FOND + 2, Z_DALLE, Z_FOND), "C-ISOLANT", "ANSI37", 10); fm.poly(R(T_FOND, T_FOND + 2, Z_DALLE, Z_FOND), "C-COUPE")
for z in range(int(Z_DALLE), int(Z_FOND), 16):
    fm.bois(T_FOND + 2, T_FOND + 4.5, z, z + 1.5)
fm.motif(R(T_FOND + 2, T_FOND + 4.5, Z_DALLE, Z_FOND), "C-ISOLANT", "INSUL", 5)
fm.rect(T_FOND + 4.5, T_FOND + 5, Z_DALLE, Z_FOND, "C-COUPE")
fm.beton(R(T_FOND, HI, Z_DALLE - 4, Z_DALLE), sc=0.7); fm.poly(R(T_FOND, HI, Z_DALLE - 4, Z_DALLE), "C-COUPE")
fm.line((T_FOND, Z_DALLE - 4.3), (HI, Z_DALLE - 4.3), "C-COUPE")
fm.motif(R(T_FOND + 6, HI, Z_DALLE - 10, Z_DALLE - 4.3), "C-REMBLAI", "GRAVEL", 6)
fm.poly(R(T_FOND + 6, HI, Z_DALLE - 10, Z_DALLE - 4.3), "C-VU")
# --- lisse d'assise, solive de rive, poutrelle, sous-plancher du RDC
fm.bois(0, 5.5, Z_FOND, Z_FOND + 1.5)
fm.bois(0, 1.5, Z_FOND + 1.5, Z_FOND + 13.375)
fm.motif(R(1.5, 6, Z_FOND + 1.5, Z_FOND + 13.375), "C-ISOLANT", "AR-SAND", 0.8); fm.poly(R(1.5, 6, Z_FOND + 1.5, Z_FOND + 13.375), "C-COUPE")
fm.rect(1.5, HI, Z_FOND + 1.5, Z_FOND + 3.0, "C-BOIS"); fm.rect(1.5, HI, Z_FOND + 11.875, Z_FOND + 13.375, "C-BOIS")
fm.rect(1.5, HI, Z_FOND + 3.0, Z_FOND + 11.875, "C-VU")
fm.rect(0, HI, Z_PLANCHER - 0.75, Z_PLANCHER, "C-COUPE")


def mur_m(Z0, Z1, double=True):
    """Mur M2 (panneaux d'acier, lame d'air, isolant rigide, OSB, montants + laine, pare-vapeur, gypse)."""
    fm.rect(-0.75, 0, Z0 - 1, Z1 + 1, "C-COUPE")                                               # parement
    for z in range(int(Z0), int(Z1), 16):
        fm.rect(0, 0.75, z, z + 2.5, "C-BOIS")                                                   # fourrures 1"x3"
    fm.motif(R(0.75, 1.75, Z0, Z1), "C-ISOLANT", "ANSI37", 8); fm.poly(R(0.75, 1.75, Z0, Z1), "C-COUPE")
    fm.rect(1.75, 2.19, Z0, Z1, "C-COUPE")                                                      # OSB 7/16"
    fm.motif(R(2.19, 7.69, Z0 + 1.5, Z1 - 3), "C-ISOLANT", "INSUL", 6); fm.poly(R(2.19, 7.69, Z0 + 1.5, Z1 - 3), "C-COUPE")
    fm.line((7.75, Z0 + 1.5), (7.75, Z1 - 3), "C-COUPE", linetype="TIRETSFINS")                  # polyéthylène
    fm.rect(7.75, 8.25, Z0, Z1 - 0.5, "C-COUPE")                                                # gypse 1/2"
    fm.bois(2.19, 7.69, Z0, Z0 + 1.5)                                                           # lisse
    fm.bois(2.19, 7.69, Z1 - 3, Z1 - 1.5); fm.bois(2.19, 7.69, Z1 - 1.5, Z1)                     # double sablière


# --- mur du RDC, plancher de l'étage, mur nain
mur_m(Z_PLANCHER, Z_E2 - E_PL - 1.5)
fm.line((8.25, Z_PLANCHER), (HI, Z_PLANCHER), "C-COUPE")
ze2b = Z_E2 - E_PL
fm.bois(2.19, 3.69, ze2b - 1.5 + 1.5, Z_E2 - 0.75)                                            # solive de rive
fm.rect(3.69, HI, ze2b, ze2b + 1.5, "C-BOIS"); fm.rect(3.69, HI, Z_E2 - 2.25, Z_E2 - 0.75, "C-BOIS")
fm.rect(3.69, HI, ze2b + 1.5, Z_E2 - 2.25, "C-VU")
fm.motif(R(3.69, 7.69, ze2b, Z_E2 - 0.75), "C-ISOLANT", "AR-SAND", 0.8)
fm.rect(2.19, HI, Z_E2 - 0.75, Z_E2, "C-COUPE")
fm.rect(8.25, HI, ze2b - 1.0, ze2b - 0.5, "C-COUPE")                                           # plafond du RDC
mur_m(Z_E2, Z_SABLIERE)
fm.line((8.25, Z_E2), (HI, Z_E2), "C-COUPE")
# --- ferme à ciseaux à talon : plafond 5:12, laine soufflée, déflecteur, couverture 10:12, avant-toit
zt = lambda h: r["zr"] - (Y_P1 - h - r["yr"]) * PENTE if False else Z_SABLIERE + TALON + 1.0 + h * PENTE     # dessus de couverture (h = 0 au parement)
tch = lambda h: zt(h) - 1.0
zp = lambda h: Z_SABLIERE + max(0.0, h - T_EXT) * 5.0 / 12.0                                  # plafond en pente
HT = 40.0                                                                                      # limite haute dessinée
fm.poly([(-DEB, zt(-DEB)), (HT, zt(HT))], "C-SOL", close=False)                                # couverture
fm.poly([(-DEB, tch(-DEB)), (HT, tch(HT))], "C-COUPE", close=False)                            # pontage OSB
fm.poly([(-DEB, tch(-DEB) - 3.5), (HT, tch(HT) - 3.5)], "C-BOIS", close=False)                 # membrure supérieure 2"x4"
fm.line((-DEB, tch(-DEB)), (-DEB, tch(-DEB) - 7), "C-BOIS"); fm.line((-DEB - 1, tch(-DEB) + 0.5), (-DEB - 1, tch(-DEB) - 7.5), "C-COUPE")   # bordure noire
fm.rect(-DEB, 0, Z_SABLIERE - 1.5, Z_SABLIERE - 0.9, "C-COUPE")                                # soffite perforé
fm.line((0, Z_SABLIERE), (0, tch(0) - 3.5), "C-BOIS"); fm.line((3.5, Z_SABLIERE + 0.0), (3.5, tch(3.5) - 3.5), "C-BOIS")   # talon
fm.poly([(T_EXT, Z_SABLIERE), (HT, zp(HT))], "C-BOIS", close=False)                            # membrure inférieure
fm.poly([(T_EXT, Z_SABLIERE - 0.75), (HT, zp(HT) - 0.75)], "C-COUPE", close=False)             # gypse
fm.poly([(6.0, tch(6.0) - 6.5), (HT, tch(HT) - 6.5)], "C-COUPE", close=False)                  # déflecteur (3" d'aération)
ins = [(T_EXT + 0.5, Z_SABLIERE + 0.3), (HT, zp(HT) + 0.3), (HT, min(zp(HT) + 16, tch(HT) - 7)), (T_EXT + 0.5, min(Z_SABLIERE + 16, tch(T_EXT + 0.5) - 7))]
fm.motif(ins, "C-ISOLANT", "INSUL", 7)
fm.poly(ins, "C-VU")
# traits de coupure intérieurs
for (a, b) in (((HI, Z_DALLE - 8), (HI, Z_PLANCHER + 5)), ((HI, ze2b - 4), (HI, Z_E2 + 5))):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    fm.poly([a, (m[0], m[1] - 3), (m[0] + 2, m[1] - 1), (m[0] - 2, m[1] + 1), (m[0], m[1] + 3), b], "C-VU", close=False)
fm.line((HT, zp(HT) - 3), (HT, zt(HT) + 3), "C-VU")
fm.pente(22, zt(22) + 9, 10, 12, 1)
# --- renvois (notes de composition)
XG, XD = -52, 62
RV = [
    ((20, zt(20)), XG, zt(20) + 16, ["TOITURE T1 :", "TÔLE À JOINTS DEBOUT (PHOTO) ; BARDEAUX EN ÉCONOMIQUE", "MEMBRANE AUTOCOLLANTE AUX AVANT-TOITS",
                                     "SOUS-COUCHE SYNTHÉTIQUE", "OSB 7/16\"", "FERMES À CISEAUX @ 24\" C/C"], "g"),
    ((30, zp(30) + 6), XD, zp(30) + 24, ["PLAFOND G1 :", "LAINE SOUFFLÉE RSI 8,81 (R-50)", "DÉFLECTEUR : 3\" D'AÉRATION MIN.",
                                         "MEMBRURE INFÉRIEURE 5:12", "POLYÉTHYLÈNE 6 MIL", "FOURRURES 1\"X3\" @ 16\" C/C", "GYPSE 1/2\""], "d"),
    ((-8, Z_SABLIERE - 1.2), XG, Z_SABLIERE - 14, ["SOFFITE PERFORÉ SUR MOULURE EN J"], "g"),
    ((5, Z_SABLIERE - 1.5), XD, Z_SABLIERE - 14, ["DOUBLE SABLIÈRE 2\"X6\"", "MUR NAIN DE 5'-0\""], "d"),
    ((1.2, 90), XG, 100, ["MUR EXTÉRIEUR M2 :", "PANNEAUX VERTICAUX D'ACIER NOIR", "FOURRURES 1\"X3\" @ 16\" C/C (LAME D'AIR)",
                          "PARE-INTEMPÉRIES", "ISOLANT RIGIDE 1\" (RSI 0,88)", "OSB 7/16\"", "MONTANTS 2\"X6\" @ 16\" C/C",
                          "LAINE RSI 4,23 (R-24)", "POLYÉTHYLÈNE 6 MIL", "GYPSE 1/2\""], "g"),
    ((30, Z_E2 - 0.4), XD, Z_E2 + 14, ["PLANCHER P1 :", "REVÊTEMENT DE SOL (FINITION)", "CONTREPLAQUÉ 3/4\" EMBOUVETÉ,",
                                       "COLLÉ ET VISSÉ", "POUTRELLES EN I 11-7/8\" @ 16\" C/C"], "d"),
    ((3, ze2b + 6), XD, ze2b - 14, ["SOLIVE DE RIVE ET URÉTHANE GICLÉ"], "d"),
    ((3, Z_FOND + 6), XD, Z_FOND - 4, ["SOLIVE DE RIVE ET URÉTHANE GICLÉ", "LISSE D'ASSISE 2\"X6\" + COUPE-FROID"], "d"),
    ((-46, 0), XG, 8, ["LIGNE DE SOL (CÔTÉ NORD)"], "g"),
    ((4, -30), XG, -22, ["MUR DE FONDATION F1 :", "BÉTON 25 MPA 8\"", "MEMBRANE DE DRAINAGE EXTÉRIEURE"], "g"),
    ((T_FOND + 2, -30), XD, -24, ["ISOLANT RIGIDE 2\" + OSSATURE 2\"X3\"", "ET LAINE (RSI 2,99 MIN.)"], "d"),
    ((30, Z_DALLE - 2), XD, Z_DALLE + 14, ["DALLE D1 :", "BÉTON 25 MPA 4\"", "POLYÉTHYLÈNE 6 MIL", "PIERRE CONCASSÉE 0-3/4\" 6\""], "d"),
    ((-13, ZB + 3), XG, ZB - 8, ["DRAIN FRANÇAIS 4\" PERFORÉ AVEC FILTRE", "12\" DE PIERRE NETTE 3/4\""], "g"),
    ((6, ZB + 2.5), XD, ZB - 8, ["SEMELLE 20\"X8\", (2) BARRES 10M"], "d"),
]
for cible, xt, zt_, lignes, cote in RV:
    fm.renvoi(cible, xt, zt_, lignes, h=3.0 * K, cote=cote, pile="classique")
fm.cote(-6, T_FOND + 6, ZB - 14, att=ZB)
fm.cote(ZB, Z_SEMELLE_HAUT, -32, vertical=True, att=-6)
fm.cote(Z_SEMELLE_HAUT, 0, -32, vertical=True, att=-6)
fm.cote(0, Z_FOND, -32, vertical=True, att=-1)
fm.titre_vue("COUPE DE MUR TYPE", "ÉCH. : 1/2\" = 1'-0\"", 640.0, H - MARGE - 30 * K)

# ====================================================================== FERMES À CISEAUX (1/8" = 1'-0")
g8 = 64.0 / 96.0
ff = Feuille(doc, ox=70.0, oy=800.0, g=g8)
y0, y1 = -DEB, PROF + DEB
ze_ = Z_SABLIERE + TALON
faite = (PROF / 2, ze_ + PROF / 2 * PENTE)
plaf = (PROF / 2, Z_SABLIERE + PROF / 2 * 5.0 / 12.0)
ff.poly([(0, Z_SABLIERE), (0, ze_), faite, (PROF, ze_), (PROF, Z_SABLIERE), plaf], "C-COUPE")
ff.line((y0, ze_ - DEB * PENTE), (0, ze_), "C-COUPE"); ff.line((PROF, ze_), (y1, ze_ - DEB * PENTE), "C-COUPE")
ff.line(plaf, faite, "C-VU")
for sgn, base in ((1, 0.0), (-1, PROF)):
    for f1, f2 in ((0.25, 0.25), (0.25, 0.5 - 0.07)):
        ax = base + sgn * PROF * f1
        az = Z_SABLIERE + PROF * f1 * 5.0 / 12.0
        bx = base + sgn * PROF * f2
        bz = ze_ + PROF * f2 * PENTE
        ff.line((ax, az), (bx, bz), "C-VU")
for x in (0, PROF):
    fleche(ff, (x, Z_SABLIERE - 26), (x, Z_SABLIERE - 2), "C-COMPOSITIONS")
ff.cote(0, PROF, Z_SABLIERE - 36, att=Z_SABLIERE - 6, txt="30'-0\" (PORTÉE)")
ff.cote(y0, y1, Z_SABLIERE - 76, att=Z_SABLIERE - 6, txt="33'-0\" HORS TOUT")
ff.cote(Z_SABLIERE, ze_, PROF + 56, vertical=True, att=PROF, txt="TALON 14\"")
ff.pente(PROF / 2 + 40, ze_ + (PROF / 2 - 40) * PENTE + 18, 10, 12, 1)
ff.titre_vue("FERMES À CISEAUX TYPE A", "PORTÉE 30'-0\" · 10:12 / INT. 5:12 · TALON 14\" · DÉBORDS 18\" · @ 24\" C/C SELON LE FABRICANT",
             ff.P(y0, 0)[0], ff.P(0, Z_SABLIERE - 118)[1])

# ====================================================================== COUPE SUR LA TERRASSE (1/4" = 1'-0")
g4 = 64.0 / 48.0
ft_ = Feuille(doc, ox=410.0, oy=255.0, g=g4)
YT = 84.0
zs_t = z_sol(YT)
zt_ = Z_TERRASSE
ft_.line((-30, zs_t), (X_A0 + 8, zs_t), "C-SOL")
ft_.poly(R(0, X_A0, zt_ - 1.5, zt_), "C-COUPE", lineweight=35)                 # platelage
ft_.rect(1.5, X_A0, zt_ - 9, zt_ - 1.5, "C-BOIS")                              # solive 2"x8"
ft_.bois(3, 9, zt_ - 20, zt_ - 9)                                              # poutre
ft_.rect(2.5, 9.5, zs_t, zt_ - 20, "C-VU")                                     # poteau vu
ft_.rect(1.5, 10.5, zs_t - 52, zs_t, "C-VU", linetype="TIRETS"); ft_.rect(-6, 18, zs_t - 60, zs_t - 52, "C-VU", linetype="TIRETS")
ft_.rect(0.5, 2.5, zt_, zt_ + H_GC, "C-COUPE"); ft_.rect(-0.5, 3.5, zt_ + H_GC, zt_ + H_GC + 1.5, "C-COUPE")  # garde-corps
ft_.rect(X_A0, X_A0 + T_EXT, Z_FOND, zt_ + 40, "C-COUPE")                      # mur de l'aile
ft_.rect(X_A0, X_A0 + T_FOND, zs_t, Z_FOND, "C-COUPE")                         # fondation
ft_.line((X_A0 - 1, zt_ - 9), (X_A0 - 1, zt_ - 1.5), "C-COUPE")                # lambourde
ft_.cote(zt_, zt_ + H_GC, -18, vertical=True, att=0)
ft_.cote(zs_t, zt_, -44, vertical=True, att=-2)
ft_.cote(0, X_A0, zt_ - 44, att=zt_ - 12)
ft_.renvoi((1.5, zt_ + 26), 30, zt_ + 52, ["GARDE-CORPS 42\" : CHUTE > 5'-11\"", "(CCQ 9.8.8) ; VERRE ET POTEAUX NOIRS"], h=2.8 * K)
ft_.renvoi((6, zs_t + 26), 28, zs_t + 8, ["POTEAU DE BOIS 7\"X7\" SUR PIEU 10\""], h=2.8 * K)
ft_.renvoi((70, zt_ - 5), 42, zt_ - 24, ["SOLIVES 2\"X8\" @ 16\" C/C"], h=2.8 * K)
ft_.titre_vue("COUPE SUR LA TERRASSE", "ÉCH. : 1/4\" = 1'-0\"", 410.0 - 60.0, 62.0)

# ====================================================================== ESCALIER EN U (développé, 1/4" = 1'-0")
fe = Feuille(doc, ox=82.0, oy=150.0, g=g4)
hcm = FTF / 15
pal = ESC["y_n"] - ESC["y_pal"]
pts, x, z = [(-16, 0), (0, 0)], 0.0, 0.0
for k in range(8):
    z += hcm; pts.append((x, z))
    if k < 7:
        x += GIRON; pts.append((x, z))
x_pal0 = x; x += pal; pts.append((x, z)); x_pal1 = x
for k in range(7):
    z += hcm; pts.append((x, z))
    if k < 6:
        x += GIRON; pts.append((x, z))
pts.append((x + 16, z))
fe.poly(pts, "C-COUPE", close=False)
fe.poly([(4, 0), (x_pal0 - 2, 8 * hcm - 9)], "C-BOIS", close=False)
fe.poly([(x_pal1 + 4, 8 * hcm), (x - 2, FTF - 9)], "C-BOIS", close=False)
fe.rect(x_pal0, x_pal1, 8 * hcm - 9.25, 8 * hcm, "C-BOIS")
for (xa, za, xb, zb) in ((0, 34, x_pal0, 34 + 7 * hcm), (x_pal1, 34 + 8 * hcm, x, 34 + FTF - hcm)):
    fe.line((xa, za), (xb, zb), "C-VU", linetype="TIRETS")
fe.chaine([0, x_pal0, x_pal1, x], -14, att=0)
fe.cote(0, FTF, x + 30, vertical=True, att=x + 16)
fe.cote(0, 8 * hcm, -28, vertical=True, att=-16)
fe.text("PALIER", (x_pal0 + x_pal1) / 2, 8 * hcm + 7, 2.6 * K)
fe.text("RDC À L'ÉTAGE : 15 C.M. DE 7 7/16\", GIRONS 9 1/4\"", x / 2, -28, 2.8 * K)
fe.text("SOUS-SOL AU RDC : 14 C.M. DE 7 7/16\" · PALIER " + fmt(pal), x / 2, -35.5, 2.8 * K)
fe.text("LARGEUR " + fmt(LARG_VOLEE) + " · ÉCHAPPÉE 6'-5\" MIN. (CCQ 9.8.2)", x / 2, -43, 2.8 * K)
fe.titre_vue("ESCALIER EN U", "ÉCH. : 1/4\" = 1'-0\"", fe.P(0, 0)[0], 62.0)

# ====================================================================== TABLEAU DES NIVEAUX (depuis le sol fini et le plancher)
NIVX = [("DESSOUS DE SEMELLE, AILE", Z_SEM_AILE_BAS, "GRADINS : 5'-0\" SOUS LE SOL DE L'AILE"),
        ("DESSOUS DE SEMELLE, CORPS PRINCIPAL", Z_SEMELLE_BAS, "5'-0\" SOUS LE SOL AU POINT BAS DU CORPS"),
        ("DESSUS DE LA DALLE DU SOUS-SOL", Z_DALLE, "8'-8\" SOUS LE RDC (CALCULÉ)"),
        ("SOL AU PIED DU MUR SUD DE L'AILE", z_sol(0), "ESTIMÉ SUR LA PHOTO"),
        ("SOL FINI DE RÉFÉRENCE, CÔTÉ NORD", 0.0, "ORIGINE DES NIVEAUX"),
        ("DESSUS DES MURS DE FONDATION", Z_FOND, "RDC MOINS PLANCHER (CALCULÉ)"),
        ("DESSUS DU PORCHE", Z_PERRON, "UNE CONTREMARCHE SOUS LE SEUIL"),
        ("DESSUS DE LA TERRASSE", Z_TERRASSE, "6\" SOUS LE SEUIL DE LA PORTE-PATIO"),
        ("DESSUS DU PLANCHER DU RDC", Z_PLANCHER, "CHOIX : 2'-0\" AU-DESSUS DE LA RÉFÉRENCE"),
        ("DESSUS DU PLANCHER DE L'ÉTAGE", Z_E2, "RDC + 9'-4\""),
        ("DESSUS DE LA SABLIÈRE", Z_SABLIERE, "MUR NAIN DE 5'-0\""),
        ("FAÎTAGE DE L'AILE", TOIT_A["zr"], "CALCULÉ : PENTE 5:12"),
        ("FAÎTAGE DU CORPS PRINCIPAL", r["zr"], "CALCULÉ : PENTE 10:12, TALON 14\""),
        ("SOMMET DU CAISSON DE CHEMINÉE", CHEMINEE["ztop"], "CHAPEAU EN SUS ; SELON LE FABRICANT")]
x0n, y1n = 40.0, 590.0
cols_n = [("NIVEAU", 170.0), ("/ SOL", 50.0), ("/ PLANCHER", 54.0), ("ORIGINE DE LA VALEUR", 190.0)]
_T(msp, "TABLEAU DES NIVEAUX", x0n, y1n + 9 * K, 5.6 * K, layer="A-TITRES")
rg = 7.6 * K
yy = y1n
for j, row in enumerate([tuple(c for c, _ in cols_n)] + [(n_, ("±0'-0\"" if abs(z_) < 1e-6 else fmt_z(z_)), fmt_z(z_ - Z_PLANCHER), o_) for (n_, z_, o_) in NIVX]):
    xx = x0n
    for (val, (_, w)) in zip(row, cols_n):
        _T(msp, val, xx + 2.5 * K, yy - rg / 2 - 1.5 * K, (3.1 if j == 0 else 3.3) * K, layer="A-TITRES" if j == 0 else "A-TEXTE")
        xx += w
    yy -= rg
    msp.add_line((x0n, yy), (x0n + sum(w for _, w in cols_n), yy), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
xx = x0n
for (_, w) in cols_n + [("", 0)]:
    msp.add_line((xx, y1n), (xx, yy), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    xx += w
msp.add_lwpolyline([(x0n, y1n), (x0n + sum(w for _, w in cols_n), y1n), (x0n + sum(w for _, w in cols_n), yy), (x0n, yy)], close=True,
                   dxfattribs={"layer": "A-CARTOUCHE"})

n_, fo_ = folio("A-303")
cadre(Feuille(doc), ["DÉTAILS DE CONSTRUCTION"], n_, fo_, "INDIQUÉE",
      blocs=[bloc_notes(["VALEURS ISOLANTES INDICATIVES À", "VALIDER SELON LA PARTIE 11 DU CCQ",
                         "ET LA ZONE CLIMATIQUE DU TERRAIN.", "", "AUCUN CALCUL DE STRUCTURE :", "SECTIONS, PORTÉES ET ANCRAGES À",
                         "CONFIRMER PAR UN INGÉNIEUR OU", "SELON LES TABLEAUX DU CCQ."], titre="NOTES :", h=3.5 * K)])
print("A-303 audit:", sauver(doc, f"{OUT}/A-303_details.dxf"), len(msp))
