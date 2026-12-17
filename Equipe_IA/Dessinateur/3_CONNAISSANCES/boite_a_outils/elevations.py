#!/usr/bin/env python3
"""A-201 et A-202 — Élévations au trait (style feuille de permis), projetées depuis le modèle 3D.

Algorithme du peintre sur des plans regroupés : les faces coplanaires d'un même calque sont fusionnées (shapely),
remplies de blanc et cernées, puis les revêtements sont rendus par motifs (planches verticales, pierre, bardeaux).
La fondation et les semelles sous le sol fini sont dessinées en tirets, comme sur une feuille de permis.
"""
import pickle, sys
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from feuille import *
from feuille import TA
from modele import *
from nomenclature import ouvertures
REP = {(o['mur'], o['u'][0]): o['rep'] for o in ouvertures() if o.get('u')}

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
faces = pickle.load(open(f"{OUT}/faces.pkl", "rb"))
EXCLUS = {"A-TERRAIN", "A-MURS-INT", "A-PLANCHER"}
r = TOITS["P"]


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
            g = groupes.setdefault(key, {"polys": [], "dep": [], "n": n, "c": c})
            g["polys"].append(poly)
            g["dep"].append(float((P @ d).mean()))
    out = []
    for (name, _, _), g in groupes.items():
        u = unary_union([p.buffer(0.01) for p in g["polys"]]).buffer(-0.01)
        out.append((float(np.mean(g["dep"])), name, u, g["n"], g["c"]))

    # Ordre de tracé : pour deux plans qui se recouvrent, le plus éloigné d'abord, mesuré à un point de leur recouvrement.
    # Un tri par profondeur moyenne dessine le haut du mur sur l'avant-toit et échoue sur une toiture en L ou en T.
    def t_de(it, h_, z_):
        n_, c_ = it[3], it[4]
        return (c_ - h_ * (n_ @ droite) - z_ * n_[2]) / (n_ @ d)

    N = len(out)
    prof = [o[0] - (1000.0 if o[1] == "A-TOIT" and abs(o[3][2]) > 0.3 else 0.0) for o in out]   # versants après les murs quand il faut trancher
    rang = {k: r for r, k in enumerate(sorted(range(N), key=lambda k: -prof[k]))}
    apres = defaultdict(set)
    for i in range(N):
        bi = out[i][2].bounds
        for j in range(i + 1, N):
            bj = out[j][2].bounds
            if bi[2] <= bj[0] or bj[2] <= bi[0] or bi[3] <= bj[1] or bj[3] <= bi[1]:
                continue
            inter = out[i][2].intersection(out[j][2])
            if inter.is_empty or inter.area < 0.3:
                continue
            pt = inter.representative_point()
            ti, tj = t_de(out[i], pt.x, pt.y), t_de(out[j], pt.x, pt.y)
            if abs(ti - tj) < 0.02:                     # coplanaires : ordre stable, celui du tri par profondeur
                a, b = (i, j) if rang[i] < rang[j] else (j, i)
            else:
                a, b = (i, j) if ti > tj else (j, i)
            apres[a].add(b)
    return [out[i][:4] for i in ordre_de_trace(N, apres, prof)], droite


def anneaux(geom):
    for g in (list(geom.geoms) if hasattr(geom, "geoms") else [geom]):
        if g.geom_type == "Polygon" and not g.is_empty and g.area > 0.5:
            yield list(g.exterior.coords)[:-1], [list(i.coords)[:-1] for i in g.interiors]


MOTIFS = {   # calque : (motif, échelle réelle, angle)
    "A-REV-BOIS": ("LINE", 7.0 / 0.125, 90.0),
    "A-REV-PIGNON": ("LINE", 7.0 / 0.125, 90.0),
    "A-REV-PIERRE": ("AR-CONC", 2.0, 0.0),
    "A-TOIT": ("LINE", 5.0 / 0.125, 0.0),
    "A-TOIT-PLAT": None,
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
        r = sg.intersection(poly)
        for g in (r.geoms if hasattr(r, "geoms") else [r]):
            if g.geom_type == "LineString" and g.length > 0.5:
                f.line(g.coords[0], g.coords[-1], "E-DETAIL")


def vue(f, d, titre, x_titre, renvois=(), levels_side=("g",), pente_pos=None, chaines=()):
    items, droite = projeter(d)
    hmin = min(a.bounds[0] for _, _, a, _ in items)
    hmax = max(a.bounds[2] for _, _, a, _ in items)
    f.ox -= hmin * f.g                                    # h = hmin à l'abscisse d'origine de la vue
    for dep, name, geom, n in items:
        for ext, holes in anneaux(geom):
            f.hatch(ext, "E-REMPLISSAGE", (255, 255, 255), holes)
            m = MOTIFS.get(name)
            if m and abs(n[2]) < 0.99:
                if m[0] == "LINE":                        # planches et bardeaux : traits découpés exactement (îlots compris)
                    lignes_motif(f, ext, holes, 0.125 * m[1], m[2])
                else:
                    f.motif(ext, "E-DETAIL", m[0], m[1], m[2], holes)
            if name in ("A-POTEAUX", "A-CHEMINEE", "A-GARDE-CORPS"):
                f.hatch(ext, "E-CONTOUR", NOIR, holes)
            lay = "E-DETAIL" if name in ("A-VITRAGE", "A-GALERIE") else "E-CONTOUR"
            f.poly(ext, lay)
            for hh in holes:
                f.poly(hh, lay)
    # masque sous le sol, ligne de sol, fondation et semelles en tirets
    f.hatch([(hmin - 40, -90), (hmax + 40, -90), (hmax + 40, -0.6), (hmin - 40, -0.6)], "E-REMPLISSAGE", (255, 255, 255))
    f.line((hmin - 40, 0), (hmax + 40, 0), "C-SOL")
    pts = np.array([(0, 0), (X_ANN1, 0), (X_ANN1, PROF), (0, PROF)], float)
    hs = sorted([float(np.array([p[0], p[1], 0]) @ droite) for p in pts])
    h0, h1 = hs[0], hs[-1]
    for hh in (h0, h1):
        f.line((hh, 0), (hh, Z_SEMELLE_HAUT), "E-CACHE", linetype="TIRETS")
    f.rect(h0 - 6, h1 + 6, Z_SEMELLE_BAS, Z_SEMELLE_HAUT, "E-CACHE", linetype="TIRETS")
    for (px, py) in PIEUX:
        hp = float(np.array([px, py, 0]) @ droite)
        f.line((hp - 5, 0), (hp - 5, -52), "E-CACHE", linetype="TIRETS"); f.line((hp + 5, 0), (hp + 5, -52), "E-CACHE", linetype="TIRETS")
        f.rect(hp - 12, hp + 12, -60, -52, "E-CACHE", linetype="TIRETS")
    # repères de niveaux (gauche et droite) et cotes verticales
    NIV = [(Z_SEMELLE_HAUT, "DESSUS DE SEMELLE"), (Z_FOND, "DESSUS DE LA FONDATION"), (Z_PLANCHER, "DESSUS DU PLANCHER"),
           (Z_SABLIERE, "DESSUS SABLIÈRE")]
    for z, lab in NIV:                                    # niveaux à l'extérieur des chaînes de cotes
        if "g" in levels_side:
            f.niveau(hmin - 152, hmin - 66, z, lab + "  " + fmt_z(z))
        if "d" in levels_side:
            f.niveau(hmax + 66, hmax + 152, z, lab)
    zs = [Z_SEMELLE_HAUT, 0, Z_PLANCHER, Z_SABLIERE, r["zr"]]
    f.chaine(zs, hmin - 30, vertical=True, att=hmin - 12)
    f.cote(0, r["zr"], hmin - 54, vertical=True, att=hmin - 12)
    for (pts_, base, att) in chaines:
        f.chaine(pts_, hmax + 34, vertical=True, att=hmax + att)
    # étiquettes des ouvertures (au centre de chaque fenêtre ou porte visible)
    for spec in MURS_EXT:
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
            ext_face = (a0 if (spec["ins"][0] == 1 or spec["ins"][1] == 1) else a1)
            vis_from = -1 if (spec["ins"][0] == 1 or spec["ins"][1] == 1) else 1
            if np.sign(-np.array(d) @ nrm) != vis_from:
                continue
            if spec["id"] == "E-PRINC":
                continue
            hh = float(p3 @ droite)
            zc = Z_PLANCHER + (sill + head) / 2 if kind != "porte" else Z_PLANCHER + head - 14
            rep = REP.get((spec["id"], o0), "")
            taille = tag.replace("LX", "Lx") if kind == "fen" else f"{o1 - o0:.0f}Lx{head - sill:.0f}H"
            if head - sill >= 30:
                f.repere(hh, zc + 4.5, rep, h=2.8 * K, layer="E-CONTOUR", masque=True)
                f.text(taille, hh, zc - 5.5, 2.8 * K, layer="E-CONTOUR", masque=True)
            else:                                         # fenêtre basse : repère au-dessous, dimensions dans le vitrage
                f.repere(hh, Z_PLANCHER + sill - 9, rep, h=2.8 * K, layer="E-CONTOUR", masque=True)
                f.text(taille, hh, zc, 2.6 * K, layer="E-CONTOUR", masque=True)
    for i, (mur, u0, u1) in enumerate(FENETRES_SS, 1):  # fenêtres de sous-sol visibles au-dessus du sol
        nrm = {"S": (0, -1, 0), "N": (0, 1, 0), "O": (-1, 0, 0), "E": (1, 0, 0)}[mur]
        if np.array(nrm) @ np.array(d) >= -0.5:
            continue
        p3 = {"S": (0.5 * (u0 + u1), 0, 0), "N": (0.5 * (u0 + u1), PROF, 0), "O": (0, 0.5 * (u0 + u1), 0),
              "E": (X_ANN1, 0.5 * (u0 + u1), 0)}[mur]
        f.repere(float(np.array(p3) @ droite), sum(Z_FEN_SS) / 2, f"FS{i}", h=2.6 * K, layer="E-CONTOUR")
    axes = AXES_X if abs(d[1]) > 0.5 else AXES_Y                 # grille d'axes : bulles sous la semelle
    for (nom, v) in axes:
        p3 = np.array([v, 0, 0]) if abs(d[1]) > 0.5 else np.array([0, v, 0])
        f.axe(float(p3 @ droite), Z_SEMELLE_BAS - 4, float(p3 @ droite), Z_SEMELLE_BAS - 22, nom, r=5.4 * K)
    for (cible3, dx, dz, lignes, cote) in renvois:
        hc = float(np.array(cible3) @ droite)
        f.renvoi((hc, cible3[2]), hc + dx, cible3[2] + dz, lignes, cote=cote, masque=True)
    if pente_pos:
        hp = float(np.array(pente_pos[0]) @ droite)
        f.pente(hp, pente_pos[0][2], 10, 12, pente_pos[1])
    return hmin, hmax


def bande(doc, y_sol, titre, d, renvois, pente_pos=None, chaines=(), x0=184.0):
    f = Feuille(doc, ox=x0, oy=y_sol, g=1.0)
    hmin, hmax = vue(f, d, titre, None, renvois, pente_pos=pente_pos, chaines=chaines)
    t = doc.modelspace().add_text(titre, height=10 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
    t.set_placement((MARGE + 10 * K, y_sol + Z_SEMELLE_BAS - 14), align=TA.LEFT)    # titre en bas à gauche, souligné
    from feuille import _largeur
    doc.modelspace().add_line((MARGE + 10 * K, y_sol + Z_SEMELLE_BAS - 17), (MARGE + 10 * K + _largeur(titre, 10 * K), y_sol + Z_SEMELLE_BAS - 17),
                              dxfattribs={"layer": "A-TITRES", "lineweight": 50})
    t = doc.modelspace().add_text("ÉCH. : 3/16\" = 1'-0\"", height=4.0 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
    t.set_placement((MARGE + 10 * K, y_sol + Z_SEMELLE_BAS - 27), align=TA.LEFT)


def separation(doc):
    doc.modelspace().add_line((MARGE, H / 2), (DX1, H / 2), dxfattribs={"layer": "A-CADRE"})


R_BOIS = ["REVÊTEMENT VERTICAL D'ASPECT BOIS", "FIBRE DE BOIS PRÉTEINTE (ÉCONOMIQUE)"]
R_PIERRE = ["PLACAGE DE PIERRE", "MANUFACTURÉE"]
R_TOIT = ["BARDEAUX D'ASPHALTE NOIRS", "(TÔLE À JOINTS PINCÉS EN OPTION)"]
R_PLAT = ["TOIT PLAT : MEMBRANE ÉLASTOMÈRE", "RIVE DE BOIS 16\""]
R_GC = ["GARDE-CORPS DE VERRE 36\"H"]
R_POT = ["POTEAU D'ACIER 6\"X6\" NOIR"]
R_CHEM = ["CHEMINÉE PRÉFABRIQUÉE", "EN CAISSON MÉTALLIQUE"]
R_FAITE = ["AÉRATEUR DE FAÎTE"]

MATERIAUX = bloc_notes(["1. BARDEAUX D'ASPHALTE NOIRS (TÔLE", "   À JOINTS PINCÉS EN OPTION).", "2. REVÊTEMENT VERTICAL D'ASPECT", "   BOIS, FIBRE DE BOIS PRÉTEINTE.",
                       "3. PLACAGE DE PIERRE MANUFACTURÉE", "   (BASE ET BUANDERIE), SOLIN.", "4. TOIT PLAT : MEMBRANE ÉLASTOMÈRE,", "   RIVE DE BOIS 16\".",
                       "5. FENÊTRES ET PORTES EN PVC, CADRES", "   FONCÉS (TEINTE À CONFIRMER).", "6. POTEAUX D'ACIER 6\"X6\" NOIRS.",
                       "7. GARDE-CORPS DE VERRE 36\".", "8. CHEMINÉE PRÉFABRIQUÉE EN CAISSON."], titre="DESCRIPTION DES MATÉRIAUX", h=3.4 * K)

# ================================================================ A-201 : sud et nord
y_sud = H / 2 + 110
y_nord = MARGE + 110
doc = nouveau()
bande(doc, y_sud, "FAÇADE SUD", (0, 1, 0), [
    ((300, -12, 230), 30, 34, R_TOIT, "d"),
    ((60, 0, 130), -40, 70, R_BOIS, "g") if False else ((90, 0, 152), 12, 26, R_BOIS, "d"),
    ((100, 0, 20), 50, -32, R_PIERRE, "d"),
    ((654, 0, 120), 20, 64, R_PLAT, "d"),
    ((-120, 2, 60), 30, 52, R_GC, "d"),
    ((438, -66, 90), -20, -64, R_POT, "g"),
    ((306, 200, 322), 34, 10, R_CHEM, "d"),
], chaines=[([Z_PLANCHER, Z_SAB_ANNEXE, Z_TOIT_PLAT], 40, 10)])
bande(doc, y_nord, "FAÇADE NORD", (0, -1, 0), [
    ((300, PROF + 12, 230), -30, 34, R_TOIT, "g"),
    ((400, PROF, 150), -10, 26, R_BOIS, "g"),
    ((500, PROF, 20), -40, -32, R_PIERRE, "g"),
    ((690, PROF, 120), -20, 64, R_PLAT, "g"),
    ((156, PROF, 305), -30, 26, R_FAITE, "g"),
], chaines=[([Z_PLANCHER, Z_SAB_ANNEXE, Z_TOIT_PLAT], 40, 10)])
separation(doc)
cadre(Feuille(doc), ["ÉLÉVATIONS"], "5", "A-201 · 5 DE 9", "3/16\"=1'-0\"",
      blocs=[bloc_notes(["REPÈRES F, P, FS : VOIR LE TABLEAU", "DES OUVERTURES (A-401) : TÊTES DE", "6'-6\" À 8'-6\" DU PLANCHER FINI.", "NIVEAUX DEPUIS LE SOL FINI (±0'-0\").", "", "LA COULEUR DES REVÊTEMENTS EST AU", "CHOIX DU PROPRIÉTAIRE OU SELON LES",
                         "EXIGENCES DE LA MUNICIPALITÉ.", "", "TERRAIN SUPPOSÉ PLAT : LA PHOTO DE", "RÉFÉRENCE MONTRE UNE PENTE",
                         "(À RELEVER PAR UN ARPENTEUR).", "", "FAÎTAGE À +25'-5\" DU SOL FINI :", "HAUTEUR MAX. À VÉRIFIER AU",
                         "RÈGLEMENT DE ZONAGE."], titre="NOTES :", h=3.5 * K), MATERIAUX])
print("A-201 audit:", sauver(doc, f"{OUT}/A-201_elevations-sud-nord.dxf"), len(doc.modelspace()))

# ================================================================ A-202 : ouest et est
doc = nouveau()
bande(doc, y_sud, "FAÇADE OUEST", (1, 0, 0), [
    ((0, 60, 140), 110, 40, R_BOIS, "d"),
    ((-1, 200, 20), 60, -30, R_PIERRE, "d"),
    ((-142, 40, 58), 152, 54, R_GC, "d"),
    ((-6, 40, 205), 60, 40, R_TOIT, "d"),
], pente_pos=((0, 80, 262), -1), x0=320.0)
bande(doc, y_nord, "FAÇADE EST", (-1, 0, 0), [
    ((X_ANN1, 120, 100), -180, 70, ["MUR EST DE L'ANNEXE", "(VU DANS L'ABRI OUVERT)"], "g"),
    ((L_PRINC, 230, 200), -150, 70, R_BOIS, "g"),
    ((X_ABRI1 + 12, 300, 150), 40, 40, R_PLAT, "d"),
    ((X_ABRI1, 3, 8), 30, -36, R_POT, "d"),
], pente_pos=((L_PRINC, 250, 240), 1), x0=320.0)
separation(doc)
cadre(Feuille(doc), ["ÉLÉVATIONS"], "6", "A-202 · 6 DE 9", "3/16\"=1'-0\"",
      blocs=[bloc_notes(["REPÈRES F, P, FS : VOIR LE TABLEAU", "DES OUVERTURES (A-401) : TÊTES DE", "6'-6\" À 8'-6\" DU PLANCHER FINI.", "NIVEAUX DEPUIS LE SOL FINI (±0'-0\").", "", "LA COULEUR DES REVÊTEMENTS EST AU", "CHOIX DU PROPRIÉTAIRE OU SELON LES",
                         "EXIGENCES DE LA MUNICIPALITÉ.", "", "GARDE-CORPS : 36\" MIN. SI LA", "HAUTEUR DE CHUTE EST DE 24\" ET +",
                         "(CCQ 9.8.8)."], titre="NOTES :", h=3.5 * K), MATERIAUX])
print("A-202 audit:", sauver(doc, f"{OUT}/A-202_elevations-ouest-est.dxf"), len(doc.modelspace()))
