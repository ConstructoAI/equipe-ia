#!/usr/bin/env python3
"""Modèle paramétrique — PLAN TEST « chalet à pignon » (mode conception, d'après UNE photographie fournie).

Unités : pouces. Origine : coin sud-ouest de l'aile (y = 0, face sud) et plan de la façade principale (x = 0) ;
x vers l'est, y vers le nord, z = hauteur au-dessus du sol fini de référence (±0'-0" au nord du bâtiment).
Le faîtage du corps principal est est-ouest : le pignon principal fait face à l'OUEST, l'aile et la terrasse sont au SUD.
Aucune donnée n'est relevée sur un plan : toutes les valeurs sont estimées sur la photo ou choisies en conception,
à valider par un professionnel avant tout permis ou chantier.
"""

F = 12.0


def ft(a, b=0.0):
    return (a + b / 12.0) * F


# ---------------------------------------------------------------- gabarit
L_PRINC = ft(36)        # corps principal, est-ouest
PROF = ft(30)           # largeur du pignon principal, nord-sud
LARG_AILE = ft(14)      # aile sud, nord-sud
L_AILE = ft(26)         # aile sud, est-ouest (10'-0" de retrait sur la façade principale)
Y_P0, Y_P1 = LARG_AILE, LARG_AILE + PROF        # faces sud et nord du corps principal
Y_MID = Y_P0 + PROF / 2                         # faîtage et poutre centrale
X_A0, X_A1 = L_PRINC - L_AILE, L_PRINC          # faces ouest et est de l'aile
X_RET = 48.0            # profondeur du porche en retrait
Y_RET0, Y_RET1 = 336.0, 519.0                   # vide du porche (nord-sud)

# ---------------------------------------------------------------- grille d'axes (commune à toutes les feuilles)
AXES_X = [("1", 0.0), ("2", X_A0), ("3", 252.0), ("4", L_PRINC)]
AXES_Y = [("A", 0.0), ("B", Y_P0), ("C", Y_MID), ("D", Y_P1)]

# ---------------------------------------------------------------- niveaux (po au-dessus du sol fini de référence)
Z_SEMELLE_BAS = -102.0   # dessous de semelle du corps principal (5'-0" de couverture au point bas de son périmètre)
Z_SEMELLE_HAUT = -94.0   # dessus de semelle (20" x 8")
Z_SEM_AILE_BAS = -130.0  # dessous de semelle de l'aile (gradins : 5'-0" de couverture au sol le plus bas)
Z_SEM_AILE_HAUT = -122.0
Z_DALLE = -80.0          # dessus de la dalle du sous-sol (4")
Z_FOND = 10.0            # dessus des murs de fondation
Z_PLANCHER = 24.0        # dessus du plancher du RDC : fondation 10 + lisse 1-1/2" + poutrelles 11-7/8" + contreplaqué 3/4"
FTF = 112.0              # plancher à plancher RDC / étage (9'-4")
Z_E2 = Z_PLANCHER + FTF  # dessus du plancher de l'étage
H_NAIN = 60.0            # mur nain de l'étage (5'-0")
Z_SABLIERE = Z_E2 + H_NAIN
Z_PERRON = Z_PLANCHER - 7.5   # porche : une contremarche sous le seuil
Z_TERRASSE = Z_PLANCHER - 6.0 # terrasse : 6" sous le seuil de la porte-patio

T_EXT = 9.0              # murs extérieurs (2"x6" + revêtement)
T_INT = 4.5              # cloisons (2"x4" + gypse)
T_FOND = 8.0             # murs de fondation en béton
PENTE = 10.0 / 12.0      # 10:12, estimée sur la photographie
PENTE_A = 5.0 / 12.0     # 5:12, aile (estimée)
TALON = 14.0             # talon des fermes (isolant soufflé jusqu'à la rive)
DEB = 18.0               # débords de toit (18")
TOIT_E = 6.0             # épaisseur apparente du complexe de toit

# ---------------------------------------------------------------- terrain en pente (la photo montre une descente vers le sud)
SOL_PROFIL = [(-400.0, -100.0), (-48.0, -78.0), (0.0, -70.0), (Y_P0, -42.0), (Y_RET0, 0.0), (1000.0, 0.0)]


def z_sol(y):
    """Sol fini à l'ordonnée y (profil nord-sud simplifié, indépendant de x)."""
    pts = SOL_PROFIL
    if y <= pts[0][0]:
        return pts[0][1]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return pts[-1][1]


# ---------------------------------------------------------------- toitures
_Z_RIVE = Z_SABLIERE + TALON + 1.0   # dessus de couverture à l'aplomb de la face extérieure du mur
TOITS = {"P": dict(x0=-DEB, x1=L_PRINC + DEB, ys=Y_P0 - DEB, yn=Y_P1 + DEB, yr=Y_MID, ze=_Z_RIVE - DEB * PENTE)}
for r in TOITS.values():
    r["zr"] = r["ze"] + (r["yr"] - r["ys"]) * PENTE
X_RA = (X_A0 + X_A1) / 2            # faîtage de l'aile (nord-sud)
TOIT_A = dict(xe0=X_A0 - DEB, xe1=X_A1 + DEB, ys=-DEB, xr=X_RA, ze=_Z_RIVE - DEB * PENTE_A)
TOIT_A["zr"] = TOIT_A["ze"] + (X_RA - TOIT_A["xe0"]) * PENTE_A


def toit_z(r, y):
    """Dessus du versant du corps principal à l'ordonnée y."""
    if y <= r["yr"]:
        return r["ze"] + (y - r["ys"]) * PENTE
    return r["zr"] - (y - r["yr"]) * PENTE


def toit_aile_z(x):
    """Dessus du versant de l'aile à l'abscisse x."""
    a = TOIT_A
    if x <= a["xr"]:
        return a["ze"] + (x - a["xe0"]) * PENTE_A
    return a["zr"] - (x - a["xr"]) * PENTE_A


def y_noue(x):
    """Ordonnée de la noue (intersection du versant de l'aile et du versant sud du corps principal) à l'abscisse x."""
    return Y_P0 + (toit_aile_z(x) - _Z_RIVE) / PENTE


def z_sous_toit(x, y):
    """Dessous de la toiture : aile au sud de la face sud du corps principal, corps principal ailleurs."""
    if y < Y_P0 and X_A0 - DEB <= x <= X_A1 + DEB:
        return toit_aile_z(x) - TOIT_E
    r = TOITS["P"]
    if r["x0"] <= x <= r["x1"] and r["ys"] <= y <= r["yn"]:
        return toit_z(r, y) - TOIT_E
    return Z_SABLIERE


# ---------------------------------------------------------------- murs extérieurs (RDC puis étage)
def O(u0, u1, sill, head, kind, tag=""):
    """Ouverture : début, fin le long du mur, seuil et linteau relatifs au plancher du niveau, genre, étiquette."""
    return (u0, u1, sill, head, kind, tag)


B, M = "A-REV-BOIS", "A-REV-METAL"
RDC = dict(zb=Z_FOND, zt=Z_E2, zref=Z_PLANCHER, niv="RDC")
E2 = dict(zb=Z_E2, zt="toit", zref=Z_E2, niv="E2")
MURS_EXT = [
    dict(id="N-RDC", axe="x", a=(Y_P1 - T_EXT, Y_P1), u=(0, L_PRINC), rev=M, ins=(0, -1), **RDC,
         ouv=[O(300, 324, 42, 90, "fen", "24LX48H"), O(348, 372, 42, 90, "fen", "24LX48H")]),
    dict(id="O-RETRAIT", axe="y", a=(X_RET, X_RET + T_EXT), u=(Y_RET0, Y_P1 - T_EXT), rev=B, ins=(1, 0), **RDC,
         ouv=[O(354, 372, 6, 84, "fen", "18LX78H"), O(378, 414, 0, 84, "porte", "PORTE 36")]),
    dict(id="S-RETOUR", axe="x", a=(Y_RET0 - T_EXT, Y_RET0), u=(0, X_RET + T_EXT), rev=M, ins=(0, -1), **RDC, ouv=[]),
    dict(id="O-SUD", axe="y", a=(0, T_EXT), u=(Y_P0, Y_RET0 - T_EXT), rev=B, ins=(1, 0), **RDC,
         ouv=[O(204, 306, 15, 93, "fen", "102LX78H")]),
    dict(id="S-OUEST", axe="x", a=(Y_P0, Y_P0 + T_EXT), u=(T_EXT, X_A0), rev=B, ins=(0, 1), **RDC,
         ouv=[O(36, 84, 36, 84, "fen", "48LX48H")]),
    dict(id="O-AILE", axe="y", a=(X_A0, X_A0 + T_EXT), u=(T_EXT, Y_P0), rev=B, ins=(1, 0), **RDC,
         ouv=[O(36, 132, 0, 80, "patio", "PORTE-PATIO 96")]),
    dict(id="S-AILE", axe="x", a=(0, T_EXT), u=(X_A0, X_A1), rev=M, ins=(0, 1), **RDC,
         ouv=[O(170, 242, 30, 90, "fen", "72LX60H"), O(354, 402, 36, 84, "fen", "48LX48H")]),
    dict(id="E-AILE", axe="y", a=(X_A1 - T_EXT, X_A1), u=(0, Y_P0), rev=M, ins=(-1, 0), **RDC,
         ouv=[O(60, 108, 36, 84, "fen", "48LX48H")]),
    dict(id="E-PRINC", axe="y", a=(L_PRINC - T_EXT, L_PRINC), u=(Y_P0, Y_P1), rev=M, ins=(-1, 0), **RDC,
         ouv=[O(230, 302, 36, 84, "fen", "72LX48H"), O(318, 354, 0, 80, "porte", "PORTE 36"), O(404, 452, 36, 84, "fen", "48LX48H")]),
    dict(id="INT-S", axe="x", a=(Y_P0, Y_P0 + T_EXT), u=(X_A0 + T_EXT, X_A1 - T_EXT), rev="A-MURS-INT", ins=(0, 1), porteur=True, **RDC,
         ouv=[O(150, 270, 0, 84, "baie", "")]),
]
MURS_E2 = [
    dict(id="N-E2", axe="x", a=(Y_P1 - T_EXT, Y_P1), u=(0, L_PRINC), rev=M, ins=(0, -1), **E2, ouv=[]),
    dict(id="O-E2", axe="y", a=(0, T_EXT), u=(Y_P0, Y_P1 - T_EXT), rev=B, ins=(1, 0), **E2,
         ouv=[O(204, 306, 6, 70, "fen", "102LX64H"), O(352, 414, 12, 102, "fen", "62LX90H")]),
    dict(id="S-OUEST-E2", axe="x", a=(Y_P0, Y_P0 + T_EXT), u=(T_EXT, X_A0), rev=B, ins=(0, 1), **E2,
         ouv=[O(40, 88, 18, 54, "fen", "48LX36H")]),
    dict(id="O-AILE-E2", axe="y", a=(X_A0, X_A0 + T_EXT), u=(T_EXT, Y_P0), rev=B, ins=(1, 0), **E2,
         ouv=[O(36, 132, 12, 54, "fen", "96LX42H")]),
    dict(id="S-AILE-E2", axe="x", a=(0, T_EXT), u=(X_A0, X_A1), rev=M, ins=(0, 1), brk=[X_RA], **E2,
         ouv=[O(170, 242, 18, 66, "fen", "72LX48H"), O(354, 402, 18, 66, "fen", "48LX48H")]),
    dict(id="E-AILE-E2", axe="y", a=(X_A1 - T_EXT, X_A1), u=(0, Y_P0), rev=M, ins=(-1, 0), **E2,
         ouv=[O(60, 108, 18, 54, "fen", "48LX36H")]),
    dict(id="E-E2", axe="y", a=(L_PRINC - T_EXT, L_PRINC), u=(Y_P0, Y_P1), rev=M, ins=(-1, 0), **E2,
         ouv=[O(220, 268, 18, 66, "fen", "48LX48H"), O(314, 342, 24, 72, "fen", "28LX48H"), O(404, 452, 24, 72, "fen", "48LX48H")]),
    dict(id="INT-S-E2", axe="x", a=(Y_P0, Y_P0 + T_EXT), u=(X_A0 + T_EXT, X_A1 - T_EXT), rev="A-MURS-INT", ins=(0, 1), porteur=True,
         zb=Z_E2, zt=Z_SABLIERE, zref=Z_E2, niv="E2", ouv=[O(306, 338, 0, 56, "baie", "")]),
]
MENEAUX = {"62LX90H": 1, "24LX48H": 1, "18LX78H": 1}     # vitrages d'un seul tenant (photo)

# ---------------------------------------------------------------- cloisons (x0, x1, y0, y1) et portes intérieures
h = T_INT / 2
ESC_X0, ESC_XM, ESC_X1 = 168.0, 210.0, 252.0            # cage d'escalier : axes des murs et mur central
ESC_Y0, ESC_YN = 352.0, 458.0                           # départ des volées et axe du mur nord de la cage
CLOISONS = [
    # cage d'escalier
    (ESC_X0 - h, ESC_X0 + h, Y_MID, 462), (ESC_X0 - h, ESC_X0 + h, 490, Y_P1 - T_EXT),
    (ESC_X1 - h, ESC_X1 + h, Y_MID, Y_P1 - T_EXT),
    (ESC_X0 + h, ESC_X1 - h, ESC_YN - h, ESC_YN + h),
    (ESC_XM - h, ESC_XM + h, ESC_Y0, 416.75),
    # vestiaire du hall (portes coulissantes de 70 à 150)
    (X_RET + T_EXT, 70, 492 - h, 492 + h), (150, ESC_X0 - h, 492 - h, 492 + h),
    # aile : séjour / bureau (x = 27'-6")
    (330 - h, 330 + h, T_EXT, 118), (330 - h, 330 + h, 148, Y_P0),
]
PORTES_INT = [  # (charnière x, y, extrémité fermée x, y, extrémité ouverte x, y)
    (ESC_X0, 490, ESC_X0, 462, ESC_X0 + 28, 490),          # salle d'eau (28")
    (330, 118, 330, 148, 360, 118),                        # bureau (30")
]
COULISSANTES = [(492, 70, 150, "x")]                       # (rail, début, fin, axe) : vestiaire
FERMETURES_RDC = [  # (x0, x1, y0, y1) lignes fictives pour le calcul des aires : baies et passages sans porte
    (X_RET + T_EXT, ESC_X0, Y_MID - 2, Y_MID + 2),         # hall / salon
    (ESC_X0, ESC_X1, Y_MID, ESC_Y0),                       # départ de l'escalier
    (150.0, 270.0, Y_P0, Y_P0 + T_EXT),                    # baie B01 (salon / séjour)
]
CLOISONS_E2 = [
    # cage d'escalier
    (ESC_X0 - h, ESC_X0 + h, Y_MID, 462), (ESC_X0 - h, ESC_X0 + h, 490, Y_P1 - T_EXT),
    (ESC_X1 - h, ESC_X1 + h, Y_MID, Y_P1 - T_EXT),
    (ESC_X0 + h, ESC_X1 - h, ESC_YN - h, ESC_YN + h),
    # chambre 3 : limite sud, limite est, garde-robe au nord (portes coulissantes de 20 à 100)
    (T_EXT, 125.25, Y_MID - h, Y_MID + h), (123 - h, 123 + h, Y_MID + h, 400), (123 - h, 123 + h, 430, Y_P1 - T_EXT),
    (T_EXT, 20, 488 - h, 488 + h), (100, 123 - h, 488 - h, 488 + h),
    # corridor : extrémité ouest
    (123 - h, 123 + h, 308 + h, Y_MID - h),
    # limite nord de la chambre principale et de sa salle de bain (y = 25'-8") ; garde-robe à portes coulissantes (20 à 110)
    (T_EXT, 20, 308 - h, 308 + h), (110, 170, 308 - h, 308 + h), (200, 300 + h, 308 - h, 308 + h),
    # chambre principale / salle de bain (x = 17'-4")
    (208 - h, 208 + h, Y_P0 + T_EXT, 195), (208 - h, 208 + h, 225, 308 - h),
    # salle de bain / passage vers la salle familiale (x = 25')
    (300 - h, 300 + h, Y_P0 + T_EXT, 308 - h),
    # passage / bureau (x = 28'-8")
    (344 - h, 344 + h, Y_P0 + T_EXT, 270), (344 - h, 344 + h, 300, 308 + h), (344 + h, L_PRINC - T_EXT, 308 - h, 308 + h),
    # limite nord du corridor (y = 29') : salle de bain commune et chambre 2
    (ESC_X1 + h, 262, Y_MID - h, Y_MID + h), (292, 372, Y_MID - h, Y_MID + h), (402, L_PRINC - T_EXT, Y_MID - h, Y_MID + h),
    # salle de bain commune
    (ESC_X1 + h, 350 + h, 412 - h, 412 + h), (350 - h, 350 + h, Y_MID + h, 412 - h),
    # garde-robe de la chambre 2 (portes coulissantes de 426 à 506)
    (283 - h, 283 + h, 412 + h, 426), (283 - h, 283 + h, 506, Y_P1 - T_EXT),
]
PORTES_E2 = [
    (ESC_X0, 490, ESC_X0, 462, ESC_X0 + 28, 490),          # buanderie (28")
    (123, 430, 123, 400, 93, 430),                         # chambre 3 (30")
    (200, 308, 170, 308, 200, 278),                        # chambre principale (30")
    (208, 225, 208, 195, 238, 225),                        # salle de bain principale (30")
    (344, 300, 344, 270, 374, 300),                        # bureau (30")
    (262, Y_MID, 292, Y_MID, 262, Y_MID + 30),             # salle de bain commune (30")
    (402, Y_MID, 372, Y_MID, 402, Y_MID + 30),             # chambre 2 (30")
]
COULISSANTES_E2 = [(488, 20, 100, "x"), (308, 20, 110, "x"), (283, 426, 506, "y")]
MURETS_E2 = [(ESC_XM - h, ESC_XM + h, ESC_Y0, 416.75), (ESC_XM + h, ESC_X1 - h, ESC_Y0 - h, ESC_Y0 + h)]   # garde-corps pleins 36"
FERMETURES_E2 = [
    (ESC_X0, ESC_X1, Y_MID - 2, ESC_Y0),                   # départ de l'escalier
    (306.0, 338.0, Y_P0, Y_P0 + T_EXT),                    # baie B02 (passage / salle familiale)
]

# ---------------------------------------------------------------- fondations
FOND = [  # murs de béton de 8" (x0, x1, y0, y1)
    (X_A0, X_A1, 0, T_FOND),                                # sud de l'aile
    (X_A0, X_A0 + T_FOND, T_FOND, Y_P0),                    # ouest de l'aile
    (X_A1 - T_FOND, X_A1, T_FOND, Y_P1 - T_FOND),           # est de l'aile et du corps principal
    (0, X_A0 + T_FOND, Y_P0, Y_P0 + T_FOND),                # sud du corps principal, partie ouest
    (X_A0 + T_FOND, X_A1 - T_FOND, Y_P0, Y_P0 + T_FOND),    # mur intérieur corps principal / aile
    (0, T_FOND, Y_P0 + T_FOND, Y_RET0),                     # ouest, partie sud
    (0, X_RET + T_FOND, Y_RET0, Y_RET0 + T_FOND),           # retour sud du porche
    (X_RET, X_RET + T_FOND, Y_RET0 + T_FOND, Y_P1 - T_FOND),  # fond du porche
    (0, X_A1, Y_P1 - T_FOND, Y_P1),                         # nord, jusqu'à la façade (mur en aile du porche)
]
PORTE_SS = (240.0, 276.0)                                  # baie 36" du mur intérieur de béton (x)
FENETRES_SS = [  # (mur, u0, u1, z bas, z haut) : z au-dessus du sol de référence
    ("S", 170, 218, -44, 2), ("S", 354, 402, -44, 2),      # face sud de l'aile (sol à -5'-10")
    ("E", 60, 108, -28, 2),                                # est de l'aile
    ("O", 222, 258, -14, 8),                               # ouest du corps principal (sol à -2'-0" environ)
    ("E", 220, 256, -14, 8),                               # est du corps principal (sol à -2'-0" environ)
]
POUTRE = dict(y=Y_MID, x0=X_RET + T_FOND, x1=X_A1 - T_FOND, larg=5.25)   # (3) 1-3/4" x 11-7/8" LVL
COLONNES = [168.0, 272.0, 380.0]                           # colonnes d'acier ajustables sur semelles isolées
SEMELLE_ISOLEE = 24.0
PIEUX = [  # pieux de béton coulés (tubes de 10") : terrasse, porche, perron arrière
    (6.0, -42.0), (6.0, 63.0), (114.0, -42.0),             # terrasse
    (3.0, 492.0), (12.0, 428.0),                           # poteau et poutre de rive du porche
    (470.0, 318.0), (470.0, 354.0),                        # perron arrière
]
POTEAUX_TERRASSE = [(6.0, -42.0), (6.0, 63.0), (114.0, -42.0)]
POTEAUX_AUVENT = [(3.0, 492.0)]
# escalier en U superposé (RDC-étage : 8 + 7 contremarches ; sous-sol-RDC : 7 + 7) : volée ouest et volée est, palier au nord
GIRON = 9.25
LARG_VOLEE = ESC_XM - h - (ESC_X0 + h)
ESC = dict(xo0=ESC_X0 + h, xo1=ESC_XM - h, xe0=ESC_XM + h, xe1=ESC_X1 - h, y0=ESC_Y0, y_pal=ESC_Y0 + 7 * GIRON, y_n=ESC_YN - h,
           n_haut=15, n_bas=14, h_haut=FTF / 15.0, h_bas=(Z_PLANCHER - Z_DALLE) / 14.0)
CAGE_SS = [(ESC_X0 - h, ESC_X0 + h, ESC_Y0 - h, ESC_YN + h), (ESC_X1 - h, ESC_X1 + h, ESC_Y0 - h, ESC_YN + h),
           (ESC_X0 + h, ESC_X1 - h, ESC_YN - h, ESC_YN + h), (ESC_XM - h, ESC_XM + h, ESC_Y0, 416.75)]

# ---------------------------------------------------------------- extérieur
PERRON = dict(x0=0.0, x1=X_RET, y0=Y_RET0, y1=Y_RET1)      # porche de bois, en retrait sous l'étage
MARCHES_PERRON = dict(x1=0.0, y0=352.0, y1=504.0, n=3, giron=11.0)   # descendent vers l'ouest (3 c.m. : ni garde-corps ni main courante)
AUVENT = dict(x0=-30.0, x1=0.0, y0=319.0, y1=Y_P1, z0=Z_PLANCHER + 94.0, z1=Z_E2)
AUVENT_AILE = dict(x0=X_A0 - 24.0, x1=X_A0, y0=0.0, y1=Y_P0, z0=Z_PLANCHER + 98.0, z1=Z_PLANCHER + 108.0)
TERRASSE = dict(x0=0.0, x1=X_A0, y0=-48.0, y1=Y_P0)
H_GC = 42.0                                                # garde-corps : chute > 5'-11" au sud (CCQ 9.8.8)
GARDE_CORPS_T = [(2.0, -46.0, 2.0, Y_P0), (2.0, -46.0, X_A0 - 2, -46.0), (X_A0 - 2, -46.0, X_A0 - 2, 0.0)]
PERRON_E = dict(x0=L_PRINC, x1=L_PRINC + 42.0, y0=306.0, y1=366.0)     # perron arrière de bois
MARCHES_E = dict(x0=L_PRINC + 42.0, y0=312.0, y1=360.0, n=3, giron=11.0)
CHEMINEE = dict(x0=X_RA, x1=X_RA + 36.0, y0=48.0, y1=84.0, ztop=TOIT_A["zr"] + 44.0)   # caisson revêtu de pierre (photo)
POELE = dict(x0=X_RA, x1=X_RA + 36.0, y0=48.0, y1=84.0)
BANDES = [  # (calque, x0, x1, y0, y1, z0, z1) : parements d'acier noir de la façade principale (photo)
    (M, -1.5, 0.0, Y_P0, Y_P0 + 16.0, Z_FOND, Z_SABLIERE + 1.0),       # colonne, angle sud-ouest
    (M, -1.5, 0.0, Y_P0 + 16.0, Y_RET0 - 17.0, Z_PLANCHER + 93.0, Z_E2 + 6.0),   # bandeau entre les fenêtres
    (M, -1.5, 0.0, Y_RET0 - 17.0, Y_RET0, Z_FOND, Z_PLANCHER + 94.0),  # pilastre sud du porche
    (M, X_A0 - 1.5, X_A0, 0.0, 8.0, Z_FOND, Z_SABLIERE + 2.0),         # colonne de l'aile
]

PIECES_RDC = [  # (nom, x pi, y pi)
    ("SALON", 7.5, 20.0), ("SALLE À MANGER", 26.0, 20.0), ("CUISINE", 28.5, 33.0), ("HALL", 9.2, 34.0),
    ("ESCALIER", 17.5, 36.3), ("SALLE D'EAU", 16.0, 40.6), ("VESTIAIRE", 9.2, 42.2), ("SÉJOUR", 15.8, 11.0), ("BUREAU", 31.5, 7.0),
]
PIECES_E2 = [
    ("CHAMBRE PRINC.", 9.0, 19.5), ("G.-R. PRINC.", 5.5, 27.3), ("S. DE B. PRINC.", 22.2, 21.0), ("CORRIDOR", 13.0, 27.5),
    ("BUREAU 2", 32.3, 19.0), ("CHAMBRE 3", 5.0, 34.5), ("G.-R. CH. 3", 5.0, 42.0), ("ESCALIER", 17.5, 36.3), ("BUANDERIE", 17.5, 40.5),
    ("S. DE B.", 25.0, 30.9), ("CHAMBRE 2", 30.0, 37.5), ("G.-R. CH. 2", 22.25, 39.0), ("SALLE FAMILIALE", 15.0, 9.0),
]

# ---------------------------------------------------------------- superficies brutes (pi²)
_A_PRINC = L_PRINC * PROF / 144.0
_A_AILE = L_AILE * LARG_AILE / 144.0
_A_PORCHE = X_RET * (Y_P1 - Y_RET0) / 144.0                # porche et mur en aile : vide au RDC et au sous-sol
SUP_RDC = _A_PRINC + _A_AILE - _A_PORCHE
SUP_ETAGE = _A_PRINC + _A_AILE
SUP_SOUS_SOL = SUP_RDC
SUP_TERRASSE = (TERRASSE["x1"] - TERRASSE["x0"]) * (TERRASSE["y1"] - TERRASSE["y0"]) / 144.0


def enveloppe(niveau="RDC"):
    """Polygone extérieur chauffé d'un niveau (shapely)."""
    from shapely.geometry import box as _b
    from shapely.ops import unary_union as _u
    p = _u([_b(0, Y_P0, L_PRINC, Y_P1), _b(X_A0, 0, X_A1, Y_P0)])
    return p if niveau == "E2" else p.difference(_b(-1, Y_RET0, X_RET, Y_P1 + 1))


def verif_superficies():
    return dict(rdc=SUP_RDC, rdc_geom=enveloppe("RDC").area / 144.0, etage=SUP_ETAGE, etage_geom=enveloppe("E2").area / 144.0,
                terrasse=SUP_TERRASSE)


if __name__ == "__main__":
    print(verif_superficies(), "faîtage", TOITS["P"]["zr"], "faîtage aile", TOIT_A["zr"], "chem", CHEMINEE["ztop"])
