#!/usr/bin/env python3
"""Modèle paramétrique de la maison d'exemple « chalet contemporain » (mode conception, d'après une photographie).

Unités : pouces. Origine : coin sud-ouest hors œuvre du corps principal ; x vers l'est, y vers le nord,
z = hauteur au-dessus du sol fini (terrain supposé plat). Aucune donnée n'est relevée sur un plan : toutes les
valeurs sont des choix de conception, à valider par un professionnel avant tout permis ou chantier.
"""

F = 12.0


def ft(a, b=0.0):
    return (a + b / 12.0) * F


# ---------------------------------------------------------------- gabarit
L_PRINC = ft(44)        # corps principal, est-ouest
L_ANNEXE = ft(14)       # annexe à toit plat
L_ABRI = ft(6)          # abri ouvert non chauffé
PROF = ft(26)           # profondeur nord-sud (identique pour les trois volumes : empreinte rectangulaire)
X_ANN0, X_ANN1 = L_PRINC, L_PRINC + L_ANNEXE
X_ABRI1 = X_ANN1 + L_ABRI

# ---------------------------------------------------------------- grille d'axes (commune à toutes les feuilles)
AXES_X = [("1", 0.0), ("2", L_PRINC), ("3", X_ANN1), ("4", X_ABRI1)]      # faces : ouest, mur porteur, annexe, abri
AXES_Y = [("A", 0.0), ("B", PROF / 2), ("C", PROF)]                       # faces sud et nord, poutre centrale

# ---------------------------------------------------------------- niveaux (po au-dessus du sol fini)
Z_SEMELLE_BAS = -74.0    # dessous de semelle (6'-2" sous le sol : hors gel)
Z_SEMELLE_HAUT = -66.0   # dessus de semelle (semelle de 20" x 8")
Z_DALLE = -62.0          # dessus de la dalle du sous-sol (4")
Z_FOND = 30.0            # dessus des murs de fondation (2'-6" hors sol)
Z_PLANCHER = 42.0        # dessus du plancher du RDC : fondation 30 + lisse 1-1/2" + poutrelles 9-1/2" + contreplaqué 3/4" ≈ 42
Z_SABLIERE = 163.0       # dessus de la sablière du corps principal (murs de 10'-1" : plancher + 121")
Z_SAB_ANNEXE = 139.0     # dessus de la sablière de l'annexe (murs de 8'-1")
Z_TOIT_PLAT = 153.0      # dessus de la membrane du toit plat (solives 2"x10" + pontage + isolant en pente)
E_TOIT_PLAT = 14.0       # épaisseur du complexe de toit plat (rive visible)
Z_PERRON = 35.0          # dessus du perron (une contremarche sous le seuil)
Z_TERRASSE = 36.0        # dessus de la terrasse ouest

T_EXT = 9.0              # murs extérieurs (2"x6" + revêtement)
T_INT = 4.5              # cloisons (2"x3" ou 2"x4" + gypse)
T_FOND = 8.0             # murs de fondation en béton
T_PIERRE = 1.5           # placage de pierre (saillie apparente)
PENTE = 10.0 / 12.0      # 10:12, estimée sur la photographie
TOIT_E = 6.0             # épaisseur apparente du versant

# ---------------------------------------------------------------- toiture à pignon du corps principal
# versant : x0, x1 (débords de rive de 6"), ys/yn (débords d'avant-toit de 12"), yr = faîtage, ze = dessus à l'avant-toit
TOITS = {
    "P": dict(x0=-6.0, x1=L_PRINC + 6.0, ys=-12.0, yn=PROF + 12.0, yr=PROF / 2, ze=165.0),
}
for r in TOITS.values():
    r["zr"] = r["ze"] + (r["yr"] - r["ys"]) * PENTE


def toit_z(r, y):
    """Dessus du versant à l'ordonnée y."""
    if y <= r["yr"]:
        return r["ze"] + (y - r["ys"]) * PENTE
    return r["zr"] - (y - r["yr"]) * PENTE


def z_sous_toit(x, y):
    r = TOITS["P"]
    if r["x0"] <= x <= r["x1"] and r["ys"] <= y <= r["yn"]:
        return toit_z(r, y) - TOIT_E
    return Z_SABLIERE


# toits plats (x0, x1, y0, y1) : annexe + abri (débord est de 12" et nord/sud de 12"), auvent d'entrée
TOITS_PLATS = [
    dict(nom="ANNEXE ET ABRI", x0=X_ANN0, x1=X_ABRI1 + 12, y0=-12.0, y1=PROF + 12.0),
    dict(nom="AUVENT", x0=ft(36), x1=ft(51), y0=-ft(6), y1=0.0),
]


# ---------------------------------------------------------------- murs extérieurs
def O(u0, u1, sill, head, kind, tag=""):
    """Ouverture : début, fin le long du mur, seuil et linteau relatifs au plancher, genre, étiquette."""
    return (u0, u1, sill, head, kind, tag)


B, P_ = "A-REV-BOIS", "A-REV-PIERRE"
MURS_EXT = [
    dict(id="S-PRINC", axe="x", a=(0, T_EXT), u=(0, L_PRINC), zb=Z_FOND, zt="toit", rev=B, ins=(0, 1),
         ouv=[O(24, 144, 12, 102, "fen", "120LX90H"), O(180, 300, 12, 102, "fen", "120LX90H"),
              O(354, 402, 36, 84, "fen", "48LX48H"), O(468, 492, 48, 84, "fen", "24LX36H")]),
    dict(id="O-PRINC", axe="y", a=(0, T_EXT), u=(0, PROF), zb=Z_FOND, zt="toit", rev=B, ins=(1, 0),
         ouv=[O(36, 156, 12, 102, "fen", "120LX90H"), O(168, 240, 0, 82, "patio", "PORTE-PATIO 72")]),
    dict(id="N-PRINC", axe="x", a=(PROF - T_EXT, PROF), u=(0, L_PRINC), zb=Z_FOND, zt="toit", rev=B, ins=(0, -1),
         ouv=[O(48, 96, 24, 84, "fen", "48LX60H"), O(210, 258, 42, 78, "fen", "48LX36H"), O(420, 480, 36, 84, "fen", "60LX48H")]),
    dict(id="E-PRINC", axe="y", a=(L_PRINC - T_EXT, L_PRINC), u=(0, PROF), zb=Z_FOND, zt="toit", rev=B, ins=(-1, 0),
         ouv=[O(146.25, 180, 0, 84, "baie", "")], porteur=True),
    dict(id="S-HALL", axe="x", a=(0, T_EXT), u=(X_ANN0, ft(51)), zb=Z_FOND, zt=Z_SAB_ANNEXE, rev=B, ins=(0, 1),
         ouv=[O(546, 582, 0, 80, "porte", "PORTE 36")]),
    dict(id="S-BUAND", axe="x", a=(0, T_EXT), u=(ft(51), X_ANN1), zb=Z_FOND, zt=Z_SAB_ANNEXE, rev=P_, ins=(0, 1),
         ouv=[O(624, 684, 66, 84, "fen", "60LX18H")]),
    dict(id="N-ANNEXE", axe="x", a=(PROF - T_EXT, PROF), u=(X_ANN0, X_ANN1), zb=Z_FOND, zt=Z_SAB_ANNEXE, rev=B, ins=(0, -1),
         ouv=[O(630, 678, 36, 84, "fen", "48LX48H")]),
    dict(id="E-ANNEXE", axe="y", a=(X_ANN1 - T_EXT, X_ANN1), u=(0, PROF), zb=Z_FOND, zt=Z_SAB_ANNEXE, rev=B, ins=(-1, 0),
         ouv=[O(36, 68, 0, 80, "porte", "PORTE 32")]),
]
# mur nord de l'abri (non isolé, sur poutre de rive et pieux de béton)
MUR_ABRI = dict(id="N-ABRI", axe="x", a=(PROF - 6, PROF), u=(X_ANN1, X_ABRI1), zb=0.0, zt=Z_SAB_ANNEXE, rev=B, ouv=[])

# ---------------------------------------------------------------- cloisons (x0, x1, y0, y1) et portes intérieures
h = T_INT / 2
CLOISONS = [
    # séparation pièce de vie / zone des chambres (x = 27'), passage du corridor de y 12' à 15'-6"
    (324 - h, 324 + h, T_EXT, 144), (324 - h, 324 + h, 186, PROF - T_EXT),
    # corridor, côté sud (y = 12')
    (324 + h, 384, 144 - h, 144 + h), (414, 456, 144 - h, 144 + h), (486, L_PRINC - T_EXT, 144 - h, 144 + h),
    # corridor, côté nord (y = 15'-6")
    (324 + h, 384, 186 - h, 186 + h), (414, L_PRINC - T_EXT, 186 - h, 186 + h),
    # chambre 2 / salle de bain (x = 37')
    (444 - h, 444 + h, T_EXT, 144 - h),
    # garde-robe de la chambre 2
    (324 + h, 354.5, 72 - h, 72 + h), (350, 354.5, 72 + h, 84), (350, 354.5, 132, 144 - h),
    # walk-in / chambre principale (x = 31')
    (372 - h, 372 + h, 186 + h, 262), (372 - h, 372 + h, 286, PROF - T_EXT),
    # annexe : hall / buanderie et bureau (x = 51')
    (612 - h, 612 + h, T_EXT, 100), (612 - h, 612 + h, 130, 152.25), (612 - h, 612 + h, 180, PROF - T_EXT),
    # buanderie / bureau (y = 12'-6")
    (612 + h, X_ANN1 - T_EXT, 150 - h, 150 + h),
    # (cage d'escalier en U : murets de 36" au RDC, voir MURETS ; l'ancien placard du hall est supprimé)
]
# portes : (charnière x, y, extrémité fermée x, y, extrémité ouverte x, y)
PORTES_INT = [
    (384, 144, 414, 144, 384, 114),          # chambre 2 (30")
    (456, 144, 486, 144, 456, 114),          # salle de bain (30")
    (414, 186, 384, 186, 414, 216),          # chambre principale (30")
    (372, 286, 372, 262, 396, 286),          # walk-in (24")
    (612, 130, 612, 100, 582, 130),          # buanderie (30")
    (612, 152.25, 612, 180, 640, 152.25),    # bureau (28")
]
COULISSANTES = [(350, 84, 132, "y")]   # (position du rail, début, fin, axe) : garde-robe chambre 2, placard

# ---------------------------------------------------------------- fondations
FOND = [  # murs de béton de 8" (x0, x1, y0, y1)
    (0, X_ANN1, 0, T_FOND), (0, X_ANN1, PROF - T_FOND, PROF), (0, T_FOND, T_FOND, PROF - T_FOND),
    (X_ANN1 - T_FOND, X_ANN1, T_FOND, PROF - T_FOND),
]
FENETRES_SS = [  # (mur, u0, u1) ; z de 8" à 26" au-dessus du sol
    ("S", 48, 80), ("S", 216, 248), ("N", 96, 128), ("N", 420, 452), ("N", 640, 672), ("O", 60, 92), ("E", 110, 142),
]
Z_FEN_SS = (8.0, 26.0)
POUTRE = dict(y=PROF / 2, x0=T_FOND, x1=X_ANN1 - T_FOND, larg=5.25)   # (3) 1-3/4" x 11-7/8" LVL
COLONNES = [120.0, 240.0, 360.0, 480.0, 600.0]                         # colonnes d'acier ajustables sur semelles isolées
SEMELLE_ISOLEE = 24.0
PIEUX = [  # pieux de béton coulés (tubes de carton de 10") : abri, auvent, terrasse
    (765.0, 3.0), (765.0, 156.0), (765.0, 309.0), (730.0, 309.0),
    (438.0, -66.0), (600.0, -66.0),
    (-138.0, 30.0), (-138.0, 156.0), (-138.0, 282.0),
    (528.0, -54.0),                          # perron (second appui : pieu du poteau d'auvent, sous la dalle)
]
# escalier du sous-sol en U (14 contremarches de 7-7/16", girons de 9-1/4") : volée 1 descend vers le nord, palier contre le
# mur de fondation (fini intérieur à y = 299,5), volée 2 redescend vers le sud ; trémie = cage complète au RDC
ESC_SS = dict(x0=X_ANN0, x1=612 - h, y0=180 + h, y1=PROF - T_EXT, n_cm=14, giron=9.25, largeur=39.75,
              volees=[dict(n_cm=7, x0=X_ANN0, x1=570 - h, y_haut=180 + h, y_bas=180 + h + 6 * 9.25, sens="N"),
                      dict(n_cm=7, x0=570 + h, x1=612 - h, y_haut=180 + h + 6 * 9.25, y_bas=180 + h, sens="S")],
                      palier=dict(x0=X_ANN0, x1=612 - h, y0=180 + h + 6 * 9.25, y1=PROF - T_FOND - 4.5))
MURETS = [(570 - h, 612 - h, 180 - h, 180 + h), (570 - h, 570 + h, 180 + h, 180 + h + 6 * 9.25)]   # murets de 36" au RDC
CAGE_SS = [(X_ANN0 - 4.5, X_ANN0, 180 + h, PROF - T_FOND - 4.5), (612 - h, 612 + h, 180 + h, PROF - T_FOND - 4.5),
           (570 - h, 570 + h, 180 + h, 180 + h + 6 * 9.25)]                                    # murs de cage au sous-sol

# ---------------------------------------------------------------- extérieur
PERRON = dict(x0=522.0, x1=606.0, y0=-72.0, y1=0.0)
MARCHES_PERRON = dict(x0=534.0, x1=594.0, y1=-72.0, n=5, giron=10.0)       # descendent vers le sud
TERRASSE = dict(x0=-144.0, x1=0.0, y0=24.0, y1=288.0)
ESC_TERRASSE = dict(x0=-132.0, x1=-84.0, y1=24.0, n=5, giron=10.0)         # descend vers le sud
POTEAUX_AUVENT = [(438.0, -66.0), (600.0, -66.0)]
POTEAUX_ABRI = [(765.0, 3.0), (765.0, 156.0)]
# garde-corps extérieurs (x0, y0, x1, y1, dessus du plancher, hauteur) et mains courantes (x, y_haut, y_bas, z_haut, z_bas)
GARDE_CORPS_PERRON = [(522.0, -72.0, 522.0, 0.0), (606.0, -72.0, 606.0, 0.0), (522.0, -72.0, 534.0, -72.0), (594.0, -72.0, 606.0, -72.0)]
MAINS_COURANTES = [  # 36" au-dessus du nez des marches ; des deux côtés (escaliers de plus de 1100 mm de largeur)
    (535.5, -72.0, -112.0, Z_PERRON, Z_PERRON / 5), (592.5, -72.0, -112.0, Z_PERRON, Z_PERRON / 5),
    (-130.5, 24.0, -16.0, Z_TERRASSE, Z_TERRASSE / 5), (-85.5, 24.0, -16.0, Z_TERRASSE, Z_TERRASSE / 5)]
CHEMINEE = dict(x0=294.0, x1=318.0, y0=190.0, y1=214.0, ztop=334.0)       # cheminée préfabriquée en caisson
POELE = dict(x0=294.0, x1=318.0, y0=190.0, y1=214.0)

MOBILIER = [  # (x0, x1, y0, y1, étiquette)
    (156, 294, PROF - T_EXT - 25, PROF - T_EXT, ""),        # comptoir nord de la cuisine
    (176, 272, 200, 236, "ÎLOT 36x96"),
    (126, 156, PROF - T_EXT - 30, PROF - T_EXT, "RÉFRIG."),
    (204, 276, 54, 96, "TABLE"),
    (40, 120, 214, 248, "SOFA"),
    (459, 519, T_EXT, 39, "BAIN 60x30"),
    (446.25, 468, 50, 98, ""),
    (616.25, 670, T_EXT, 37, "LAV. / SÉCH."),
    (420, 480, 226, PROF - T_EXT, "LIT 60x80"),
    (366, 441.75, 36, 90, "LIT 54x75"),
    (663, X_ANN1 - T_EXT, 190, 250, ""),
]

PIECES = [  # (nom, x pi, y pi)
    ("SALON", 6.5, 11.0), ("SALLE À MANGER", 20.0, 9.5), ("CUISINE", 19.0, 16.0), ("CHAMBRE 2", 33.5, 9.0),
    ("SALLE DE BAIN", 40.85, 9.0), ("CORRIDOR", 41.0, 13.9), ("W.-I.", 29.0, 17.8), ("CHAMBRE PRINC.", 38.0, 18.5), ("HALL", 47.5, 9.0),
    ("BUANDERIE", 52.8, 7.0), ("BUREAU", 53.2, 17.0), ("ABRI", 61.0, 13.0), ("TERRASSE", -6.0, 17.5),
    ("PERRON", 46.5, -2.6),
]

# ---------------------------------------------------------------- superficies brutes (pi²), contrôlées par verif_superficies()
SUP_RDC = (L_PRINC + L_ANNEXE) * PROF / 144.0
SUP_SOUS_SOL = SUP_RDC
SUP_ABRI = L_ABRI * PROF / 144.0
SUP_TOIT_PLAT = sum((t["x1"] - t["x0"]) * (t["y1"] - t["y0"]) for t in TOITS_PLATS) / 144.0


def verif_superficies():
    from shapely.geometry import box
    from shapely.ops import unary_union
    fond = unary_union([box(x0, y0, x1, y1) for (x0, x1, y0, y1) in FOND])
    emp = fond.convex_hull.area / 144.0
    return dict(rdc=SUP_RDC, sous_sol_fondation=emp, abri=SUP_ABRI, toit_plat=SUP_TOIT_PLAT)


if __name__ == "__main__":
    print(verif_superficies(), "faîtage", TOITS["P"]["zr"])
