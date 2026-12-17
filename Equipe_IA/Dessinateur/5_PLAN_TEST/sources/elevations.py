#!/usr/bin/env python3
"""A-201 et A-202 — Élévations au trait (style feuille de permis), projetées depuis le modèle 3D.

Adapté de la trousse : l'ordre de tracé n'est plus un tri par profondeur moyenne (qui échoue sur une toiture en T), mais
un tri topologique des plans qui se recouvrent ; chaque face verticale est découpée par le sol en pente à son pied.
"""
import pickle, sys
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from feuille import *
from feuille import TA, _largeur
from modele import *
from nomenclature import ouvertures
REP = {(o['mur'], o['u'][0]): o['rep'] for o in ouvertures() if o.get('u')}

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
faces = pickle.load(open(f"{OUT}/faces.pkl", "rb"))
EXCLUS = {"A-TERRAIN", "A-MURS-INT", "A-MURS-INT-E2", "A-PLANCHER", "A-PLANCHER-E2", "A-ESCALIER"}
r = TOITS["P"]
PTS_SOL = sorted({y for (y, _z) in SOL_PROFIL} | {-48.0, 0.0})


def region_sol(d, droite):
    """Région visible au-dessus du sol, pour les vues est et ouest (profil en fonction de y)."""
    pts = [(float(np.array([0, y, 0]) @ droite), z_sol(y)) for y in PTS_SOL]
    pts.sort()
    return Polygon([(pts[0][0], 2000.0)] + pts + [(pts[-1][0], 2000.0)])


def ordre_de_trace(N, apres, prof):
    """Ordre des plans du plus éloigné au plus proche. apres[a] = plans à tracer après a ; prof = profondeur moyenne.
    Composantes fortement connexes (Tarjan) : hors cycle, l'ordre est strict ; dans un cycle, retour au tri par profondeur."""
    index, bas, sur, pile, comps = [None] * N, [0] * N, [False] * N, [], []
    k = 0
    for v0 in range(N):
        if index[v0] is not None:
            continue
        index[v0] = bas[v0] = k; k += 1
        pile.append(v0); sur[v0] = True
        travail = [(v0, iter(list(apres[v0])))]
        while travail:
            v, it = travail[-1]
            for w in it:
                if index[w] is None:
                    index[w] = bas[w] = k; k += 1
                    pile.append(w); sur[w] = True
                    travail.append((w, iter(list(apres[w]))))
                    break
                if sur[w]:
                    bas[v] = min(bas[v], index[w])
            else:
                travail.pop()
                if travail:
                    bas[travail[-1][0]] = min(bas[travail[-1][0]], bas[v])
                if bas[v] == index[v]:
                    c = []
                    while True:
                        w = pile.pop(); sur[w] = False; c.append(w)
                        if w == v:
                            break
                    comps.append(c)
    ordre = []
    for c in reversed(comps):                        # Tarjan rend les composantes de l'aval vers l'amont
        reste = set(c)
        deg = {v: sum(1 for u in c if v in apres[u]) for v in c}
        while reste:
            v = min(reste, key=lambda q: (deg[q] > 0, -prof[q]))
            ordre.append(v); reste.discard(v)
            for w in apres[v]:
                if w in reste:
                    deg[w] -= 1
    return ordre


def projeter(d):
    d = np.array(d, float)
    droite = np.cross(d, (0, 0, 1))
    groupes = {}
    for name, fs in faces.items():
        if name in EXCLUS:
            continue
        for fc in fs:
            P = np.array(fc, float)
            n = np.cross(P[1] - P[0], P[2] - P[0])
            nn = np.linalg.norm(n)
            if nn < 1e-9:
                continue
            n /= nn
            if n @ d > 0:
                n = -n
            if abs(n @ d) < 0.03:
                continue
            c = float(n @ P[0])
            key = (name, tuple(np.round(n, 2)), round(c, 0))
            poly = Polygon([(float(p @ droite), float(p[2])) for p in P])
            if not poly.is_valid:
                poly = poly.buffer(0)
            if poly.area < 1e-3:
                continue
            g = groupes.setdefault(key, {"polys": [], "n": n, "c": c})
            g["polys"].append(poly)
    vue_ouest_est = abs(d[0]) > 0.5
    rsol = region_sol(d, droite) if vue_ouest_est else None
    vue_nord = d[1] < -0.5                          # le sol au pied de la façade nord (±0) cache tout ce qui est plus bas
    items = []
    for (name, _, _), g in groupes.items():
        u = unary_union([p.buffer(0.01) for p in g["polys"]]).buffer(-0.01)
        n = g["n"]
        if abs(n[2]) < 0.01:                        # face verticale : découpée par le sol à son pied
            if vue_ouest_est:
                u = u.intersection(rsol)
            else:
                y_plan = g["c"] / n[1]
                u = u.intersection(sbox(-5000, z_sol(y_plan), 5000, 5000))
        if vue_nord:
            u = u.intersection(sbox(-5000, z_sol(Y_P1), 5000, 5000))
        if u.is_empty or u.area < 0.05:
            continue
        items.append(dict(name=name, geom=u, n=n, c=g["c"]))

    def t_de(it, hz):
        return (it["c"] - hz[0] * (it["n"] @ droite) - hz[1] * it["n"][2]) / (it["n"] @ d)

    # Ordre de tracé : pour deux plans qui se recouvrent, le plus éloigné d'abord, mesuré à un point de leur recouvrement.
    N = len(items)
    prof = [float(t_de(it, it["geom"].representative_point().coords[0])) - (1000.0 if it["name"] == "A-TOIT" and abs(it["n"][2]) > 0.3 else 0.0) for it in items]
    rang = {k: r for r, k in enumerate(sorted(range(N), key=lambda k: -prof[k]))}
    apres = defaultdict(set)
    for i in range(N):
        gi = items[i]["geom"]
        bi = gi.bounds
        for j in range(i + 1, N):
            gj = items[j]["geom"]
            bj = gj.bounds
            if bi[2] <= bj[0] or bj[2] <= bi[0] or bi[3] <= bj[1] or bj[3] <= bi[1]:
                continue
            inter = gi.intersection(gj)
            if inter.is_empty or inter.area < 0.3:
                continue
            pt = inter.representative_point()
            ti, tj = t_de(items[i], (pt.x, pt.y)), t_de(items[j], (pt.x, pt.y))
            if abs(ti - tj) < 0.02:                     # coplanaires : ordre stable, celui du tri par profondeur
                a, b = (i, j) if rang[i] < rang[j] else (j, i)
            else:
                a, b = (i, j) if ti > tj else (j, i)
            apres[a].add(b)
    return [items[i] for i in ordre_de_trace(N, apres, prof)], droite


def anneaux(geom):
    for g in (list(geom.geoms) if hasattr(geom, "geoms") else [geom]):
        if g.geom_type == "Polygon" and not g.is_empty and g.area > 0.5:
            yield list(g.exterior.coords)[:-1], [list(i.coords)[:-1] for i in g.interiors]


MOTIFS = {   # calque : (motif, pas réel, angle) ; traits découpés, jamais de hachure à îlots
    "A-REV-BOIS": ("LINE", 5.5, 90.0),
    "A-REV-PIGNON": ("LINE", 5.5, 90.0),
    "A-REV-METAL": ("LINE", 12.0, 90.0),
    "A-TOIT": ("LINE", 16.0, 90.0),
    "A-REV-PIERRE": ("AR-CONC", 2.0, 0.0),
}


def lignes_motif(f, ext, holes, pas, angle):
    """Traits parallèles (verticaux si angle = 90) au pas réel, découpés par le polygone et ses ouvertures."""
    from shapely.geometry import LineString
    poly = Polygon(ext, holes).buffer(0)
    if poly.is_empty:
        return
    x0, y0, x1, y1 = poly.bounds
    if abs(angle - 90) < 1:
        vals = np.arange(np.ceil(x0 / pas) * pas, x1, pas)
        segs = [LineString([(v, y0 - 1), (v, y1 + 1)]) for v in vals]
    else:
        vals = np.arange(np.ceil(y0 / pas) * pas, y1, pas)
        segs = [LineString([(x0 - 1, v), (x1 + 1, v)]) for v in vals]
    for sg in segs:
        rr = sg.intersection(poly)
        for g in (rr.geoms if hasattr(rr, "geoms") else [rr]):
            if g.geom_type == "LineString" and g.length > 0.5:
                f.line(g.coords[0], g.coords[-1], "E-DETAIL")


Z_AXES, Z_SOUS = -146.0, -133.0


def vue(f, d, renvois=(), pente_pos=None, chaines=()):
    items, droite = projeter(d)
    hmin = min(it["geom"].bounds[0] for it in items)
    hmax = max(it["geom"].bounds[2] for it in items)
    f.ox -= hmin * f.g                                    # h = hmin à l'abscisse d'origine de la vue
    for it in items:
        name, geom, n = it["name"], it["geom"], it["n"]
        for ext, holes in anneaux(geom):
            f.hatch(ext, "E-REMPLISSAGE", (255, 255, 255), holes)
            m = MOTIFS.get(name)
            if m and abs(n[2]) < 0.99:
                if m[0] == "LINE":                        # planches et joints : traits découpés exactement (îlots compris)
                    lignes_motif(f, ext, holes, m[1], m[2])
                else:
                    f.motif(ext, "E-DETAIL", m[0], m[1], m[2], holes)
            if name in ("A-POTEAUX", "A-CHEMINEE", "A-GARDE-CORPS", "A-RIVE"):
                f.hatch(ext, "E-CONTOUR", NOIR, holes)
            lay = "E-DETAIL" if name in ("A-VITRAGE", "A-GALERIE") else "E-CONTOUR"
            f.poly(ext, lay)
            for hh in holes:
                f.poly(hh, lay)
    # ligne de sol
    ouest_est = abs(d[0]) > 0.5
    if ouest_est:
        pts = sorted((float(np.array([0, y, 0]) @ droite), z_sol(y)) for y in PTS_SOL)
        pts = [(h_, z_) for (h_, z_) in pts if hmin - 60 <= h_ <= hmax + 60]
        f.poly(pts, "C-SOL", close=False)
    elif d[1] > 0.5:                                      # vue sud : pied du mur de l'aile, pied du mur sud du corps principal au-delà
        f.line((hmin - 8, z_sol(Y_P0)), (X_A0, z_sol(Y_P0)), "C-SOL")
        f.line((X_A0, z_sol(0)), (hmax + 40, z_sol(0)), "C-SOL")
    else:
        f.line((hmin - 40, 0), (hmax + 40, 0), "C-SOL")
    # fondation et semelles sous le sol, en tirets
    def H(x, y):
        return float(np.array([x, y, 0]) @ droite)
    def semelle(h0, h1, zb, zh):
        f.rect(min(h0, h1) - 6, max(h0, h1) + 6, zb, zh, "E-CACHE", linetype="TIRETS")
    if ouest_est:
        semelle(H(0, Y_P0), H(0, Y_P1), Z_SEMELLE_BAS, Z_SEMELLE_HAUT)
        semelle(H(0, 0), H(0, Y_P0), Z_SEM_AILE_BAS, Z_SEM_AILE_HAUT)
        for (y_, z_) in ((0, Z_SEM_AILE_HAUT), (Y_P0, Z_SEMELLE_HAUT), (Y_P1, Z_SEMELLE_HAUT)):
            f.line((H(0, y_), z_sol(y_)), (H(0, y_), z_), "E-CACHE", linetype="TIRETS")
    elif d[1] > 0.5:
        semelle(H(X_A0, 0), H(X_A1, 0), Z_SEM_AILE_BAS, Z_SEM_AILE_HAUT)
        semelle(H(0, 0), H(X_A0, 0), Z_SEMELLE_BAS, Z_SEMELLE_HAUT)
        for (x_, z0_, z1_) in ((0, z_sol(Y_P0), Z_SEMELLE_HAUT), (X_A0, z_sol(0), Z_SEM_AILE_HAUT), (X_A1, z_sol(0), Z_SEM_AILE_HAUT)):
            f.line((H(x_, 0), z0_), (H(x_, 0), z1_), "E-CACHE", linetype="TIRETS")
    else:
        semelle(H(0, 0), H(X_A1, 0), Z_SEMELLE_BAS, Z_SEMELLE_HAUT)
        for x_ in (0, X_A1):
            f.line((H(x_, 0), 0), (H(x_, 0), Z_SEMELLE_HAUT), "E-CACHE", linetype="TIRETS")
    for (px, py) in PIEUX:
        hp = H(px, py)
        z_p = z_sol(py)
        f.line((hp - 5, z_p), (hp - 5, z_p - 52), "E-CACHE", linetype="TIRETS"); f.line((hp + 5, z_p), (hp + 5, z_p - 52), "E-CACHE", linetype="TIRETS")
        f.rect(hp - 12, hp + 12, z_p - 60, z_p - 52, "E-CACHE", linetype="TIRETS")
    # repères de niveaux et cotes verticales
    NIV = [(Z_SEMELLE_HAUT, "DESSUS DE SEMELLE"), (Z_FOND, "DESSUS DE LA FONDATION"), (Z_PLANCHER, "DESSUS DU RDC"),
           (Z_E2, "DESSUS DE L'ÉTAGE"), (Z_SABLIERE, "DESSUS SABLIÈRE"), (r["zr"], "FAÎTAGE")]
    for z, lab in NIV:                                    # niveaux à l'extérieur des chaînes de cotes
        f.niveau(hmin - 152, hmin - 66, z, lab + "  " + fmt_z(z))
    f.niveau(hmin - 152, hmin - 66, 0, "RÉF. SOL FINI  ±0'-0\"")
    zs = [Z_SEMELLE_HAUT, 0, Z_PLANCHER, Z_E2, Z_SABLIERE, r["zr"]]
    f.chaine(zs, hmin - 30, vertical=True, att=hmin - 12)
    f.cote(0, r["zr"], hmin - 54, vertical=True, att=hmin - 12)
    for (pts_, base, att) in chaines:
        f.chaine(pts_, hmax + 34, vertical=True, att=hmax + att)
    # étiquettes des ouvertures (au centre de chaque fenêtre ou porte visible)
    for spec in MURS_EXT + MURS_E2:
        axe, (a0, a1) = spec["axe"], spec["a"]
        am = (a0 + a1) / 2
        for (o0, o1, sill, head, kind, tag) in spec["ouv"]:
            if kind == "baie" or not tag:
                continue
            um = (o0 + o1) / 2
            p3 = np.array([um, am, 0.0]) if axe == "x" else np.array([am, um, 0.0])
            nrm = np.array([0, 1, 0]) if axe == "x" else np.array([1, 0, 0])
            if abs(nrm @ d) < 0.5:
                continue
            vis_from = -1 if (spec["ins"][0] == 1 or spec["ins"][1] == 1) else 1
            if np.sign(-np.array(d) @ nrm) != vis_from:
                continue
            hh = float(p3 @ droite)
            zr_ = spec["zref"]
            zc = zr_ + (sill + head) / 2 if kind != "porte" else zr_ + head - 14
            rep = REP.get((spec["id"], o0), "")
            taille = tag.replace("LX", "Lx") if kind == "fen" else f"{o1 - o0:.0f}Lx{head - sill:.0f}H"
            if o1 - o0 < 26:                              # vitrage étroit : repère seul
                f.repere(hh, zc, rep, h=2.6 * K, layer="E-CONTOUR", masque=True)
            elif head - sill >= 30:
                f.repere(hh, zc + 4.5, rep, h=2.8 * K, layer="E-CONTOUR", masque=True)
                f.text(taille, hh, zc - 5.5, 2.6 * K, layer="E-CONTOUR", masque=True)
            else:
                f.repere(hh, zr_ + sill - 9, rep, h=2.8 * K, layer="E-CONTOUR", masque=True)
                f.text(taille, hh, zc, 2.6 * K, layer="E-CONTOUR", masque=True)
    for i, (mur, u0, u1, z0, z1) in enumerate(FENETRES_SS, 1):  # fenêtres de sous-sol visibles au-dessus du sol
        nrm = {"S": (0, -1, 0), "N": (0, 1, 0), "O": (-1, 0, 0), "E": (1, 0, 0)}[mur]
        if np.array(nrm) @ np.array(d) >= -0.5:
            continue
        p3 = {"S": (0.5 * (u0 + u1), 0, 0), "N": (0.5 * (u0 + u1), Y_P1, 0), "O": (0, 0.5 * (u0 + u1), 0),
              "E": (X_A1, 0.5 * (u0 + u1), 0)}[mur]
        f.repere(float(np.array(p3) @ droite), (z0 + z1) / 2, f"FS{i}", h=2.6 * K, layer="E-CONTOUR", masque=True)
    axes = AXES_X if abs(d[1]) > 0.5 else AXES_Y                 # grille d'axes : bulles sous la semelle
    for (nom, v) in axes:
        p3 = np.array([v, 0, 0]) if abs(d[1]) > 0.5 else np.array([0, v, 0])
        f.axe(float(p3 @ droite), Z_SOUS, float(p3 @ droite), Z_AXES, nom, r=5.4 * K)
    for (cible3, dx, dz, lignes, cote) in renvois:
        hc = float(np.array(cible3) @ droite)
        f.renvoi((hc, cible3[2]), hc + dx, cible3[2] + dz, lignes, cote=cote, masque=True)
    if pente_pos:
        hp = float(np.array(pente_pos[0]) @ droite)
        f.pente(hp, pente_pos[0][2], pente_pos[2], 12, pente_pos[1])
    return hmin, hmax


def bande(doc, y_sol, titre, d, renvois, pente_pos=None, chaines=(), x0=240.0):
    f = Feuille(doc, ox=x0, oy=y_sol, g=1.0)
    vue(f, d, renvois, pente_pos=pente_pos, chaines=chaines)
    t = doc.modelspace().add_text(titre, height=10 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
    t.set_placement((MARGE + 10 * K, y_sol + Z_AXES + 8), align=TA.LEFT)    # titre en bas à gauche, souligné
    doc.modelspace().add_line((MARGE + 10 * K, y_sol + Z_AXES + 5), (MARGE + 10 * K + _largeur(titre, 10 * K), y_sol + Z_AXES + 5),
                              dxfattribs={"layer": "A-TITRES", "lineweight": 50})
    t = doc.modelspace().add_text("ÉCH. : 3/16\" = 1'-0\"", height=4.0 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
    t.set_placement((MARGE + 10 * K, y_sol + Z_AXES - 5), align=TA.LEFT)


def separation(doc):
    doc.modelspace().add_line((MARGE, H / 2), (DX1, H / 2), dxfattribs={"layer": "A-CADRE"})


R_BOIS = ["REVÊTEMENT VERTICAL D'ASPECT CÈDRE", "FIBRE DE BOIS PRÉTEINTE (ÉCONOMIQUE)"]
R_METAL = ["PAREMENT D'ACIER NOIR", "PANNEAUX VERTICAUX"]
R_TOIT = ["TÔLE À JOINTS DEBOUT (PHOTO)", "BARDEAUX D'ASPHALTE EN ÉCONOMIQUE"]
R_AUVENT = ["AUVENT D'ENTRÉE", "RIVE D'ACIER NOIR"]
R_GC = ["GARDE-CORPS 42\"H", "POTEAUX NOIRS ET VERRE"]
R_POT = ["POTEAU DE BOIS 7\"X7\"", "SUR PIEU DE BÉTON"]
R_CHEM = ["CAISSON DE CHEMINÉE", "REVÊTU DE PIERRE"]
R_FOND = ["FONDATION DE BÉTON APPARENTE"]
R_PERRON = ["PORCHE EN RETRAIT", "PLATELAGE DE BOIS, 3 C.M."]

MATERIAUX = bloc_notes(["1. TÔLE À JOINTS DEBOUT SELON LA PHOTO", "   (ÉCONOMIQUE : BARDEAUX D'ASPHALTE).", "2. REVÊTEMENT VERTICAL D'ASPECT",
                        "   CÈDRE, FIBRE DE BOIS PRÉTEINTE.", "3. PAREMENT D'ACIER NOIR (MURS NORD,", "   EST ET SUD, COLONNES, BANDEAUX).",
                        "4. BÉTON APPARENT À LA BASE.", "5. FENÊTRES ET PORTES EN PVC, CADRES", "   NOIRS (TEINTE À CONFIRMER).",
                        "6. TERRASSE ET PORCHE DE BOIS.", "7. GARDE-CORPS 42\" : POTEAUX ET VERRE.", "8. CAISSON DE CHEMINÉE REVÊTU DE PIERRE."],
                       titre="DESCRIPTION DES MATÉRIAUX", h=3.4 * K)
NOTES_E = ["REPÈRES F, P, FS : VOIR LE TABLEAU", "DES OUVERTURES (A-401).", "NIVEAUX DEPUIS LE SOL FINI DE", "RÉFÉRENCE (±0'-0\", CÔTÉ NORD).", "",
           "TERRAIN EN PENTE VERS LE SUD, ESTIMÉ", "SUR LA PHOTO (À RELEVER PAR UN", "ARPENTEUR) : LE SOL RÉEL DÉPLACERA", "LA BASE VISIBLE DE LA FONDATION.", "",
           f"FAÎTAGE À {fmt_z(r['zr'])} DU SOL DE RÉF. :", "HAUTEUR MAX. À VÉRIFIER AU", "RÈGLEMENT DE ZONAGE."]

# ================================================================ A-201 : ouest (façade principale) et est
y_haut = H / 2 + 155
y_bas = MARGE + 155
doc = nouveau()
bande(doc, y_haut, "FAÇADE OUEST (PRINCIPALE)", (1, 0, 0), [
    ((-1, 250, 250), 60, 62, R_BOIS, "d"),
    ((130, 84, 240), 70, 60, R_TOIT, "d"),
    ((-30, 470, 127), -40, 62, R_AUVENT, "d"),
    ((96, 84, 127), 144, 30, R_METAL, "d"),
    ((0, 220, -20), 60, -50, R_FOND, "d"),
    ((6, -42, -40), 60, -20, R_POT, "d"),
    ((0, -20, 48), 60, 34, R_GC, "d"),
    ((0, 430, 16), -36, -34, R_PERRON, "g"),
])
bande(doc, y_bas, "FAÇADE EST", (-1, 0, 0), [
    ((X_A1, 380, 200), -20, 40, R_METAL, "g"),
    ((X_A1, 100, 280), -120, 34, R_TOIT, "g"),
    ((X_A1, 50, -30), -80, -36, R_FOND, "g"),
], pente_pos=None, chaines=[([Z_PLANCHER, Z_E2, Z_SABLIERE], 40, 10)])
separation(doc)
n_, fo_ = folio("A-201")
cadre(Feuille(doc), ["ÉLÉVATIONS", "OUEST ET EST"], n_, fo_, "3/16\"=1'-0\"", blocs=[bloc_notes(NOTES_E, titre="NOTES :", h=3.5 * K), MATERIAUX])
print("A-201 audit:", sauver(doc, f"{OUT}/A-201_elevations-ouest-est.dxf"), len(doc.modelspace()))

# ================================================================ A-202 : sud et nord
doc = nouveau()
bande(doc, y_haut, "FAÇADE SUD", (0, 1, 0), [
    ((X_RA - 90, 0, 230), -60, 70, R_METAL, "g"),
    ((60, Y_P0, 240), -20, 60, R_TOIT, "g"),
    ((300, 0, -30), 90, -30, R_FOND, "d"),
    ((60, -48, 50), -50, 26, R_GC, "g"),
    ((6, -42, -50), -40, -14, R_POT, "g"),
    ((c_x := CHEMINEE["x1"], 66, 300), 40, 12, R_CHEM, "d"),
], chaines=[([Z_PLANCHER, Z_E2, Z_SABLIERE, TOIT_A["zr"]], 40, 10)])
bande(doc, y_bas, "FAÇADE NORD", (0, -1, 0), [
    ((220, Y_P1 + DEB, 262), -80, 60, R_TOIT, "g"),
    ((90, Y_P1, 110), 60, 60, R_METAL, "d"),
], chaines=[([Z_PLANCHER, Z_E2, Z_SABLIERE], 40, 10)])
separation(doc)
n_, fo_ = folio("A-202")
cadre(Feuille(doc), ["ÉLÉVATIONS", "SUD ET NORD"], n_, fo_, "3/16\"=1'-0\"", blocs=[bloc_notes(NOTES_E, titre="NOTES :", h=3.5 * K), MATERIAUX])
print("A-202 audit:", sauver(doc, f"{OUT}/A-202_elevations-sud-nord.dxf"), len(doc.modelspace()))
