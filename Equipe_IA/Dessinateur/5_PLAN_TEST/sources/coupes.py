#!/usr/bin/env python3
"""A-301 et A-302 — Coupes de bâtiment, dessinées à partir de modele.py.

Coupe 1 (A-301) : plan vertical x = 19'-4" (volée est de l'escalier), regard vers l'ouest ; abscisse = y (sud à gauche).
Coupe 2 (A-302) : plan vertical y = 33'-0" (porche, hall, escalier, cuisine), regard vers le nord ; abscisse = x (ouest à gauche).

Conventions graphiques (noir sur blanc) : éléments coupés en trait fort avec poché gris clair ; béton coupé en pointillé et
trait fort ; éléments vus au-delà du plan de coupe en trait fin ; éléments cachés en tirets. Niveaux des deux côtés de chaque
coupe, cotés depuis le sol fini de référence et depuis le plancher du rez-de-chaussée (PL.).
"""
import math
import sys
from feuille import *
from feuille import NOIR, TA, _largeur, _B, _T, _L
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
GRIS = (0xDA, 0xDA, 0xDA)          # poché des éléments coupés
LW_FORT = 60                       # trait fort des éléments coupés (1/100 mm)
r = TOITS["P"]
a_ = TOIT_A
X_A, Y_B = 232.0, 396.0            # plans de coupe 1 et 2
Z_SOUS_SOLIVES = Z_FOND + 1.5      # dessous des poutrelles du RDC (dessus de la lisse d'assise)
Z_POUTRE = Z_SOUS_SOLIVES - 11.875 # dessous de la poutre LVL de 11-7/8"
E_PL = 12.625                      # épaisseur poutrelles + contreplaqué
Z_PLAF_RDC = Z_E2 - E_PL - 1.0     # plafond du RDC
H_ISOL = 16.0                      # laine soufflée (RSI 8,81)
PENTE_INT = 5.0 / 12.0             # membrure inférieure des fermes à ciseaux (corps principal)
PENTE_INT_A = 2.5 / 12.0           # aile
zu = lambda y: toit_z(r, y) - TOIT_E   # dessous du versant du corps principal


def z_plaf(y):
    """Plafond de l'étage, corps principal : part du mur nain et monte à 5:12 vers l'axe du faîtage."""
    d = min(y - (Y_P0 + T_EXT), (Y_P1 - T_EXT) - y)
    return Z_SABLIERE + max(0.0, d) * PENTE_INT


def z_plaf_aile(x):
    d = min(x - (X_A0 + T_EXT), (X_A1 - T_EXT) - x)
    return Z_SABLIERE + max(0.0, d) * PENTE_INT_A


def R(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ================================================================ primitives graphiques
def coupe(f, pts, poche=True, lw=LW_FORT):
    """Élément coupé : poché gris clair (facultatif) et contour en trait fort."""
    if poche:
        f.hatch(pts, "C-COUPE", GRIS)
    f.poly(pts, "C-COUPE", lineweight=lw)


def beton(f, pts, lw=LW_FORT):
    """Béton coupé : pointillé et contour en trait fort."""
    f.beton(pts)
    f.poly(pts, "C-COUPE", lineweight=lw)


def vu(f, pts, close=True, **kw):
    return f.poly(pts, "C-VU", close=close, **kw)


def cache(f, pts, close=True):
    return f.poly(pts, "C-VU", close=close, linetype="TIRETS")


def symbole_niveau(f, x, z, rr=2.8):
    """Repère de niveau : cercle et deux quadrants opposés pleins."""
    f.msp.add_circle(f.P(x, z), rr * f.g, dxfattribs={"layer": "C-NIVEAUX", "lineweight": 25})
    for a0 in (0, 180):
        pts = [(x, z)] + [(x + rr * math.cos(math.radians(a0 + a)), z + rr * math.sin(math.radians(a0 + a))) for a in range(0, 91, 15)]
        f.hatch(pts, "C-NIVEAUX")


def niveaux(f, x_bat, x_sym, liste):
    """Repères de niveau d'un côté de la coupe : trait mixte du bâtiment (x_bat) au symbole (x_sym), libellé près du
    trait et cote SOL / PL. au-delà. liste : (z, libellé, « h » = textes au-dessus ou « b » = au-dessous)."""
    from shapely.geometry import LineString
    gauche = x_sym < x_bat
    for item in liste:
        z, lab, pos = item[:3]
        xs = x_sym + ((item[3] if len(item) > 3 else 0) * (1 if gauche else -1))   # décalage vers le bâtiment
        f.line((x_bat, z), (xs, z), "C-NIVEAUX", linetype="TRAITMIXTE")
        f.doc._obstacles.append(LineString([f.P(x_bat, z), f.P(xs, z)]))
        symbole_niveau(f, xs, z)
        xt = xs + (5 if gauche else -5)
        al = TA.MIDDLE_LEFT if gauche else TA.MIDDLE_RIGHT
        s = 1 if pos == "h" else -1
        f.text(lab, xt, z + s * 3.6, 2.8 * K, layer="C-NIVEAUX", align=al)
        zs = "±0'-0\"" if abs(z) < 1e-6 else fmt_z(z)
        zp = "±0'-0\"" if abs(z - Z_PLANCHER) < 1e-6 else fmt_z(z - Z_PLANCHER)
        f.text(f"{zs}  (PL. {zp})", xt, z + s * 8.2, 2.6 * K, layer="C-NIVEAUX", align=al)


def bulle(f, x, z, tag, cible):
    """Étiquette de composition (hexagone) et ligne de rappel terminée par un point sur l'élément visé."""
    rr = 5.6 * K / f.g
    f.hexagone(x, z, tag)
    d = math.hypot(cible[0] - x, cible[1] - z)
    ux, uz = (cible[0] - x) / d, (cible[1] - z) / d
    f.line((x + ux * rr * 0.9, z + uz * rr * 0.9), cible, "C-COMPOSITIONS")
    f.msp.add_circle(f.P(*cible), 0.9, dxfattribs={"layer": "C-COMPOSITIONS"})
    f.hatch([(cible[0] + 0.9 * math.cos(math.radians(a)), cible[1] + 0.9 * math.sin(math.radians(a))) for a in range(0, 360, 30)],
            "C-COMPOSITIONS")


def note(f, cible, x, z, lignes, cote="d"):
    f.renvoi(cible, x, z, lignes, h=2.9 * K, cote=cote, pile="classique")


# ================================================================ éléments de construction
def fondation(f, h0, s, z_bas, z_haut, z_sol_ext, fen=None):
    """Mur de fondation F1 (face extérieure h0, s = sens vers l'intérieur), semelle, isolant intérieur, membrane, drain
    français et pierre nette ; fen = (z bas, z haut) d'une fenêtre de sous-sol coupée."""
    hi = h0 + s * T_FOND
    a, b = sorted((h0, hi))
    tr = [(z_haut, Z_FOND)] if not fen else [(z_haut, fen[0]), (fen[1], Z_FOND)]
    for (za, zb) in tr:
        beton(f, R(a, b, za, zb))
    if fen:
        vu(f, R(a, b, fen[0], fen[1]))
        m_ = h0 + s * T_FOND / 2
        f.line((m_, fen[0]), (m_, fen[1]), "C-COUPE", lineweight=25)
    sa, sb = sorted((h0 - s * 6, hi + s * 6))
    beton(f, R(sa, sb, z_bas, z_haut))
    ia, ib = sorted((hi, hi + s * 3.5))                                          # isolant intérieur et ossature
    f.motif(R(ia, ib, Z_DALLE, Z_SOUS_SOLIVES), "C-ISOLANT", "ANSI37", 6.0)
    f.poly(R(ia, ib, Z_DALLE, Z_SOUS_SOLIVES), "C-COUPE", lineweight=25)
    f.line((h0 - s * 0.6, z_haut), (h0 - s * 0.6, z_sol_ext - 2), "C-COUPE", lineweight=18)     # membrane de drainage
    ga, gb = sorted((h0 - s * 6.5, h0 - s * 20))                                  # 12" de pierre nette autour du drain
    f.motif(R(ga, gb, z_bas, z_haut + 4), "C-REMBLAI", "GRAVEL", 2.5)
    f.poly(R(ga, gb, z_bas, z_haut + 4), "C-REMBLAI")
    f.msp.add_circle(f.P(h0 - s * 12, z_bas + 2.5), 2.0, dxfattribs={"layer": "C-COUPE", "lineweight": 35})
    ra, rb = sorted((h0 - s * 0.6, h0 - s * 44))                                  # remblai
    f.motif(R(ra, rb, z_bas, z_sol_ext - 1), "C-REMBLAI", "EARTH", 18)
    la, lb = sorted((h0 + s * 1.0, h0 + s * 6.5))                                 # lisse d'assise 2"x6"
    f.bois(la, lb, Z_FOND, Z_SOUS_SOLIVES)


def mur(f, h0, s, z0, z1, ouv=None, t=T_EXT, ext=True):
    """Mur d'ossature coupé (face extérieure h0, s = sens vers l'intérieur), poché, interrompu par l'ouverture
    ouv = (z seuil, z linteau) ; un trait fin sépare le revêtement et la lame d'air de l'ossature."""
    tr = [(z0, z1)] if not ouv else [(z0, ouv[0]), (ouv[1], z1)]
    a, b = sorted((h0, h0 + s * t))
    for (za, zb) in tr:
        if zb - za < 0.1:
            continue
        coupe(f, R(a, b, za, zb))
        if ext:
            f.line((h0 + s * 2.5, za), (h0 + s * 2.5, zb), "C-COUPE", lineweight=13)
    if ouv:
        vu(f, R(a, b, ouv[0], ouv[1]))
        for e in (3.0, 4.2):                                                     # vitrage (deux traits)
            f.line((h0 + s * e, ouv[0]), (h0 + s * e, ouv[1]), "A-FENETRES", lineweight=25)


def plancher(f, a, b, z_haut=Z_PLANCHER):
    """Plancher coupé : contreplaqué et poutrelles en I (bande pochée)."""
    coupe(f, R(a, b, z_haut - E_PL, z_haut))
    f.line((a, z_haut - 0.75), (b, z_haut - 0.75), "C-COUPE", lineweight=13)


def dalle(f, a, b):
    beton(f, R(a, b, Z_DALLE - 4, Z_DALLE))
    f.motif(R(a, b, Z_DALLE - 10, Z_DALLE - 4), "C-REMBLAI", "GRAVEL", 2.5)
    f.line((a, Z_DALLE - 4.3), (b, Z_DALLE - 4.3), "C-VU", linetype="TIRETSFINS")      # polyéthylène 6 mil


def colonne(f, x, coupee):
    """Colonne d'acier ajustable (Ø 3-1/2") sur semelle isolée 24"x24"x12" (sous la dalle)."""
    if coupee:
        coupe(f, R(x - 1.75, x + 1.75, Z_DALLE, Z_POUTRE), lw=35)
        beton(f, R(x - 12, x + 12, Z_DALLE - 16, Z_DALLE - 4), lw=35)
    else:
        vu(f, R(x - 1.75, x + 1.75, Z_DALLE, Z_POUTRE))
        cache(f, R(x - 12, x + 12, Z_DALLE - 16, Z_DALLE - 4))
    vu(f, R(x - 4, x + 4, Z_POUTRE - 0.5, Z_POUTRE))                              # plaque d'appui


def marches(y0, z0, n, sens, hc):
    """Profil d'une volée : n contremarches de hauteur hc, girons GIRON ; sens +1 = vers les y croissants."""
    pts, y, z = [(y0, z0)], y0, z0
    for k in range(n):
        z += hc * (1 if hc > 0 else 1)
        pts.append((y, z))
        if k < n - 1:
            y += sens * GIRON
            pts.append((y, z))
    return pts


COMPO = [
    ("T1  TOIT EN PENTE 10:12", ["TÔLE À JOINTS DEBOUT SELON LA PHOTO ; BARDEAUX", "D'ASPHALTE EN GAMME ÉCONOMIQUE (À CONFIRMER)",
                                 "MEMBRANE AUTOCOLLANTE AUX AVANT-TOITS ET NOUES", "SOUS-COUCHE SYNTHÉTIQUE",
                                 "OSB 7/16\" SUR FERMES À CISEAUX @ 24\" C/C"]),
    ("T2  TOIT DE L'AILE 5:12", ["MÊME COUVERTURE QUE T1", "FERMES À CISEAUX @ 24\" C/C, TALON 14\""]),
    ("G1  PLAFOND EN PENTE", ["LAINE SOUFFLÉE RSI 8,81 (R-50) MIN.", "DÉFLECTEURS DE VENTILATION AUX TALONS",
                              "POLYÉTHYLÈNE 6 MIL, FOURRURES 1\"X3\"", "GYPSE 1/2\""]),
    ("M1  MUR EXTÉRIEUR, CÈDRE", ["REVÊTEMENT VERTICAL D'ASPECT CÈDRE 3/4\"", "FOURRURES 1\"X3\" (LAME D'AIR)",
                                  "PARE-INTEMPÉRIES ; ISOLANT RIGIDE 1\"", "OSB 7/16\" ; MONTANTS 2\"X6\" @ 16\" C/C",
                                  "LAINE RSI 4,23 ; POLYÉTHYLÈNE ; GYPSE 1/2\""]),
    ("M2  MUR EXTÉRIEUR, ACIER", ["PANNEAUX VERTICAUX D'ACIER NOIR", "OSSATURE IDENTIQUE À M1"]),
    ("P1  PLANCHERS", ["REVÊTEMENT DE SOL (FINITION)", "CONTREPLAQUÉ 3/4\" COLLÉ-VISSÉ",
                       "POUTRELLES EN I 11-7/8\" @ 16\" C/C"]),
    ("F1  FONDATION", ["BÉTON 25 MPA 8\" ; SEMELLE 20\"X8\"", "MEMBRANE DE DRAINAGE ; DRAIN FRANÇAIS 4\"",
                       "ISOLANT INTÉRIEUR RSI 2,99 MIN."]),
    ("D1  DALLE", ["BÉTON 25 MPA 4\" ; POLYÉTHYLÈNE 6 MIL", "PIERRE CONCASSÉE 0-3/4\" 6\""]),
    ("TR  TERRASSE ET PORCHE", ["PLATELAGE SUR SOLIVES 2\"X8\" @ 16\"", "PIEUX DE BÉTON ; GARDE-CORPS 42\" (TERRASSE)"]),
]


def compositions(doc, x0c, y):
    msp = doc.modelspace()
    msp.add_text("COMPOSITIONS TYPES", height=5.6 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"}).set_placement((x0c, y), align=TA.LEFT)
    y -= 16 * K
    for (tit, lignes) in COMPO:
        tag, nom = tit.split("  ", 1)
        Feuille(doc).hexagone(x0c + 5.5 * K, y, tag, r=4.8 * K)
        msp.add_text(nom, height=4.0 * K, dxfattribs={"layer": "C-COMPOSITIONS", "style": "PLAN"}).set_placement((x0c + 13 * K, y), align=TA.MIDDLE_LEFT)
        y -= 9 * K
        for l_ in lignes:
            msp.add_text(l_, height=3.1 * K, dxfattribs={"layer": "C-COMPOSITIONS", "style": "PLAN"}).set_placement((x0c + 13 * K, y), align=TA.LEFT)
            y -= 6.4 * K
        y -= 4 * K


def bloc_legende_coupes(doc):
    """Légende graphique de la feuille : coupé, béton, vu, caché, niveau, composition."""
    def dessin(msp_, x0, x1, y0):
        n = 6
        h = (14 + 11 * n) * K
        bx0, bx1 = x0 + 6 * K, x1 - 6 * K
        _B(msp_, bx0, y0 - h, bx1, y0)
        _T(msp_, "LÉGENDE DES COUPES", (bx0 + bx1) / 2, y0 - 5.5 * K, 3.3 * K, al=TA.MIDDLE_CENTER)
        _L(msp_, (bx0, y0 - 9.5 * K), (bx1, y0 - 9.5 * K))
        f = Feuille(doc)
        sx0, sx1 = bx0 + 4 * K, bx0 + 24 * K
        lignes = ["ÉLÉMENT COUPÉ (OSSATURE, PLANCHER, TOIT)", "BÉTON COUPÉ", "ÉLÉMENT VU AU-DELÀ", "ÉLÉMENT CACHÉ",
                  "NIVEAU : DEPUIS LE SOL FINI (±0'-0\")", "COMPOSITION (VOIR A-301)"]
        for i, s in enumerate(lignes):
            yc = y0 - 15 * K - 11 * K * i
            if i == 0:
                coupe(f, R(sx0, sx1, yc - 2.5 * K, yc + 2.5 * K), lw=50)
            elif i == 1:
                beton(f, R(sx0, sx1, yc - 2.5 * K, yc + 2.5 * K), lw=50)
            elif i == 2:
                f.line((sx0, yc), (sx1, yc), "C-VU")
            elif i == 3:
                f.line((sx0, yc), (sx1, yc), "C-VU", linetype="TIRETS")
            elif i == 4:
                f.line((sx0, yc), (sx1 - 3 * K, yc), "C-NIVEAUX", linetype="TRAITMIXTE")
                symbole_niveau(f, sx1 - 1 * K, yc)
                _T(msp_, "(PL. : DEPUIS LE PLANCHER DU RDC)", sx1 + 4 * K, yc - 5.2 * K, 2.9 * K, al=TA.MIDDLE_LEFT)
            else:
                f.hexagone((sx0 + sx1) / 2, yc, "M1", r=4.6 * K)
            _T(msp_, s, sx1 + 4 * K, yc, 2.9 * K, al=TA.MIDDLE_LEFT)
        return y0 - h
    return dessin


NOTES_C = ["VALEURS ISOLANTES INDICATIVES : À", "VALIDER SELON LA PARTIE 11 DU CCQ", "ET LA ZONE CLIMATIQUE DU TERRAIN.",
           "FERMES ET POUTRES : SELON LE", "FABRICANT (DESSINS SCELLÉS).", "TERRAIN EN PENTE ESTIMÉ SUR LA PHOTO.",
           "MOBILIER ET ESCALIER SIMPLIFIÉS.", "CONCEPTION SCHÉMATIQUE : AUCUN", "CALCUL DE STRUCTURE NI VALIDATION",
           "AU CODE DE CONSTRUCTION."]
NIV = [(r["zr"], "FAÎTAGE", "h"), (Z_SABLIERE, "DESSUS DE LA SABLIÈRE", "h"), (Z_E2, "DESSUS DE L'ÉTAGE", "h"), (Z_PLANCHER, "DESSUS DU RDC", "h"),
       (0, "SOL FINI (RÉFÉRENCE)", "b"), (Z_DALLE, "DALLE DU SOUS-SOL", "h"), (Z_SEMELLE_HAUT, "DESSUS DE SEMELLE", "b", 8)]

# ================================================================ COUPE 1 (transversale, x = 19'-4", vers l'ouest)
doc = nouveau()
msp = doc.modelspace()
fa = Feuille(doc, ox=255.0, oy=500.0)
# --- sol et fondations (sol en pente vers le sud)
pts_sol_g = [(y_, z_sol(y_)) for y_ in (-24.0, -1.5)]
fa.poly(pts_sol_g, "C-SOL", close=False)
fa.line((Y_P1 + 1.5, 0), (Y_P1 + 110, 0), "C-SOL")
fondation(fa, 0, 1, Z_SEM_AILE_BAS, Z_SEM_AILE_HAUT, z_sol(0))
fondation(fa, Y_P1, -1, Z_SEMELLE_BAS, Z_SEMELLE_HAUT, 0.0)
# mur de béton intérieur (corps principal / aile), avec sa semelle
beton(fa, R(Y_P0, Y_P0 + T_FOND, Z_SEMELLE_HAUT, Z_FOND))
beton(fa, R(Y_P0 - 6, Y_P0 + T_FOND + 6, Z_SEMELLE_BAS, Z_SEMELLE_HAUT))
fa.bois(Y_P0 + 1, Y_P0 + 6.5, Z_FOND, Z_SOUS_SOLIVES)
dalle(fa, T_FOND, Y_P0)
dalle(fa, Y_P0 + T_FOND, Y_P1 - T_FOND)
# --- planchers (trémie de l'escalier entre ESC_Y0 et le mur nord de la cage)
Y_TN = ESC["y_n"] + T_INT
plancher(fa, 0.0, ESC_Y0 - 4); plancher(fa, Y_TN, Y_P1)
plancher(fa, T_EXT, ESC_Y0 - 4, Z_E2); plancher(fa, Y_TN, Y_P1 - T_EXT, Z_E2)
# poutre LVL coupée et colonne vue au-delà
fa.bois(POUTRE["y"] - 2.625, POUTRE["y"] + 2.625, Z_POUTRE, Z_SOUS_SOLIVES)
fa.poly(R(POUTRE["y"] - 2.625, POUTRE["y"] + 2.625, Z_POUTRE, Z_SOUS_SOLIVES), "C-COUPE", lineweight=LW_FORT)
colonne(fa, POUTRE["y"], False)
# --- murs coupés : sud de l'aile (F04, F15), nord du corps principal
mur(fa, 0, 1, Z_PLANCHER - E_PL, Z_E2, ouv=(Z_PLANCHER + 30, Z_PLANCHER + 90))
z_top_s = toit_aile_z(X_A) - TOIT_E
mur(fa, 0, 1, Z_E2, z_top_s, ouv=(Z_E2 + 18, Z_E2 + 66))
mur(fa, Y_P1, -1, Z_PLANCHER - E_PL, Z_E2)
mur(fa, Y_P1, -1, Z_E2, z_sous_toit(X_A, Y_P1 - 4.5))
# mur porteur intérieur : baie B01 au RDC (linteau LVL), mur plein à l'étage
coupe(fa, R(Y_P0, Y_P0 + T_EXT, Z_PLANCHER + 84, Z_E2 - E_PL), lw=50)
fa.bois(Y_P0 + 1.5, Y_P0 + 7.5, Z_PLANCHER + 84, Z_PLANCHER + 84 + 14)
coupe(fa, R(Y_P0, Y_P0 + T_EXT, Z_E2, Z_SABLIERE), lw=50)
for (ya, yb) in ((Y_P0, Y_P0 + T_EXT),):                          # montants vus de part et d'autre de la baie
    vu(fa, R(ya, yb, Z_PLANCHER, Z_PLANCHER + 84))
# cloisons coupées : mur nord de la cage (RDC et étage), salle de bain principale / corridor (étage)
coupe(fa, R(ESC_YN - h, ESC_YN + h, Z_PLANCHER, Z_PLAF_RDC), lw=50)
coupe(fa, R(ESC_YN - h, ESC_YN + h, Z_E2, z_plaf(ESC_YN)), lw=50)
coupe(fa, R(308 - h, 308 + h, Z_E2, z_plaf(308)), lw=50)
coupe(fa, R(ESC_Y0 - h, ESC_Y0 + h, Z_E2, Z_E2 + 36), lw=50)      # muret 36" de la trémie
coupe(fa, R(ESC_YN - h, ESC_YN + h, Z_DALLE, Z_SOUS_SOLIVES), lw=50)   # mur de cage au sous-sol
# --- escalier : volée est coupée, volée ouest vue au-delà
e = ESC
hh_, hb_ = e["h_haut"], e["h_bas"]
pr1 = marches(e["y0"], Z_PLANCHER, 8, 1, hh_)                      # RDC -> palier
z_pal = Z_PLANCHER + 8 * hh_
pr1 = pr1 + [(e["y_n"], z_pal)]
fa.poly(pr1, "C-COUPE", close=False, lineweight=LW_FORT)
fa.poly([(e["y0"] + 2, Z_PLANCHER - 8), (e["y_pal"] - 2, z_pal - 9), (e["y_n"], z_pal - 9)], "C-BOIS", close=False)     # limon
z_ps = Z_PLANCHER - 7 * hb_
pr2 = [(e["y_n"], z_ps), (e["y_pal"], z_ps)]                       # palier du sous-sol -> dalle (vers le sud)
y_, z_ = e["y_pal"], z_ps
for k in range(7):
    z_ -= hb_
    pr2.append((y_, z_))
    if k < 6:
        y_ -= GIRON
        pr2.append((y_, z_))
fa.poly(pr2, "C-COUPE", close=False, lineweight=LW_FORT)
pr3 = [(e["y_pal"], z_pal)]                                        # palier -> étage, volée ouest vue
y_, z_ = e["y_pal"], z_pal
for k in range(7):
    z_ += hh_
    pr3.append((y_, z_))
    if k < 6:
        y_ -= GIRON
        pr3.append((y_, z_))
vu(fa, pr3, close=False)
pr4 = [(e["y0"] + GIRON, Z_PLANCHER)]                              # RDC -> palier du sous-sol, volée ouest vue
y_, z_ = e["y0"] + GIRON, Z_PLANCHER
for k in range(7):
    z_ -= hb_
    pr4.append((y_, z_))
    if k < 6:
        y_ += GIRON
        pr4.append((y_, z_))
vu(fa, pr4, close=False)
for z_lim in (Z_E2, Z_PLANCHER):
    fa.line((e["y0"] - 4, z_lim), (e["y0"], z_lim), "C-COUPE", lineweight=35)
# --- plafonds, isolant, toitures
# corps principal : plafond en pente, laine soufflée, versants coupés
Y_D = y_noue(X_A)                                                 # rencontre du versant de l'aile et du versant sud
yp = [Y_P0 + T_EXT, Y_MID, Y_P1 - T_EXT]
fa.poly([(yp[0], Z_SABLIERE), (yp[1], z_plaf(Y_MID)), (yp[2], Z_SABLIERE)], "C-COUPE", close=False, lineweight=35)
ins = [(yp[0], Z_SABLIERE), (yp[1], z_plaf(Y_MID)), (yp[2], Z_SABLIERE), (yp[2] - 12, z_plaf(yp[2] - 12) + 6), (Y_MID, z_plaf(Y_MID) + H_ISOL), (yp[0] + 12, z_plaf(yp[0] + 12) + 6)]
fa.motif(ins, "C-ISOLANT", "INSUL", 2.6)
fa.poly(ins, "C-COUPE", lineweight=18)
toit1 = [(Y_D, toit_z(r, Y_D)), (r["yr"], r["zr"]), (r["yn"], toit_z(r, r["yn"])), (r["yn"], zu(r["yn"])), (r["yr"], r["zr"] - TOIT_E), (Y_D, zu(Y_D))]
coupe(fa, toit1)
# membrures de ferme vues au-delà
for (p, q) in ((Y_MID, Y_MID), ):
    fa.line((Y_MID, z_plaf(Y_MID)), (Y_MID, r["zr"] - TOIT_E), "C-VU")
for yy in (258.0, 303.0, 393.0, 438.0):
    fa.line((yy, z_plaf(yy)), (Y_MID if abs(yy - Y_MID) < 1 else yy, zu(yy)), "C-VU")
fa.pente(420, toit_z(r, 420) + 22, 10, 12, -1)
fa.text("AÉRATEUR DE FAÎTE", Y_MID, r["zr"] + 13, 2.8 * K, layer="C-COMPOSITIONS")
fa.text("FERMES À CISEAUX @ 24\" C/C", Y_MID, z_plaf(Y_MID) + 34, 2.6 * K, layer="C-COMPOSITIONS")
# aile : versant ouest coupé (horizontal dans le plan de coupe), plafond, laine, soffite
z_aile = toit_aile_z(X_A)
coupe(fa, R(a_["ys"], Y_D, z_aile - TOIT_E, z_aile))
fa.line((T_EXT, z_plaf_aile(X_A)), (Y_P0, z_plaf_aile(X_A)), "C-COUPE", lineweight=35)
fa.motif(R(T_EXT, Y_P0, z_plaf_aile(X_A), z_plaf_aile(X_A) + H_ISOL), "C-ISOLANT", "INSUL", 2.6)
fa.poly(R(T_EXT, Y_P0, z_plaf_aile(X_A), z_plaf_aile(X_A) + H_ISOL), "C-COUPE", lineweight=18)
# plafond du RDC
fa.line((T_EXT, Z_PLAF_RDC), (Y_P0, Z_PLAF_RDC), "C-COUPE", lineweight=25)
fa.line((Y_P0 + T_EXT, Z_PLAF_RDC), (ESC_Y0 - 4, Z_PLAF_RDC), "C-COUPE", lineweight=25)
fa.line((Y_TN, Z_PLAF_RDC), (Y_P1 - T_EXT, Z_PLAF_RDC), "C-COUPE", lineweight=25)
# --- locaux
fa.titre_local("SÉJOUR", 88, Z_PLANCHER + 62, 4.0 * K)
fa.titre_local("SALON", 262, Z_PLANCHER + 50, 4.0 * K)
fa.titre_local("SALLE D'EAU", 490, Z_PLANCHER + 62, 2.8 * K)
fa.titre_local("SALLE FAMILIALE", 92, Z_E2 + 34, 3.4 * K)
fa.titre_local("S. DE B. PRINC.", 242, Z_E2 + 30, 2.8 * K)
fa.titre_local("CORRIDOR", 327, Z_E2 + 30, 2.6 * K)
fa.titre_local("BUANDERIE", 490, Z_E2 + 30, 2.8 * K)
fa.titre_local("RANGEMENT", 88, Z_DALLE + 44, 4.0 * K)
fa.titre_local("SOUS-SOL NON FINI", 250, Z_DALLE + 34, 4.0 * K)
fa.text("HAUTEUR LIBRE ENV. 7'-7\"", 250, Z_DALLE + 22, 2.8 * K)
# --- niveaux et cotes
niveaux(fa, -30, -140, NIV)
niveaux(fa, Y_P1 + 40, Y_P1 + 150, NIV)
fa.chaine([Z_SEM_AILE_BAS, z_sol(0), Z_PLANCHER, Z_E2], -18, vertical=True, att=-6)
fa.chaine([Z_DALLE, Z_PLANCHER, Z_E2, Z_SABLIERE, r["zr"]], Y_P1 + 22, vertical=True, att=Y_P1 + 10)
fa.chaine([0, Y_P0, Y_MID, Y_P1], Z_SEM_AILE_BAS - 26, att=Z_SEM_AILE_BAS - 2)
for (nom, v) in AXES_Y:
    fa.axe(v, Z_SEM_AILE_BAS - 4, v, Z_SEM_AILE_BAS - 48, nom, r=5.4 * K)
# --- compositions et notes
for (n_, x_, z_, cib) in (("T1", 300, 352, (300, toit_z(r, 300) - 3)), ("T2", 40, 300, (40, z_aile - 3)), ("G1", 200, 290, (214, z_plaf(214) + 6)),
                          ("M2", -40, 110, (4, 110)), ("P1", 300, 148, (300, Z_E2 - 6)),
                          ("F1", 30, -50, (T_FOND + 1.5, -50)), ("D1", 110, -62, (110, Z_DALLE - 2))):
    bulle(fa, x_, z_, n_, cib)
note(fa, (POUTRE["y"] - 2.6, Z_POUTRE + 4), 318, -18, ["POUTRE (3) 1-3/4\"X11-7/8\" LVL", "COLONNE D'ACIER VUE AU-DELÀ"], cote="g")
note(fa, (Y_P0 + 7, Z_PLANCHER + 90), 200, Z_PLANCHER + 88, ["LINTEAU LVL DE LA BAIE B01", "(SELON L'INGÉNIEUR)"])
note(fa, (e["y0"] + 22, Z_PLANCHER + 22), 332, Z_PLANCHER + 72, ["ESCALIER EN U : 8 + 7 C.M.", "DE 7 7/16\", GIRON 9 1/4\""], cote="g")
note(fa, (Y_P1 + 6, -60), Y_P1 + 34, -40, ["DRAIN FRANÇAIS 4\" DANS", "12\" DE PIERRE NETTE 3/4\""])
note(fa, (-12, Z_SEM_AILE_BAS + 4.5), -26, Z_SEM_AILE_BAS - 12, ["SEMELLE EN GRADINS (AILE)", "5'-0\" DE COUVERTURE"], cote="g")
fa.titre_vue("COUPE 1 — TRANSVERSALE", "ÉCH. : 3/16\" = 1'-0\"  ·  À 19'-4\" DE LA FAÇADE OUEST, VUE VERS L'OUEST", fa.ox - 140, fa.oy + Z_SEM_AILE_BAS - 86)
compositions(doc, 1010.0, 1040.0)
n_, fo_ = folio("A-301")
cadre(Feuille(doc), ["COUPE 1", "TRANSVERSALE"], n_, fo_, "3/16\"=1'-0\"",
      blocs=[bloc_notes(NOTES_C, titre="NOTES :"), bloc_legende_coupes(doc), bloc_diagramme_coupes()])
print("A-301 audit:", sauver(doc, f"{OUT}/A-301_coupe-1.dxf"), "entités:", len(msp))

# ================================================================ COUPE 2 (longitudinale, y = 33'-0", vers le nord)
doc = nouveau()
msp = doc.modelspace()
fb = Feuille(doc, ox=290.0, oy=500.0)
# --- sol et fondations
fb.line((-150, 0), (-22, 0), "C-SOL"); fb.line((X_A1 + 1.5, 0), (X_A1 + 100, 0), "C-SOL")
fb.line((-22, 0), (X_RET - 1.5, 0), "C-VU", linetype="TIRETS")                  # sol sous le porche
fondation(fb, X_RET, 1, Z_SEMELLE_BAS, Z_SEMELLE_HAUT, 0.0)
fondation(fb, X_A1, -1, Z_SEMELLE_BAS, Z_SEMELLE_HAUT, 0.0)
dalle(fb, X_RET + T_FOND, X_A1 - T_FOND)
# --- planchers (trémie de l'escalier)
plancher(fb, X_RET, ESC_X0 + h); plancher(fb, ESC_X1 - h, X_A1)
plancher(fb, 0.0, ESC_X0 + h, Z_E2); plancher(fb, ESC_X1 - h, X_A1 - T_EXT, Z_E2)
# --- porche : platelage de bois, marches, poteau et pieu vus, auvent, poutre LVL du pignon
coupe(fb, R(0, X_RET, Z_PERRON - 8, Z_PERRON))
m = MARCHES_PERRON
hst = Z_PERRON / m["n"]
for i in range(m["n"] - 1):
    coupe(fb, R(m["x1"] - m["giron"] * (i + 1), m["x1"] - m["giron"] * i, Z_PERRON - hst * (i + 1) - 3, Z_PERRON - hst * (i + 1)), lw=35)
vu(fb, R(9.5, 14.5, 0, Z_PERRON - 8))
cache(fb, R(7, 17, -60, 0)); cache(fb, R(0, 24, -68, -60))
av = AUVENT
coupe(fb, R(av["x0"], av["x1"], av["z0"], av["z1"]), lw=50)
fb.bois(0.5, 7.5, Z_E2 - E_PL - 16, Z_E2 - E_PL)                                  # poutre LVL sous le pignon
vu(fb, R(0.5, 5.5, Z_PERRON, av["z0"]))                                           # poteau d'acier vu (y = 41')
fb.line((9, Z_E2 - E_PL), (X_RET, Z_E2 - E_PL), "C-COUPE", lineweight=25)         # sous-face de l'étage au-dessus du porche
# --- murs coupés : fond du porche (porte P01), pignon ouest (F12), est
mur(fb, X_RET, 1, Z_PLANCHER - E_PL, Z_E2, ouv=(Z_PLANCHER, Z_PLANCHER + 84))
z_top_o = z_sous_toit(4.5, Y_B)
mur(fb, 0, 1, Z_E2, z_top_o, ouv=(Z_E2 + 12, Z_E2 + 102))
mur(fb, X_A1, -1, Z_PLANCHER - E_PL, Z_E2)
mur(fb, X_A1, -1, Z_E2, z_sous_toit(X_A1 - 4.5, Y_B))
# --- cloisons coupées
z_pl_b = z_plaf(Y_B)
for xc in (ESC_X0, ESC_X1):
    coupe(fb, R(xc - h, xc + h, Z_PLANCHER, Z_PLAF_RDC), lw=50)
    coupe(fb, R(xc - h, xc + h, Z_DALLE, Z_SOUS_SOLIVES), lw=50)
for xc in (123.0, ESC_X0, ESC_X1, 350.0):
    coupe(fb, R(xc - h, xc + h, Z_E2, z_pl_b), lw=50)
coupe(fb, R(ESC_XM - h, ESC_XM + h, Z_DALLE, Z_E2 + 36), lw=35)                   # mur central de l'escalier
# --- escalier : volées coupées (marches), paliers vus au-delà
TR = lambda x0, x1, z: coupe(fb, R(x0, x1, z - 9, z), lw=35)
e = ESC
i_e = int((Y_B - e["y0"]) // GIRON)
TR(e["xe0"], e["xe1"], Z_PLANCHER + (i_e + 1) * hh_)
z_pal = Z_PLANCHER + 8 * hh_
i_o = int((e["y_pal"] - Y_B) // GIRON)
TR(e["xo0"], e["xo1"], z_pal + (i_o + 1) * hh_)
i_b = int((Y_B - (e["y0"] + GIRON)) // GIRON)
TR(e["xo0"], e["xo1"], Z_PLANCHER - (i_b + 1) * hb_)
z_ps = Z_PLANCHER - 7 * hb_
TR(e["xe0"], e["xe1"], z_ps - (i_o + 1) * hb_)
vu(fb, R(e["xo0"], e["xe1"], z_pal - 9, z_pal))
vu(fb, R(e["xo0"], e["xe1"], z_ps - 9, z_ps))
# --- plafonds, isolant, toiture coupée, fermes vues
for (xa, xb) in ((T_EXT, X_RET), (X_RET + T_EXT, ESC_X0 - h), (ESC_X1 + h, X_A1 - T_EXT)):
    fb.line((xa, Z_PLAF_RDC), (xb, Z_PLAF_RDC), "C-COUPE", lineweight=25)
for (xa, xb) in ((T_EXT, 123 - h), (123 + h, ESC_X0 - h), (ESC_X1 + h, 350 - h), (350 + h, X_A1 - T_EXT)):
    fb.line((xa, z_pl_b), (xb, z_pl_b), "C-COUPE", lineweight=35)
fb.line((ESC_X0 - h, z_pl_b), (ESC_X1 + h, z_pl_b), "C-COUPE", lineweight=35)
fb.motif(R(T_EXT, X_A1 - T_EXT, z_pl_b, z_pl_b + H_ISOL), "C-ISOLANT", "INSUL", 2.6)
fb.poly(R(T_EXT, X_A1 - T_EXT, z_pl_b, z_pl_b + H_ISOL), "C-COUPE", lineweight=18)
zt_b = zu(Y_B)
for x in range(24, int(X_A1 - T_EXT), 24):
    if 186 <= x <= 246:
        vu(fb, R(x - 0.75, x + 0.75, z_pl_b + H_ISOL, z_pl_b + H_ISOL + 8)); vu(fb, R(x - 0.75, x + 0.75, z_pl_b + H_ISOL + 28, zt_b))
    else:
        vu(fb, R(x - 0.75, x + 0.75, z_pl_b + H_ISOL, zt_b))
coupe(fb, R(r["x0"], r["x1"], zt_b, toit_z(r, Y_B)))
vu(fb, R(r["x0"], r["x1"], toit_z(r, Y_B), r["zr"]))                              # partie haute du versant nord, vue
fb.line((r["x0"], r["zr"] - 1.5), (r["x1"], r["zr"] - 1.5), "C-VU")              # chapeau de faîtage
for x_r in (r["x0"], r["x1"] - 1.5):
    fb.poly(R(x_r, x_r + 1.5, zt_b - 8, toit_z(r, Y_B) + 0.5), "C-COUPE", lineweight=35)
fb.text("COMBLES NON HABITABLES (VENTILÉS)", 216, z_pl_b + H_ISOL + 18, 2.8 * K)
# --- mobilier vu
vu(fb, R(300, 396, Z_PLANCHER, Z_PLANCHER + 36))                                  # îlot vu au-delà
vu(fb, R(286, X_A1 - T_EXT, Z_PLANCHER, Z_PLANCHER + 36))
vu(fb, R(286, X_A1 - T_EXT, Z_PLANCHER + 54, Z_PLANCHER + 84))                    # armoires hautes vues
# --- locaux
fb.titre_local("PORCHE", 24, Z_PERRON + 40, 3.0 * K)
fb.titre_local("HALL", 112, Z_PLANCHER + 50, 4.0 * K)
fb.titre_local("CUISINE", 340, Z_PLANCHER + 90, 4.0 * K) if False else None
fb.text("CUISINE", 345, Z_PLANCHER + 92, 3.6 * K, layer="A-TITRES")
fb.titre_local("CHAMBRE 3", 66, Z_E2 + 60, 3.4 * K)
fb.text("PASSAGE", 145, Z_E2 + 60, 2.3 * K, rot=90)
fb.titre_local("S. DE B.", 300, Z_E2 + 40, 3.0 * K)
fb.titre_local("CHAMBRE 2", 388, Z_E2 + 40, 3.0 * K)
fb.titre_local("SOUS-SOL NON FINI", 340, Z_DALLE + 44, 4.0 * K)
fb.text("HAUTEUR LIBRE ENV. 7'-7\"", 340, Z_DALLE + 32, 2.8 * K)
fb.text("ESCALIER", 210, Z_E2 + 54, 2.8 * K)
# --- niveaux et cotes
niveaux(fb, -60, -176, NIV)
niveaux(fb, X_A1 + 40, X_A1 + 156, NIV)
fb.chaine([Z_DALLE, Z_PLANCHER, Z_E2, Z_SABLIERE, r["zr"]], -36, vertical=True, att=-26)
fb.chaine([Z_SEMELLE_BAS, 0, Z_PLANCHER, Z_E2], X_A1 + 22, vertical=True, att=X_A1 + 10)
fb.chaine([0, X_RET, ESC_X0, ESC_X1, X_A1], Z_SEMELLE_BAS - 30, att=Z_SEMELLE_BAS - 2)
for (nom, v) in AXES_X:
    fb.axe(v, Z_SEMELLE_BAS - 4, v, Z_SEMELLE_BAS - 52, nom, r=5.4 * K)
# --- compositions et notes
for (n_, x_, z_, cib) in (("T1", 90, zt_b - 16, (90, zt_b + 2)), ("G1", 300, z_pl_b + 42, (300, z_pl_b + 8)),
                          ("M1", 36, 288, (4, 262)), ("M2", X_A1 + 26, 180, (X_A1 - 3, 180)), ("P1", 60, Z_PLANCHER + 30, (70, Z_PLANCHER - 6)),
                          ("F1", 100, -46, (X_RET + T_FOND + 1.5, -46)), ("D1", 180, Z_DALLE + 16, (180, Z_DALLE - 2)), ("TR", -40, 42, (24, Z_PERRON - 3))):
    bulle(fb, x_, z_, n_, cib)
note(fb, (av["x0"], (av["z0"] + av["z1"]) / 2), -52, av["z1"] + 22, ["AUVENT D'ENTRÉE", "RIVE D'ACIER NOIR"], cote="g")
note(fb, (5, Z_E2 - E_PL - 8), 84, Z_PLANCHER + 92, ["POUTRE LVL SOUS LE PIGNON", "(SELON L'INGÉNIEUR)"])
note(fb, (6, Z_E2 + 70), 30, Z_E2 + 100, ["VITRAGE F12 62\"X90\"", "AVEC OUVRANT INFÉRIEUR"])
fb.titre_vue("COUPE 2 — LONGITUDINALE", "ÉCH. : 3/16\" = 1'-0\"  ·  À 33'-0\" DE LA FACE SUD DE L'AILE, VUE VERS LE NORD", fb.ox - 176, fb.oy + Z_SEMELLE_BAS - 88)
n_, fo_ = folio("A-302")
cadre(Feuille(doc), ["COUPE 2", "LONGITUDINALE"], n_, fo_, "3/16\"=1'-0\"",
      blocs=[bloc_notes(NOTES_C, titre="NOTES :"), bloc_legende_coupes(doc), bloc_diagramme_coupes()])
print("A-302 audit:", sauver(doc, f"{OUT}/A-302_coupe-2.dxf"), "entités:", len(msp))
