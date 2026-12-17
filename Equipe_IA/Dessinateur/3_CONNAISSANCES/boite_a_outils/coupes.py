#!/usr/bin/env python3
"""A-301 — Coupes de bâtiment (transversale 1 et longitudinale 2), dessinées à partir de modele.py.

Coupe 1 : plan vertical x = 20'-0" (salle à manger et cuisine), regard vers l'ouest ; abscisse = y (sud à gauche).
Coupe 2 : plan vertical y = 8'-0" (salon, chambre 2, salle de bain, hall, buanderie, abri), regard vers le nord ;
abscisse = x (ouest à gauche).

Conventions graphiques (noir sur blanc) : éléments coupés en trait fort avec poché gris clair (ossature, planchers,
toitures, cloisons) ; béton coupé en pointillé et trait fort ; éléments vus au-delà du plan de coupe en trait fin ;
éléments cachés en tirets. Niveaux des deux côtés de chaque coupe, cotés depuis le dessus du plancher du
rez-de-chaussée (PL.) et depuis le sol fini (SOL). Compositions types de gamme Économique ; valeurs isolantes à valider
(CCQ, partie 11).
"""
import math
import sys
from feuille import *
from feuille import NOIR, TA, _largeur, _B, _T, _L
from modele import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
msp = doc.modelspace()
GRIS = (0xDA, 0xDA, 0xDA)          # poché des éléments coupés
LW_FORT = 60                       # trait fort des éléments coupés (1/100 mm)
r = TOITS["P"]
zu = lambda y: toit_z(r, y) - TOIT_E            # dessous du versant
X_A, Y_B = 240.0, 96.0                          # plans de coupe 1 et 2
Z_SOUS_SOLIVES = Z_FOND + 1.5                   # dessous des poutrelles (dessus de la lisse d'assise)
Z_POUTRE = Z_SOUS_SOLIVES - 11.875              # dessous de la poutre LVL de 11-7/8"
Z_CE = Z_SABLIERE + 3.5                         # dessus de l'entrait des fermes
H_ISOL = 16.0                                   # épaisseur de laine soufflée (RSI 8,81)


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
    trait et cote PL. / SOL au-delà. liste : (z, libellé, « h » = textes au-dessus ou « b » = au-dessous)."""
    from shapely.geometry import LineString
    gauche = x_sym < x_bat
    for item in liste:
        z, lab, pos = item[:3]
        xs = x_sym + ((item[3] if len(item) > 3 else 0) * (1 if gauche else -1))   # décalage vers le bâtiment
        f.line((x_bat, z), (xs, z), "C-NIVEAUX", linetype="TRAITMIXTE")
        doc._obstacles.append(LineString([f.P(x_bat, z), f.P(xs, z)]))
        symbole_niveau(f, xs, z)
        xt = xs + (5 if gauche else -5)
        al = TA.MIDDLE_LEFT if gauche else TA.MIDDLE_RIGHT
        s = 1 if pos == "h" else -1
        f.text(lab, xt, z + s * 4.0, 3.0 * K, layer="C-NIVEAUX", align=al)
        zs = "±0'-0\"" if abs(z) < 1e-6 else fmt_z(z)
        zp = "±0'-0\"" if abs(z - Z_PLANCHER) < 1e-6 else fmt_z(z - Z_PLANCHER)
        f.text(f"{zs}  (PL. {zp})", xt, z + s * 9.0, 2.8 * K, layer="C-NIVEAUX", align=al)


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
def fondation(f, h0, s, fen=None, drain=False):
    """Mur de fondation F1 (face extérieure h0, s = sens vers l'intérieur), semelle, isolant intérieur, membrane,
    placage de pierre M2, drain français et pierre nette ; fen = (z bas, z haut) d'une fenêtre de sous-sol coupée."""
    hi = h0 + s * T_FOND
    a, b = sorted((h0, hi))
    tr = [(Z_SEMELLE_HAUT, Z_FOND)] if not fen else [(Z_SEMELLE_HAUT, fen[0]), (fen[1], Z_FOND)]
    for (za, zb) in tr:
        beton(f, R(a, b, za, zb))
    if fen:
        vu(f, R(a, b, fen[0], fen[1]))
        m_ = h0 + s * T_FOND / 2
        f.line((m_, fen[0]), (m_, fen[1]), "C-COUPE", lineweight=25)
    sa, sb = sorted((h0 - s * 6, hi + s * 6))
    beton(f, R(sa, sb, Z_SEMELLE_BAS, Z_SEMELLE_HAUT))
    ia, ib = sorted((hi, hi + s * 3.5))                                          # isolant intérieur et ossature
    f.motif(R(ia, ib, Z_DALLE, Z_SOUS_SOLIVES), "C-ISOLANT", "ANSI37", 6.0)
    f.poly(R(ia, ib, Z_DALLE, Z_SOUS_SOLIVES), "C-COUPE", lineweight=25)
    f.line((h0 - s * 0.6, Z_SEMELLE_HAUT), (h0 - s * 0.6, -2), "C-COUPE", lineweight=18)     # membrane de drainage
    pa, pb = sorted((h0, h0 - s * T_PIERRE))                                      # placage de pierre (base)
    f.motif(R(pa, pb, -4, Z_FOND + 2), "C-ISOLANT", "AR-SAND", 1.2)
    f.poly(R(pa, pb, -4, Z_FOND + 2), "C-COUPE", lineweight=35)
    ga, gb = sorted((h0 - s * 6.5, h0 - s * 20))                                  # 12" de pierre nette autour du drain
    f.motif(R(ga, gb, Z_SEMELLE_BAS, Z_SEMELLE_HAUT + 4), "C-REMBLAI", "GRAVEL", 2.5)
    f.poly(R(ga, gb, Z_SEMELLE_BAS, Z_SEMELLE_HAUT + 4), "C-REMBLAI")
    f.msp.add_circle(f.P(h0 - s * 12, Z_SEMELLE_BAS + 2.5), 2.0, dxfattribs={"layer": "C-COUPE", "lineweight": 35})
    ra, rb = sorted((h0 - s * 0.6, h0 - s * 44))                                  # remblai
    f.motif(R(ra, rb, Z_SEMELLE_BAS, -1), "C-REMBLAI", "EARTH", 18)
    la, lb = sorted((h0 + s * 1.0, h0 + s * 6.5))                                 # lisse d'assise 2"x6"
    f.bois(la, lb, Z_FOND, Z_SOUS_SOLIVES)


def mur(f, h0, s, z0, z1, ouv=None, t=T_EXT, ext=True):
    """Mur d'ossature coupé (face extérieure h0, s = sens vers l'intérieur), poché, interrompu par l'ouverture
    ouv = (z seuil, z linteau) ; un trait fin sépare le revêtement et la lame d'air de l'ossature."""
    tr = [(z0, z1)] if not ouv else [(z0, ouv[0]), (ouv[1], z1)]
    a, b = sorted((h0, h0 + s * t))
    for (za, zb) in tr:
        coupe(f, R(a, b, za, zb))
        if ext:
            f.line((h0 + s * 2.5, za), (h0 + s * 2.5, zb), "C-COUPE", lineweight=13)
    if ouv:
        vu(f, R(a, b, ouv[0], ouv[1]))
        for e in (3.0, 4.2):                                                     # vitrage (deux traits)
            f.line((h0 + s * e, ouv[0]), (h0 + s * e, ouv[1]), "A-FENETRES", lineweight=25)


def plancher(f, a, b, z_haut=Z_PLANCHER, z_bas=Z_SOUS_SOLIVES):
    """Plancher P1 coupé : contreplaqué et poutrelles en I (bande pochée)."""
    coupe(f, R(a, b, z_bas, z_haut))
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


def sol(f, a, b):
    f.line((a, 0), (b, 0), "C-SOL")


# ================================================================ COUPE 1 (transversale, x = 20'-0", vers l'ouest)
fa = Feuille(doc, ox=290.0, oy=190.0)
sol(fa, -128, -1.5); sol(fa, PROF + 1.5, PROF + 128)
fondation(fa, 0, 1, fen=Z_FEN_SS, drain=True)                     # fenêtre de sous-sol S (216 à 248) coupée
fondation(fa, PROF, -1)
dalle(fa, T_FOND, PROF - T_FOND)
plancher(fa, 0.0, PROF)
# poutre LVL coupée, colonne d'acier coupée (x = 20'-0") et semelle isolée
fa.bois(POUTRE["y"] - 2.625, POUTRE["y"] + 2.625, Z_POUTRE, Z_SOUS_SOLIVES)
fa.poly(R(POUTRE["y"] - 2.625, POUTRE["y"] + 2.625, Z_POUTRE, Z_SOUS_SOLIVES), "C-COUPE", lineweight=LW_FORT)
colonne(fa, POUTRE["y"], True)
# poutrelle vue au-delà (sous le contreplaqué), fenêtre de sous-sol ouest vue
vu(fa, R(T_FOND, POUTRE["y"] - 2.625, Z_SOUS_SOLIVES, Z_PLANCHER - 0.75))
vu(fa, R(POUTRE["y"] + 2.625, PROF - T_FOND, Z_SOUS_SOLIVES, Z_PLANCHER - 0.75))
# murs S et N coupés (fenêtres 120x90 et 48x36)
mur(fa, 0, 1, Z_PLANCHER, Z_SABLIERE, ouv=(Z_PLANCHER + 12, Z_PLANCHER + 102))
mur(fa, PROF, -1, Z_PLANCHER, Z_SABLIERE, ouv=(Z_PLANCHER + 42, Z_PLANCHER + 78))
# mur ouest vu au-delà : fenêtre 120x90 et porte-patio 72
for (u0, u1, z0, z1) in ((36, 156, Z_PLANCHER + 12, Z_PLANCHER + 102), (168, 240, Z_PLANCHER, Z_PLANCHER + 82)):
    vu(fa, R(u0, u1, z0, z1)); vu(fa, R(u0 + 2.5, u1 - 2.5, z0 + 2.5, z1 - 2.5))
    fa.line(((u0 + u1) / 2, z0 + 2.5), ((u0 + u1) / 2, z1 - 2.5), "C-VU")
# îlot et comptoir de cuisine coupés (mobilier simplifié, 36" de haut)
for (u0, u1) in ((200.0, 236.0), (PROF - T_EXT - 25, PROF - T_EXT)):
    fa.rect(u0, u1, Z_PLANCHER, Z_PLANCHER + 34.5, "A-MOBILIER")
    fa.rect(u0 - 1, u1 + (0 if u1 >= PROF - T_EXT else 1), Z_PLANCHER + 34.5, Z_PLANCHER + 36, "A-MOBILIER")
# plafond (gypse sous fourrures), isolant soufflé, ferme vue au-delà (type Fink), versants coupés
coupe(fa, R(T_EXT, PROF - T_EXT, Z_SABLIERE - 1.25, Z_SABLIERE - 0.5), poche=False, lw=35)
ins = [(T_EXT, Z_SABLIERE)]
for y in range(int(T_EXT), int(PROF - T_EXT) + 1, 4):
    ins.append((float(y), min(Z_SABLIERE + H_ISOL, zu(y) - 3.0)))
ins.append((PROF - T_EXT, Z_SABLIERE))
fa.motif(ins, "C-ISOLANT", "INSUL", 2.6)
fa.poly(ins, "C-COUPE", lineweight=18)
vu(fa, R(0, PROF, Z_SABLIERE, Z_CE))                                            # entrait
for (y0, y1) in ((0, 3.5), (PROF - 3.5, PROF)):                                   # talons
    vu(fa, [(y0, Z_CE), (y0, zu(y0)), (y1, zu(y1)), (y1, Z_CE)], close=False)
for (p, q) in ((PROF / 4, PROF / 2), (3 * PROF / 4, PROF / 2), (PROF / 4, PROF / 8), (3 * PROF / 4, 7 * PROF / 8)):
    fa.line((p, Z_CE), (q, zu(q)), "C-VU")
toit1 = [(r["ys"], toit_z(r, r["ys"])), (r["yr"], r["zr"]), (r["yn"], toit_z(r, r["yn"])), (r["yn"], zu(r["yn"])),
         (r["yr"], r["zr"] - TOIT_E), (r["ys"], zu(r["ys"]))]
coupe(fa, toit1)
for (y0, y1) in ((r["ys"], 0), (PROF, r["yn"])):                                  # soffites perforés
    fa.line((y0, zu(r["ys"])), (y1, zu(r["ys"])), "C-COUPE", lineweight=35)
fa.pente(40, toit_z(r, 40) + 22, 10, 12, 1)
fa.text("AÉRATEUR DE FAÎTE", PROF / 2, r["zr"] + 15, 3.0 * K, layer="C-COMPOSITIONS")
fa.text("VENTILATION 1/300", PROF / 2, r["zr"] + 7.5, 2.8 * K, layer="C-COMPOSITIONS")
# locaux
fa.titre_local("SALLE À MANGER", 96, Z_SABLIERE - 11, 4.4 * K)
fa.titre_local("CUISINE", 262, Z_PLANCHER + 58, 4.4 * K)
fa.titre_local("SOUS-SOL NON FINI", 78, Z_DALLE + 46, 4.4 * K)
fa.text("HAUTEUR LIBRE ENV. 7'-9\"", 78, Z_DALLE + 34, 2.9 * K)
fa.text("SOUS POUTRELLES", 78, Z_DALLE + 26, 2.9 * K)
fa.titre_local("COMBLES", PROF / 2, Z_CE + 58, 4.0 * K)
fa.text("PLAFOND À 10'-0\" ENV.", 204, Z_SABLIERE - 12, 2.9 * K)
# niveaux des deux côtés, cotes verticales et horizontales
NIV = [(r["zr"], "FAÎTAGE", "h"), (Z_SABLIERE, "DESSUS DE LA SABLIÈRE", "h"), (Z_PLANCHER, "DESSUS DU PLANCHER", "h"),
       (Z_FOND, "DESSUS DE LA FONDATION", "b"), (0, "SOL FINI", "h"), (Z_DALLE, "DALLE DU SOUS-SOL", "h"),
       (Z_SEMELLE_HAUT, "DESSUS DE SEMELLE", "b", 8)]
niveaux(fa, -16, -130, NIV)
niveaux(fa, PROF + 16, PROF + 130, NIV)
fa.chaine([Z_SEMELLE_BAS, 0, Z_PLANCHER, Z_SABLIERE], -30, vertical=True, att=-18)
fa.chaine([Z_DALLE, Z_PLANCHER, Z_SABLIERE, r["zr"]], PROF + 30, vertical=True, att=PROF + 18)
fa.chaine([0, POUTRE["y"], PROF], Z_SEMELLE_BAS - 26, att=Z_SEMELLE_BAS - 2)
for (nom, v) in AXES_Y:
    fa.axe(v, Z_SEMELLE_BAS - 4, v, Z_SEMELLE_BAS - 44, nom, r=5.4 * K)
# compositions et notes
for (n_, x_, z_, cib) in (("T1", -40, 230, (20, toit_z(r, 20) - 3)), ("G1", 196, 192, (206, Z_SABLIERE + 8)),
                          ("M1", -56, 128, (4, 128)), ("P1", 262, 14, (262, Z_SOUS_SOLIVES + 4)),
                          ("F1", 34, -44, (T_FOND + 1.5, -44)), ("D1", 236, -44, (236, Z_DALLE - 2))):
    bulle(fa, x_, z_, n_, cib)
note(fa, (POUTRE["y"] + 2.6, Z_POUTRE + 6), 196, -4, ["POUTRE (3) 1-3/4\"X11-7/8\" LVL", "COLONNE D'ACIER AJUSTABLE",
                                                      "SEMELLE ISOLÉE 24\"X24\"X12\""])
note(fa, (-12, Z_SEMELLE_BAS + 4.5), -26, -92, ["DRAIN FRANÇAIS 4\" PERFORÉ", "DANS 12\" DE PIERRE NETTE 3/4\""], cote="g")
note(fa, (250, Z_CE + 21), 238, Z_CE + 92, ["FERMES PRÉFAB. @ 24\" C/C", "(VUE AU-DELÀ)"])
fa.titre_vue("COUPE 1 — TRANSVERSALE", "ÉCH. : 3/16\" = 1'-0\"  ·  À 20'-0\" DU MUR OUEST, VUE VERS L'OUEST",
             fa.ox - 130, fa.oy + Z_SEMELLE_BAS - 80)

# ================================================================ COUPE 2 (longitudinale, y = 8'-0", vers le nord)
fb = Feuille(doc, ox=305.0, oy=715.0)
sol(fb, -262, -1.5); sol(fb, X_ANN1 + 1.5, 866)
fondation(fb, 0, 1)
fondation(fb, X_ANN1, -1)
dalle(fb, T_FOND, X_ANN1 - T_FOND)
plancher(fb, 0.0, X_ANN1)
fb.bois(L_PRINC - 6.75, L_PRINC - 2.25, Z_SOUS_SOLIVES, Z_PLANCHER - 0.75)          # solive triple sous le mur porteur
# poutre LVL et colonnes vues au-delà (y = 13'-0"), semelles isolées cachées
vu(fb, R(T_FOND, X_ANN1 - T_FOND, Z_POUTRE, Z_SOUS_SOLIVES))
for x in COLONNES:
    colonne(fb, x, False)
# escalier du sous-sol en U, vu au-delà (y > 15'-0") : dessiné seulement si modele.py fournit la structure
# ESC_SS["volees"] / ESC_SS["palier"] ; sinon il est omis (l'ancien escalier droit à volée unique est abandonné).
e = ESC_SS
ESC_DESSINE = False
def _cle(d, *noms, defaut=None):
    for n_ in noms:
        if n_ in d:
            return d[n_]
    return defaut
if isinstance(e.get("volees"), (list, tuple)) and e.get("palier"):
    try:
        vol = list(e["volees"])
        n_tot = sum(int(_cle(v, "n_cm", "n", "contremarches")) for v in vol)
        hcm = (Z_PLANCHER - Z_DALLE) / n_tot
        z_haut = Z_PLANCHER
        for k_, v in enumerate(vol):
            n_ = int(_cle(v, "n_cm", "n", "contremarches"))
            vx0, vx1 = float(v["x0"]), float(v["x1"])
            z_bas = z_haut - n_ * hcm
            for (xa_, xb_) in ((vx0, vx0), (vx1, vx1)):                                 # limons (vus)
                for (za_, zb_) in ((z_bas, min(z_haut, Z_POUTRE)), (max(z_bas, Z_SOUS_SOLIVES), z_haut)):
                    if zb_ > za_:
                        fb.line((xa_, za_), (xb_, zb_), "C-VU")
            for i in range(1, n_):                                                      # girons (vus)
                zg = z_haut - i * hcm
                if zg < Z_POUTRE - 1 or zg > Z_SOUS_SOLIVES + 1:
                    fb.line((vx0, zg), (vx1, zg), "C-VU")
            if k_ < len(vol) - 1:                                                       # palier intermédiaire (vu)
                pal = e["palier"]
                fb.rect(float(pal["x0"]), float(pal["x1"]), z_bas - 1.5, z_bas, "C-VU")
            z_haut = z_bas
        ESC_DESSINE = (n_tot, hcm)
    except (KeyError, TypeError, ValueError) as ex:
        print("escalier du sous-sol omis (structure ESC_SS non reconnue) :", ex)
else:
    print("escalier du sous-sol omis : ESC_SS ne contient pas encore « volees » et « palier »")
# murs coupés : ouest (fenêtre 120x90), mur porteur E-PRINC, est de l'annexe ; cloisons coupées
zt = zu(Y_B)                                                                     # dessous du versant au plan de coupe
mur(fb, 0, 1, Z_PLANCHER, zt, ouv=(Z_PLANCHER + 12, Z_PLANCHER + 102))
mur(fb, L_PRINC, -1, Z_PLANCHER, zt, ext=False)
fb.line((L_PRINC - 2.5, Z_TOIT_PLAT), (L_PRINC - 2.5, zt), "C-COUPE", lineweight=13)    # revêtement au-dessus du toit plat
mur(fb, X_ANN1, -1, Z_PLANCHER, Z_SAB_ANNEXE)
for (xc, top) in ((324.0, Z_SABLIERE - 1.25), (444.0, Z_SABLIERE - 1.25), (612.0, Z_SAB_ANNEXE - 1.25)):
    coupe(fb, R(xc - T_INT / 2, xc + T_INT / 2, Z_PLANCHER, top), lw=50)
coupe(fb, R(350.0, 354.5, Z_PLANCHER + 80, Z_SABLIERE - 1.25), lw=50)              # retombée au-dessus des portes coulissantes
vu(fb, R(350.75, 352.0, Z_PLANCHER, Z_PLANCHER + 80)); vu(fb, R(352.5, 353.75, Z_PLANCHER, Z_PLANCHER + 80))
# plafond, isolant soufflé, fermes vues au-delà, versant sud coupé, toiture vue au-delà
coupe(fb, R(T_EXT, L_PRINC - T_EXT, Z_SABLIERE - 1.25, Z_SABLIERE - 0.5), poche=False, lw=35)
fb.motif(R(T_EXT, L_PRINC - T_EXT, Z_SABLIERE, Z_SABLIERE + H_ISOL), "C-ISOLANT", "INSUL", 2.6)
fb.poly(R(T_EXT, L_PRINC - T_EXT, Z_SABLIERE, Z_SABLIERE + H_ISOL), "C-COUPE", lineweight=18)
MASQUE = [(398, 442, Z_SABLIERE + 44, Z_SABLIERE + 60)]                         # réserve autour de « COMBLES »
for x in range(24, int(L_PRINC - T_EXT), 24):
    za = Z_SABLIERE + H_ISOL
    for (m0, m1, mz0, mz1) in MASQUE:
        if m0 <= x <= m1:
            vu(fb, R(x - 0.75, x + 0.75, za, mz0)); za = mz1
    vu(fb, R(x - 0.75, x + 0.75, za, zt))
coupe(fb, R(r["x0"], r["x1"], zt, toit_z(r, Y_B)))
vu(fb, R(r["x0"], r["x1"], toit_z(r, Y_B), r["zr"]))                             # partie haute du versant sud, vue
fb.line((r["x0"], r["zr"] - 1.5), (r["x1"], r["zr"] - 1.5), "C-VU")             # chapeau de faîtage
c = CHEMINEE                                                                     # cheminée vue au-dessus du faîtage
vu(fb, R(c["x0"], c["x1"], r["zr"], c["ztop"])); vu(fb, R(c["x0"] - 2, c["x1"] + 2, c["ztop"], c["ztop"] + 2))
vu(fb, R(c["x0"] + 8, c["x1"] - 8, c["ztop"] + 2, c["ztop"] + 12)); vu(fb, R(c["x0"] + 4, c["x1"] - 4, c["ztop"] + 12, c["ztop"] + 14))
vu(fb, R(POELE["x0"], POELE["x1"], Z_PLANCHER, Z_PLANCHER + 34))                 # poêle vu (volume simplifié)
xc_ = (c["x0"] + c["x1"]) / 2
for dx in (-4, 4):
    fb.line((xc_ + dx, Z_PLANCHER + 34), (xc_ + dx, Z_SABLIERE - 1.25), "C-VU", linetype="TIRETS")
# toit plat de l'annexe et de l'abri : solives vues, pontage et isolant en pente coupés, relevé au mur, bordure
tp = TOITS_PLATS[0]
z_sol = Z_SAB_ANNEXE + 9.25
vu(fb, R(L_PRINC, tp["x1"] - 1.5, Z_SAB_ANNEXE, z_sol))                          # solive 2"x10" vue
coupe(fb, R(L_PRINC, tp["x1"], z_sol, Z_TOIT_PLAT))
fb.motif(R(L_PRINC, tp["x1"], z_sol + 0.625, Z_TOIT_PLAT - 0.5), "C-ISOLANT", "ANSI37", 4)
fb.line((L_PRINC, z_sol + 0.625), (tp["x1"], z_sol + 0.625), "C-COUPE", lineweight=13)
fb.poly([(L_PRINC - 2.5, Z_TOIT_PLAT), (L_PRINC - 2.5, Z_TOIT_PLAT + 8), (L_PRINC - 3.5, Z_TOIT_PLAT + 8)], "C-COUPE",
        close=False, lineweight=35)                                               # relevé de membrane et solin
coupe(fb, R(tp["x1"] - 1.5, tp["x1"], Z_SAB_ANNEXE - 2, Z_TOIT_PLAT + 0.5), poche=False, lw=35)   # bordure de rive
coupe(fb, R(L_PRINC, X_ANN1 - T_EXT, Z_SAB_ANNEXE - 1.25, Z_SAB_ANNEXE - 0.5), poche=False, lw=35)
# abri : poutre LVL coupée, poteau d'acier vu, mur nord vu, gravier, pieu caché
xb_ = X_ABRI1 - 3
fb.bois(xb_ - 2.625, xb_ + 2.625, Z_SAB_ANNEXE - 11.875, Z_SAB_ANNEXE)
fb.poly(R(xb_ - 2.625, xb_ + 2.625, Z_SAB_ANNEXE - 11.875, Z_SAB_ANNEXE), "C-COUPE", lineweight=LW_FORT)
vu(fb, R(xb_ - 2, xb_ + 2, 0, Z_SAB_ANNEXE - 11.875))
vu(fb, R(X_ANN1 + T_PIERRE, xb_ - 2, 0, Z_SAB_ANNEXE), close=True)
cache(fb, R(xb_ - 5, xb_ + 5, Z_SEMELLE_HAUT, 0)); cache(fb, R(xb_ - 12, xb_ + 12, Z_SEMELLE_BAS, Z_SEMELLE_HAUT))
fb.motif(R(X_ANN1 + 1.5, xb_ + 30, -4, 0), "C-REMBLAI", "GRAVEL", 2.5)
# terrasse coupée : platelage et solives, garde-corps de verre, pieu vu et caché
t = TERRASSE
coupe(fb, R(t["x0"], t["x1"] - T_PIERRE, Z_TERRASSE - 10, Z_TERRASSE))
fb.line((t["x0"], Z_TERRASSE - 1), (t["x1"] - T_PIERRE, Z_TERRASSE - 1), "C-COUPE", lineweight=13)
coupe(fb, R(t["x0"] + 1, t["x0"] + 2, Z_TERRASSE, Z_TERRASSE + 36), poche=False, lw=35)
coupe(fb, R(t["x0"], t["x0"] + 3, Z_TERRASSE + 36, Z_TERRASSE + 37.5), poche=False, lw=35)
vu(fb, R(-141, -135, 0, Z_TERRASSE - 10))
cache(fb, R(-143, -133, Z_SEMELLE_HAUT, 0)); cache(fb, R(-150, -126, Z_SEMELLE_BAS, Z_SEMELLE_HAUT))
# locaux
for (nom, x_) in (("SALON / S. À MANGER", 150), ("CH. 2", 397), ("S. DE BAIN", 482), ("HALL", 570), ("BUANDERIE", 650), ("ABRI", 728)):
    fb.titre_local(nom, x_, Z_PLANCHER + 60, 3.8 * K)
fb.text("G.-R.", 338, Z_PLANCHER + 60, 2.8 * K)
fb.titre_local("SOUS-SOL NON FINI", 180, Z_DALLE + 46, 4.4 * K)
fb.titre_local("COMBLES", 420, Z_SABLIERE + 52, 4.0 * K)
fb.titre_local("TERRASSE", -72, Z_TERRASSE + 18, 3.6 * K)
# niveaux, cotes
NIV_G = [(r["zr"], "FAÎTAGE", "h"), (Z_SABLIERE, "DESSUS DE LA SABLIÈRE", "h"), (Z_PLANCHER, "DESSUS DU PLANCHER", "h"),
         (Z_FOND, "DESSUS DE LA FONDATION", "b"), (0, "SOL FINI", "h"), (Z_DALLE, "DALLE DU SOUS-SOL", "h"),
         (Z_SEMELLE_HAUT, "DESSUS DE SEMELLE", "b", 8)]
NIV_D = [(Z_TOIT_PLAT, "DESSUS DU TOIT PLAT", "h"), (Z_SAB_ANNEXE, "SABLIÈRE DE L'ANNEXE", "b"),
         (Z_PLANCHER, "DESSUS DU PLANCHER", "h"), (Z_FOND, "DESSUS DE LA FONDATION", "b"), (0, "SOL FINI", "h"),
         (Z_DALLE, "DALLE DU SOUS-SOL", "h"), (Z_SEMELLE_HAUT, "DESSUS DE SEMELLE", "b", 8)]
niveaux(fb, -150, -262, NIV_G)
niveaux(fb, r_ := X_ABRI1 + 16, 866, NIV_D)
fb.chaine([Z_DALLE, Z_PLANCHER, Z_SABLIERE, r["zr"]], -168, vertical=True, att=-156)
fb.chaine([Z_DALLE, Z_PLANCHER, Z_SAB_ANNEXE], 792, vertical=True, att=X_ABRI1 + 18)
fb.chaine([t["x0"], 0, L_PRINC, X_ANN1, X_ABRI1], Z_SEMELLE_BAS - 26, att=Z_SEMELLE_BAS - 2)
for (nom, v) in AXES_X:
    fb.axe(v, Z_SEMELLE_BAS - 4, v, Z_SEMELLE_BAS - 44, nom, r=5.4 * K)
# compositions et notes
for (n_, x_, z_, cib) in (("T1", 120, 282, (120, toit_z(r, Y_B) - 2)), ("G1", 180, 206, (180, Z_SABLIERE + 10)),
                          ("T2", 636, 178, (636, Z_TOIT_PLAT - 2)), ("TR", -100, 60, (-100, Z_TERRASSE - 3)),
                          ("M1", 40, 152, (5, 152)), ("M2", 720, 18, (X_ANN1 + 0.8, 18)), ("P1", 90, 12, (90, Z_SOUS_SOLIVES + 4)),
                          ("F1", 30, -40, (T_FOND - 3, -40))):
    bulle(fb, x_, z_, n_, cib)
if ESC_DESSINE:
    v0 = ESC_SS["volees"][0]
    po = lambda v: fmt(v).split("'-")[1]                                          # pouces seuls : 7 7/16"
    note(fb, (float(v0["x0"]) + 6, Z_DALLE + 20), 616, -30,
         ["ESCALIER EN U (VU) :", "%d C.M. DE %s" % (ESC_DESSINE[0], po(ESC_DESSINE[1])),
          "GIRON %s" % po(float(_cle(ESC_SS, "giron", defaut=9.25)))])
note(fb, (240 + 1.75, -6), 262, -18, ["POUTRE LVL ET COLONNES", "D'ACIER (VUES AU-DELÀ)"])
note(fb, (504.75, zt - 16), 540, 238, ["FERMES PRÉFAB. @ 24\" C/C", "(VUES AU-DELÀ)"])
note(fb, (L_PRINC - 3, Z_TOIT_PLAT + 6), 552, 196, ["RELEVÉ DE MEMBRANE", "ET SOLIN AU MUR"])
note(fb, (690, Z_TOIT_PLAT - 3), 704, 180, ["SOLIVES 2\"X10\" @ 16\" C/C", "PENTE 1/4\" : 12\" VERS LE NORD"])
note(fb, (xb_ - 2, 56), 756, 44, ["POTEAU D'ACIER", "ET POUTRE LVL"], cote="g")
note(fb, (-142.5, Z_TERRASSE + 30), -128, 98, ["GARDE-CORPS DE", "VERRE 36\""])
note(fb, (c["x1"], c["ztop"] - 8), 330, c["ztop"] - 2, ["CHEMINÉE PRÉFABRIQUÉE (VUE)", "CONDUIT SELON LE FABRICANT"])
note(fb, (-136, -30), -122, -46, ["PIEU DE BÉTON (TUBE 10\")", "SUR SEMELLE 24\"X24\""], cote="d")
fb.titre_vue("COUPE 2 — LONGITUDINALE", "ÉCH. : 3/16\" = 1'-0\"  ·  À 8'-0\" DU MUR SUD, VUE VERS LE NORD",
             fb.ox - 262, fb.oy + Z_SEMELLE_BAS - 80)

# ================================================================ tableau des compositions
COMPO = [
    ("T1  TOIT EN PENTE 10:12", ["BARDEAUX D'ASPHALTE (ÉCONOMIQUE) ; TÔLE", "À JOINTS PINCÉS EN OPTION (GAMME SUP.)",
                                 "MEMBRANE AUTOCOLLANTE AUX AVANT-TOITS", "SOUS-COUCHE SYNTHÉTIQUE",
                                 "OSB 7/16\" SUR FERMES PRÉFAB. @ 24\" C/C"]),
    ("G1  PLAFOND SOUS COMBLES", ["LAINE SOUFFLÉE RSI 8,81 (R-50) MIN.", "DÉFLECTEURS DE VENTILATION AUX TALONS",
                                  "POLYÉTHYLÈNE 6 MIL, FOURRURES 1\"X3\"", "GYPSE 1/2\""]),
    ("M1  MUR EXTÉRIEUR", ["REVÊTEMENT VERTICAL D'ASPECT BOIS 3/4\"", "FOURRURES 1\"X3\" (LAME D'AIR)",
                           "PARE-INTEMPÉRIES ; ISOLANT RIGIDE 1\"", "OSB 7/16\" ; MONTANTS 2\"X6\" @ 16\" C/C",
                           "LAINE RSI 4,23 ; POLYÉTHYLÈNE ; GYPSE 1/2\""]),
    ("M2  PLACAGE DE PIERRE", ["PIERRE DE PLACAGE MANUFACTURÉE SUR", "LATTIS ET MORTIER (BASE ET BUANDERIE)",
                               "OSSATURE IDENTIQUE À M1"]),
    ("T2  TOIT PLAT", ["MEMBRANE ÉLASTOMÈRE 2 PLIS", "PANNEAU DE SUPPORT ; POLYISO. EN PENTE",
                       "CONTREPLAQUÉ 5/8\" ; SOLIVES 2\"X10\" @ 16\"", "PARE-VAPEUR ; GYPSE 1/2\""]),
    ("P1  PLANCHER", ["REVÊTEMENT DE SOL (FINITION)", "CONTREPLAQUÉ 3/4\" COLLÉ-VISSÉ",
                      "POUTRELLES EN I 9-1/2\" @ 16\" C/C"]),
    ("F1  FONDATION", ["BÉTON 25 MPA 8\" ; SEMELLE 20\"X8\"", "MEMBRANE DE DRAINAGE ; DRAIN FRANÇAIS 4\"",
                       "ISOLANT INTÉRIEUR RSI 2,99 MIN."]),
    ("D1  DALLE", ["BÉTON 25 MPA 4\" ; POLYÉTHYLÈNE 6 MIL", "PIERRE CONCASSÉE 0-3/4\" 6\""]),
    ("TR  TERRASSE", ["PLATELAGE SUR SOLIVES 2\"X8\" @ 16\"", "PIEUX DE BÉTON ; GARDE-CORPS DE VERRE 36\""]),
]
x0c, y = 830.0, 520.0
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


def bloc_legende_coupes():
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
                  "NIVEAU : DEPUIS LE SOL FINI (±0'-0\")", "COMPOSITION (VOIR LE TABLEAU)"]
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


cadre(Feuille(doc), ["COUPES DE BÂTIMENT"], "7", "A-301 · 7 DE 9", "3/16\"=1'-0\"",
      blocs=[bloc_notes(["VALEURS ISOLANTES INDICATIVES : À", "VALIDER SELON LA PARTIE 11 DU CCQ", "ET LA ZONE CLIMATIQUE DU TERRAIN.",
             "FERMES ET POUTRES : SELON LE", "FABRICANT (DESSINS SCELLÉS).", "TERRAIN SUPPOSÉ PLAT.",
             "MOBILIER ET POÊLE SIMPLIFIÉS.", "CONCEPTION SCHÉMATIQUE : AUCUN", "CALCUL DE STRUCTURE NI VALIDATION",
             "AU CODE DE CONSTRUCTION."], titre="NOTES :"), bloc_legende_coupes(), bloc_diagramme_coupes()])
err = sauver(doc, f"{OUT}/A-301_coupes.dxf")
print("A-301 audit:", err, "entités:", len(msp))
