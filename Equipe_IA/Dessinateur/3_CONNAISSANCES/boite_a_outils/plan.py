#!/usr/bin/env python3
"""A-101 — Plan du rez-de-chaussée (style feuille de permis), dessiné à partir de modele.py."""
import math, sys
from shapely.geometry import box
from shapely.ops import unary_union
from feuille import *
from feuille import TA
from modele import *
from nomenclature import ouvertures, pieces

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
f = Feuille(doc, ox=292.0, oy=448.0)
msp = f.msp


def en_xy(axe, a0, a1, u0, u1):
    return (u0, u1, a0, a1) if axe == "x" else (a0, a1, u0, u1)


def pleins(spec):
    (u0, u1) = spec["u"]
    out, u = [], u0
    for (o0, o1, *_r) in sorted(spec["ouv"]):
        if o0 > u:
            out.append((u, o0))
        u = max(u, o1)
    if u < u1:
        out.append((u, u1))
    return out


def contour(geom, layer):
    for g in (list(geom.geoms) if hasattr(geom, "geoms") else [geom]):
        if g.is_empty or g.geom_type != "Polygon":
            continue
        f.poly(list(g.exterior.coords)[:-1], layer)
        for r in g.interiors:
            f.poly(list(r.coords)[:-1], layer)


# ---------------------------------------------------------------- murs : double trait (extérieurs forts, cloisons moyennes)
EXT = []
for spec in MURS_EXT + [MUR_ABRI]:
    axe, (a0, a1) = spec["axe"], spec["a"]
    for s0, s1 in pleins(spec):
        x0, x1, y0, y1 = en_xy(axe, a0, a1, s0, s1)
        EXT.append(box(x0, y0, x1, y1))
ext = unary_union(EXT)
inte = unary_union([box(x0, y0, x1, y1) for (x0, x1, y0, y1) in CLOISONS]).difference(ext)
contour(ext, "A-MURS-EXT")
contour(inte, "A-MURS-INT")
# mur porteur E-PRINC : hachure de la légende de structure
seg = box(L_PRINC - T_EXT, 0, L_PRINC, PROF).intersection(ext)
for g in (list(seg.geoms) if hasattr(seg, "geoms") else [seg]):
    if g.geom_type == "Polygon":
        f.motif(list(g.exterior.coords)[:-1], "A-MURS-INT", "ANSI37", 14)

# ---------------------------------------------------------------- ouvertures
for spec in MURS_EXT:
    axe, (a0, a1) = spec["axe"], spec["a"]
    ix, iy = spec["ins"]
    ext_face = a0 if (iy == 1 or ix == 1) else a1        # face extérieure du mur
    sgn_out = -1 if (iy == 1 or ix == 1) else 1
    for (o0, o1, sill, head, kind, tag) in spec["ouv"]:
        def seg(ua, aa, ub, ab, layer, **kw):
            if axe == "x":
                f.line((ua, aa), (ub, ab), layer, **kw)
            else:
                f.line((aa, ua), (ab, ub), layer, **kw)
        def rct(ua, ub, aa, ab, layer):
            if axe == "x":
                f.rect(ua, ub, min(aa, ab), max(aa, ab), layer)
            else:
                f.rect(min(aa, ab), max(aa, ab), ua, ub, layer)
        am = (a0 + a1) / 2
        if kind in ("fen", "patio"):
            rct(o0, o1, am - 2.0, am + 2.0, "A-FENETRES")                 # cadre
            seg(o0, am, o1, am, "A-FENETRES")                              # vitrage
            rct(o0 - 1.5, o1 + 1.5, ext_face, ext_face + sgn_out * 1.6, "A-FENETRES")   # allège extérieure
            if kind == "patio":
                c = (o0 + o1) / 2
                seg(o0, am - 1.0, c + 2, am - 1.0, "A-FENETRES"); seg(c - 2, am + 1.0, o1, am + 1.0, "A-FENETRES")
        elif kind == "porte":
            rct(o0 - 1.5, o1 + 1.5, ext_face, ext_face + sgn_out * 2.0, "A-PORTES")     # seuil
        x0, x1, y0, y1 = en_xy(axe, a0, a1, o0, o1)
        if tag and kind not in ("porte", "patio"):
            tx = (x0 + x1) / 2 - ix * 17
            ty = (y0 + y1) / 2 - iy * 17
            f.text(tag.replace("LX", "Lx"), tx, ty, 3.3 * K, rot=90 if axe == "y" else 0)

f.porte(582, T_EXT, 546, T_EXT, 582, T_EXT + 36)
f.text("PORTE 36\"", 564, -14, 3.3 * K)
f.porte(X_ANN1 - T_EXT, 68, X_ANN1 - T_EXT, 36, X_ANN1 - T_EXT - 32, 68)
f.text("PORTE 32\"", X_ANN1 + 13, 52, 3.3 * K, rot=90)
for (hx, hy, cx, cy, ox_, oy_) in PORTES_INT:
    f.porte(hx, hy, cx, cy, ox_, oy_)

# ---------------------------------------------------------------- repères des ouvertures (renvoi au tableau A-401)
POS_REP = {"P01": (594, -13), "P02": (-30, 204), "P03": (722, 52), "P10": (364, 108), "B01": (536, 160), "P09": (600, 158),
           "P07": (404, 274)}
for o in ouvertures():
    if o["niveau"] != "REZ-DE-CHAUSSÉE":
        continue
    if o["rep"] in POS_REP:
        x_, y_ = POS_REP[o["rep"]]
    elif o.get("charniere"):
        hx, hy, cx, cy, ox_, oy_ = o["charniere"]
        L_ = math.hypot(ox_ - hx, oy_ - hy)                 # du côté opposé au battant, au milieu de la baie
        x_ = (hx + cx) / 2 - (ox_ - hx) / L_ * 12
        y_ = (hy + cy) / 2 - (oy_ - hy) / L_ * 12
    else:
        ix, iy = o["ins"]
        x_ = o["centre"][0] - ix * 31
        y_ = o["centre"][1] - iy * 31
    f.repere(x_, y_, o["rep"])
for (c, a, b, axe) in COULISSANTES:               # portes coulissantes (deux vantaux décalés)
    m_ = (a + b) / 2
    if axe == "y":
        f.rect(c - 2.4, c - 1.0, a, m_ + 2, "A-PORTES"); f.rect(c + 1.0, c + 2.4, m_ - 2, b, "A-PORTES")
    else:
        f.rect(a, m_ + 2, c - 2.4, c - 1.0, "A-PORTES"); f.rect(m_ - 2, b, c + 1.0, c + 2.4, "A-PORTES")
f.text("PORTE-PATIO 72\"Lx82\"H", -16, 204, 3.3 * K, rot=90)

# ---------------------------------------------------------------- cuisine : armoires, comptoir, appareils
yn = PROF - T_EXT
f.rect(156, 294, yn - 25, yn, "A-MOBILIER")                                    # armoires basses et comptoir
f.line((156, yn - 12), (294, yn - 12), "A-MOBILIER", linetype="TIRETS")        # armoires hautes (au-dessus)
f.rect(126, 156, yn - 30, yn, "A-MOBILIER"); f.text("FRIGO", 141, yn - 15, 3.0 * K)
f.rect(166, 196, yn - 24, yn - 1, "A-MOBILIER"); f.text("CUIS.", 181, yn - 30, 2.8 * K)
for (cx, cy) in ((174, yn - 8), (188, yn - 8), (174, yn - 18), (188, yn - 18)):
    msp.add_circle(f.P(cx, cy), 4.0, dxfattribs={"layer": "A-MOBILIER"})
f.rect(217, 251, yn - 20, yn - 3, "A-MOBILIER"); f.line((234, yn - 20), (234, yn - 3), "A-MOBILIER")   # évier double
msp.add_circle(f.P(234, yn - 1.5), 1.2, dxfattribs={"layer": "A-MOBILIER"})
f.rect(251, 275, yn - 24, yn - 1, "A-MOBILIER"); f.line((251, yn - 24), (275, yn - 1), "A-MOBILIER"); f.line((251, yn - 1), (275, yn - 24), "A-MOBILIER")
f.text("L-V", 263, yn - 30, 2.8 * K)
f.rect(176, 272, 200, 236, "A-MOBILIER"); f.text("ÎLOT", 224, 222, 3.0 * K); f.text("36\"X96\"", 224, 213, 3.0 * K)
f.line((176, 230), (272, 230), "A-MOBILIER", linetype="TIRETS")
c = CHEMINEE
f.rect(c["x0"], c["x1"], c["y0"], c["y1"], "A-EXTERIEUR")
msp.add_circle(f.P((c["x0"] + c["x1"]) / 2, (c["y0"] + c["y1"]) / 2), 4.5, dxfattribs={"layer": "A-EXTERIEUR"})
f.rect(c["x0"] - 6, c["x1"] + 3, c["y0"] - 16, c["y0"], "A-EXTERIEUR", linetype="TIRETS")
f.text("POÊLE", (c["x0"] + c["x1"]) / 2, c["y0"] - 8, 3.0 * K)
f.text("DÉGAGEMENTS", 303, c["y1"] + 16, 2.5 * K); f.text("SELON FABRICANT", 303, c["y1"] + 9.5, 2.5 * K)

# ---------------------------------------------------------------- salle de bain, buanderie, rangements
f.rect(459, 519, T_EXT, 39, "A-MOBILIER")                                       # baignoire 60x30
f.rect(463, 515, 13, 35, "A-MOBILIER")
msp.add_circle(f.P(510, 24), 1.5, dxfattribs={"layer": "A-MOBILIER"})
f.text("BAIN", 489, 45, 2.8 * K)
f.rect(509, 519, 64, 88, "A-MOBILIER")
msp.add_ellipse(f.P(499, 76), major_axis=(10, 0, 0), ratio=0.65, dxfattribs={"layer": "A-MOBILIER"})
f.rect(446.25, 468, 50, 98, "A-MOBILIER")
msp.add_ellipse(f.P(457, 74), major_axis=(0, 8, 0), ratio=0.7, dxfattribs={"layer": "A-MOBILIER"})
f.text("VANITÉ", 457, 104, 2.6 * K)
for (x0_, nom) in ((616.25, "LAV."), (643.25, "SÉCH.")):
    f.rect(x0_, x0_ + 27, T_EXT, T_EXT + 27, "A-MOBILIER")
    msp.add_circle(f.P(x0_ + 13.5, T_EXT + 13.5), 9.5, dxfattribs={"layer": "A-MOBILIER"})
    f.text(nom, x0_ + 13.5, T_EXT + 13.5, 2.4 * K)
f.rect(670, X_ANN1 - T_EXT, 82, 140, "A-MOBILIER"); f.text("BANC", 678.5, 111, 2.6 * K, rot=90)
f.line((328, 190), (328, 303), "A-MOBILIER", linetype="TIRETS"); f.line((332, 190), (332, 303), "A-MOBILIER")
f.text("TRINGLE ET TABLETTE", 339, 268, 2.5 * K, rot=90)
f.line((330, 76), (330, 139), "A-MOBILIER", linetype="TIRETS"); f.line((334, 76), (334, 139), "A-MOBILIER")

f.rect(663, X_ANN1 - T_EXT, 190, 250, "A-MOBILIER"); f.text("COMPTOIR DE TRAVAIL", 675, 220, 2.5 * K, rot=90)
f.detecteur(440, 160)
f.detecteur(556, 120)

# ---------------------------------------------------------------- escalier du sous-sol (descend vers le nord)
from plan_geom import escalier_u
escalier_u(f, "rdc", K)
for (x0_, x1_, y0_, y1_) in MURETS:                          # murets de 36" autour de la trémie
    f.rect(x0_, x1_, y0_, y1_, "A-MURS-INT")
f.text("MURET 36\"", 588, 172, 2.4 * K)

# ---------------------------------------------------------------- extérieur : perron, terrasse, poteaux, poutres LVL
p = PERRON
f.rect(p["x0"], p["x1"], p["y0"], p["y1"], "A-EXTERIEUR")
m = MARCHES_PERRON
for i in range(m["n"] - 1):
    f.rect(m["x0"], m["x1"], m["y1"] - m["giron"] * (i + 1), m["y1"] - m["giron"] * i, "A-EXTERIEUR")
f.text("5 C.M.", (m["x0"] + m["x1"]) / 2, m["y1"] - 48, 2.8 * K)
for (x0_, y0_, x1_, y1_) in GARDE_CORPS_PERRON:                # garde-corps 36" du perron
    f.rect(min(x0_, x1_) - 0.75, max(x0_, x1_) + 0.75, min(y0_, y1_) - 0.75, max(y0_, y1_) + 0.75, "A-EXTERIEUR")
for (x_, yh_, yb_, zh_, zb_) in MAINS_COURANTES:                 # mains courantes des escaliers extérieurs
    f.line((x_, yh_), (x_, yb_), "A-EXTERIEUR", lineweight=35)
f.text("G.-C. 36\"", 513, -36, 2.4 * K)
f.text("M.C. DES DEUX CÔTÉS", (m["x0"] + m["x1"]) / 2, m["y1"] - 56, 2.4 * K)
f.titre_local("PERRON", 564, -34, 4.0 * K)
t = TERRASSE
f.rect(t["x0"], t["x1"], t["y0"], t["y1"], "A-EXTERIEUR")
f.rect(t["x0"] + 1.5, t["x1"], t["y0"] + 1.5, t["y1"] - 1.5, "A-EXTERIEUR")
et = ESC_TERRASSE
for i in range(et["n"] - 1):
    f.rect(et["x0"], et["x1"], et["y1"] - et["giron"] * (i + 1), et["y1"] - et["giron"] * i, "A-EXTERIEUR")
f.text("GARDE-CORPS DE VERRE 36\"H", -72, t["y1"] - 10, 3.0 * K)
f.text("SOLIVES 2\"X8\" @ 16\" C/C", -72, 200, 3.0 * K)
f.text("5 C.M. · M.C. DES DEUX CÔTÉS", (et["x0"] + et["x1"]) / 2, -26, 2.4 * K)
for py in (30.0, 156.0, 282.0):
    msp.add_circle(f.P(-138, py), 5, dxfattribs={"layer": "A-EXTERIEUR", "linetype": "TIRETS"})
for (px, py) in POTEAUX_AUVENT + POTEAUX_ABRI:
    f.rect(px - 3, px + 3, py - 3, py + 3, "A-EXTERIEUR")
    f.hatch([(px - 3, py - 3), (px + 3, py - 3), (px + 3, py + 3), (px - 3, py + 3)], "A-EXTERIEUR")
f.line((438, -66), (606, -66), "S-POUTRES", linetype="TRAITMIXTE"); f.text("POUTRE LVL", 480, -59, 3.0 * K)
f.line((765, 3), (765, 309), "S-POUTRES", linetype="TRAITMIXTE"); f.text("POUTRE LVL", 755, 70, 3.0 * K, rot=90)
f.text("POTEAUX D'ACIER", 423, -80, 2.6 * K); f.text("6\"X6\"", 423, -87, 2.6 * K)
f.poly([(432, 0), (432, -72), (612, -72), (612, -12)], "A-TOIT-PROJ", close=False, linetype="TIRETS")
f.text("AUVENT", 456, -34, 2.6 * K, layer="A-TOIT-PROJ"); f.text("TOIT PLAT", 456, -41, 2.6 * K, layer="A-TOIT-PROJ"); f.text("AU-DESSUS", 456, -48, 2.6 * K, layer="A-TOIT-PROJ")
f.titre_local("ABRI À BOIS", 732, 162, 4.0 * K)
f.text("(NON CHAUFFÉ)", 732, 150, 2.8 * K)
f.titre_local("TERRASSE", -72, 190, 4.6 * K)

# ---------------------------------------------------------------- fermes de toit et solives (sens), comme au permis
fleche(f, (165.0, T_EXT + 4), (165.0, PROF - T_EXT - 4))
f.text("FERMES DE TOIT TYPE A 10:12 @ 24\" C/C SELON LE FABRICANT", 170, 120, 2.6 * K, layer="A-TOIT-PROJ", rot=90)
fleche(f, (X_ANN0 + 4, 135), (X_ABRI1 - 4, 135))
f.text("SOLIVES DE TOIT PLAT", 650, 142, 2.4 * K, layer="A-TOIT-PROJ"); f.text("2\"X10\" @ 16\" C/C", 650, 128, 2.4 * K, layer="A-TOIT-PROJ")

# ---------------------------------------------------------------- locaux : nom souligné, dimensions, aire, fini et plafond
for p in pieces():
    noms = p["noms"]
    if noms[0][0] in ("G.-R.", "PLACARD"):
        continue                                   # rangements : désignés par leurs portes (tableau A-401)
    gx, gy = p["geom"].centroid.x, p["geom"].centroid.y
    principal = min(noms, key=lambda n: (n[1] - gx) ** 2 + (n[2] - gy) ** 2)
    for (nom, x_, y_) in noms:
        f.titre_local(nom, x_, y_, 4.0 * K if p["aire"] > 40 else 3.4 * K)
        if (nom, x_, y_) != principal:
            continue
        lx, ly = p["dims"]
        l1 = (f"{fmt(lx)} X {fmt(ly)}") if min(lx, ly) >= 60 else None
        l2 = (("AIRE OUVERTE " if len(noms) > 1 else "") + f"{p['aire']:.0f} PI²" + (f" · PLAF. {fmt(round(p['plafond']))}" if p["aire"] > 60 else ""))
        lignes = [l for l in (l1, l2) if l]
        for i, l in enumerate(lignes):
            f.text(l, x_, y_ - 9.5 - 6.2 * i, 2.5 * K)

# ---------------------------------------------------------------- types de murs (hexagones, compositions sur A-301)
for (tag, x_, y_) in (("M1", 24, 288), ("M1", 590, 330), ("M2", 654, -46), ("C1", 300, 40), ("C2", 543, 60)):
    f.hexagone(x_, y_, tag)

# ---------------------------------------------------------------- repères de coupe
f.coupe((240, -118), (240, 440), "1", "A-301", 180)
f.coupe((-166, 96), (800, 96), "2", "A-301", 90)

# ---------------------------------------------------------------- grille d'axes (bulles aux deux bouts)
f.grille(AXES_X, AXES_Y, 0, X_ABRI1, 0, PROF, bx=(-268, 462), by=(-262, 884))

# ---------------------------------------------------------------- cotation
f.chaine([0, 24, 144, 180, 300, 354, 402, 468, 492, 528, 546, 582, 624, 684, 696, 768], -152, att=0)
f.chaine([0, 324, 444, 528, 612, 696, 768], -182, att=0)
f.chaine([0, 528, 696, 768], -210, att=0)
f.cote(0, 768, -238, att=0)
f.chaine([0, 48, 96, 210, 258, 420, 480, 528, 630, 678, 696, 768], 382, att=PROF)
f.cote(-144, 768, 412, att=lambda v: PROF if v >= 0 else t["y1"])
f.chaine([0, 36, 156, 168, 240, PROF], -196, vertical=True, att=0)
f.cote(0, PROF, -226, vertical=True, att=0)
f.chaine([0, 36, 68, 150, 180, PROF], 830, vertical=True, att=X_ABRI1)
f.cote(0, PROF, 858, vertical=True, att=X_ABRI1)
f.chaine([-144, 0], 340, att=t["y1"])
# cotes intérieures : de la face extérieure à l'axe des cloisons
f.chaine([0, 144, 186, PROF], 429, vertical=True, att=429)


# ---------------------------------------------------------------- feuille
nord(f, MARGE + 42 * K, H - MARGE - 42 * K)
f.titre_vue("PLAN DU REZ-DE-CHAUSSÉE", "ÉCH. : 3/16\" = 1'-0\"", MARGE + 22 * K, MARGE + 30 * K)
echelle_graphique(f, MARGE + 150 * K, MARGE + 12 * K)
cadre(f, ["PLAN DU REZ-DE-CHAUSSÉE"], "2", "A-101 · 2 DE 9", "3/16\"=1'-0\"",
      blocs=[bloc_superficies([("REZ-DE-CHAUSSÉE :", f"{SUP_RDC:.0f} PI²"), ("SOUS-SOL :", f"{SUP_SOUS_SOL:.0f} PI²"),
                               ("ABRI (NON CHAUFFÉ) :", f"{SUP_ABRI:.0f} PI²"), ("TERRASSE (EXCLUE) :", "264 PI²")]),
             bloc_notes(["REPÈRES F, P, B : VOIR LE TABLEAU", "DES OUVERTURES (A-401).", "TYPES DE MURS M, C : VOIR A-401.", "", "SAUF INDICATION, LES LINTEAUX", "SONT COMPOSÉS DE (2) 2\"X10\"", "AVEC LAINE ; OUVERTURES DE",
                         "120\" : LVL SELON LE FABRICANT.", "", "MURS EXTÉRIEURS 2\"X6\" @ 16\" C/C.",
                         "CLOISONS 2\"X4\" @ 16\" C/C.", "GARDE-CORPS 36\" MIN. (CCQ 9.8.8)."], h=3.6 * K),
             bloc_legende_structure(), bloc_diagramme_coupes()])
err = sauver(doc, f"{OUT}/A-101_plan-rez-de-chaussee.dxf")
print("A-101 audit:", err, "entités:", len(msp))
