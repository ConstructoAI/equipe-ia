# -*- coding: utf-8 -*-
r"""Les cloisons d'un étage, vérifiées dans les DEUX sens, au vecteur.

Pourquoi : deux cloisons tracées sur des lignes de cote, et une dizaine de pour cent des murs et des ouvertures qui
manquent au métré, sans qu'aucun contrôle le voie. Les contre-vérifications relisaient les tracés ; aucune
ne partait du plan. Ce contrôle part des deux côtés :
  1. le tracé -> le mur : chaque bout de tracé doit être sur un mur (deux faces à l'épaisseur d'une cloison) ou dans une
     ouverture ; sinon « HORS MUR » (une ligne de cote, un meuble) ;
  2. le plan -> le tracé : chaque mur et chaque ouverture doit avoir son tracé ; sinon « MUR SANS TRACÉ » ou
     « OUVERTURE NON TRAVERSÉE » (une porte au BOUT d'un mur se traverse comme une porte au milieu).

Il lit le PDF du plan et l'échange (metre_echange v1) ; il n'écrit rien, sauf l'image demandée par --image. Aucun prix.

Usage : python -B -X utf8 cloisons_deux_sens.py --plan PLAN.pdf --echange ECHANGE.json --page 4
            --zone 298,400,918,957 --calques 3.19.01,3.03.01b [--trait 1.56] [--epaisseurs 6.0,9.0] [--image sortie.png]
            [--etiquettes perimetre_murs_int] [--sauf "x914.5,y443.8"]
  --zone       x0,y0,x1,y1 en points du PDF : l'intérieur de la maison, les murs extérieurs compris
  --calques    les codes (le début du nom du calque) ou les clés des calques à vérifier
  --trait      la largeur du trait des faces de murs, à lire d'abord sur le plan (--largeurs les compte)
  --epaisseurs les épaisseurs des cloisons en points (à 1/4" = 1'-0", 18 pt = 1 pi : 4" = 6,0 ; 6" = 9,0)
  --etiquettes le début des étiquettes à garder (au gypse : les murs intérieurs seulement, pas les faces extérieures)
  --sauf       des murs comptés à un autre calque (la fourrure d'une fondation), par leur axe : x914.5 (vertical), y443.8
               (horizontal) ; leur longueur se dit toujours, avec le reste : rien ne s'écarte en silence
  --dxf        un plan de Jessica : la feuille sortie par lire_dxf.py (feuilles/A-103.json) ; les murs se lisent alors à
               leur calque (--murs, MURS-INT par défaut), à leurs épaisseurs dessinées ; et chaque porte battante (un arc
               du calque OUVERTURES) doit être traversée par un tracé, même au bout d'un mur : sinon « PORTE SANS TRACÉ »
  --muet       aucune longueur au rapport (une préparation, avant le mot du Répondant)
Code de sortie : 0, rien à signaler ; 1, au moins un écart ; 2, une erreur d'emploi.

Les longueurs affichées sont ce qui reste à regarder, pas une mesure : la mesure se fait au tracé, d'une face à l'autre.
Sa limite : il lit les faces dessinées au même trait que les murs. Un mur en trait fin, une face coupée par un texte ou un
poché sans contour lui échappent : l'image se regarde toujours. Un écart se juge sur pièce ; il ne se corrige pas seul.
"""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict

import fitz

TOL = 0.35          # points : deux faces à la même place
TOL_AXE = 1.6       # points : un tracé « sur » l'axe d'un mur


def lire_traits(page, zone, trait):
    """Les segments au trait des murs, dans la zone ; et le compte des largeurs."""
    segs, largeurs = set(), Counter()
    for d in page.get_drawings():
        w = d.get("width") or 0
        for it in d["items"]:
            if it[0] == "l":
                bouts = [(it[1], it[2])]
            elif it[0] == "re":
                r = it[1]
                c = [fitz.Point(r.x0, r.y0), fitz.Point(r.x1, r.y0), fitz.Point(r.x1, r.y1), fitz.Point(r.x0, r.y1)]
                bouts = list(zip(c, c[1:] + c[:1]))
            else:
                continue
            for a, b in bouts:
                if (max(a.x, b.x) < zone[0] or min(a.x, b.x) > zone[2] or max(a.y, b.y) < zone[1]
                        or min(a.y, b.y) > zone[3]):
                    continue
                largeurs[round(w, 2)] += 1
                if abs(w - trait) <= 0.04 and math.hypot(b.x - a.x, b.y - a.y) > 0.2:
                    segs.add(tuple(round(v, 2) for v in (a.x, a.y, b.x, b.y)))
    return sorted(segs), largeurs


def lire_calques(fichier, zone, calques):
    """Les segments des murs d'une feuille de Jessica, par calque (lire_dxf.py : déjà en points de la page du PDF)."""
    segs = set()
    for cal, genre, poignee, fenetre, ferme, p in json.loads(open(fichier, encoding="utf-8").read())["traits"]:
        if cal not in calques or genre not in ("LINE", "LWPOLYLINE"):
            continue
        for a, b in zip(p, p[1:] + (p[:1] if ferme else [])):
            if (max(a[0], b[0]) < zone[0] or min(a[0], b[0]) > zone[2] or max(a[1], b[1]) < zone[1]
                    or min(a[1], b[1]) > zone[3]):
                continue
            if math.dist(a, b) > 0.2:
                segs.add(tuple(round(v, 2) for v in (*a, *b)))
    return sorted(segs)


def lire_polygones(fichier, zone, calques):
    """Les murs fermés d'une feuille de Jessica, leurs épaisseurs dessinées, et les arcs des portes battantes."""
    f = json.loads(open(fichier, encoding="utf-8").read())
    polys, arcs, ep = [], [], set()
    for cal, genre, poignee, fenetre, ferme, p in f["traits"]:
        c = (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
        if not (zone[0] <= c[0] <= zone[2] and zone[1] <= c[1] <= zone[3]) or fenetre != 0:
            continue
        if cal in calques and ferme and len(p) >= 4:
            polys.append(p)
        elif cal == "OUVERTURES" and genre == "ARC":
            arcs.append((poignee, p))
    for p in polys:
        cotes = list(zip(p, p[1:] + p[:1]))
        for i, (a, b) in enumerate(cotes):
            L = math.dist(a, b)
            if L < 1.0:
                continue
            n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
            for c, d in cotes[i + 1:]:
                if math.dist(c, d) < 1.0 or abs((d[0] - c[0]) * n[0] + (d[1] - c[1]) * n[1]) > 0.05:
                    continue
                e = (c[0] - a[0]) * n[0] + (c[1] - a[1]) * n[1]
                if 2.0 <= abs(e) <= 22.0:
                    u = [((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / L for q in (c, d)]
                    g, h = max(0, min(u)), min(L, max(u))
                    if h - g > 0.5:
                        m = (g + h) / 2
                        x = a[0] + (b[0] - a[0]) / L * m + n[0] * e / 2
                        y = a[1] + (b[1] - a[1]) / L * m + n[1] * e / 2
                        if dans(polys, x, y):
                            ep.add(round(abs(e) * 8) / 8)
    return polys, arcs, sorted(ep)


def dans(polys, x, y):
    """Le point est-il à l'intérieur d'un des polygones ?"""
    for p in polys:
        ok = False
        for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                ok = not ok
        if ok:
            return True
    return False


def unir(iv, jeu=0.6):
    """L'union d'intervalles, deux voisins réunis quand leur vide est de `jeu` au plus."""
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1] + jeu:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(v) for v in out]


def inter(A, B):
    return [(max(a, c), min(b, d)) for a, b in A for c, d in B if min(b, d) - max(a, c) > 0.3]


def moins(A, B):
    """A privé de B."""
    out = []
    for a, b in A:
        restes = [(a, b)]
        for c, d in B:
            restes = [(x, y) for p, q in restes for x, y in ((p, min(q, c)), (max(p, d), q)) if y - x > 0.3]
        out += restes
    return out


class Direction:
    """Un repère (u le long du mur, v en travers) pour les murs d'une même direction."""

    def __init__(self, angle):
        self.angle = angle
        self.c, self.s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def uv(self, x, y):
        return x * self.c + y * self.s, -x * self.s + y * self.c

    def xy(self, u, v):
        return u * self.c - v * self.s, u * self.s + v * self.c


def nom_axe(d, axe):
    """L'axe d'un mur, en clair : « x 914.5 » (vertical), « y 443.8 » (horizontal), sinon l'angle."""
    if d.angle == 90:
        return "x %.1f" % -axe
    if d.angle == 0:
        return "y %.1f" % axe
    return "oblique %d°, %.1f" % (d.angle, axe)


def murs_et_ouvertures(segs, epaisseurs, ouv_max, jonction):
    """[(direction, axe v, épaisseur, [murs], [ouvertures])] : les bandes à deux faces et les vides entre deux jambages."""
    # les traits longs d'abord ; un trait court, dessiné à un demi-degré près, va à la direction du trait long dont il ne
    # s'écarte pas (les deux faces d'un retour de 9 po, à 45,0° et à 45,6°, ne se rencontraient pas)
    par_angle = defaultdict(list)
    for s in sorted(segs, key=lambda s: -math.hypot(s[2] - s[0], s[3] - s[1])):
        a, L = math.degrees(math.atan2(s[3] - s[1], s[2] - s[0])) % 180, math.hypot(s[2] - s[0], s[3] - s[1])
        pres = [(abs((a - g + 90) % 180 - 90), g) for g in par_angle]
        pres = [(e, g) for e, g in pres if e <= 3 and L * math.sin(math.radians(e)) <= TOL]
        par_angle[min(pres)[1] if pres else round(a) % 180].append(s)
    out = []
    for angle in sorted(par_angle):
        d = Direction(angle)
        faces = defaultdict(list)
        for s in par_angle[angle]:
            (u0, v0), (u1, v1) = d.uv(s[0], s[1]), d.uv(s[2], s[3])
            v = (v0 + v1) / 2
            k = next((q for q in faces if abs(q - v) <= TOL), v)
            faces[k].append((min(u0, u1), max(u0, u1)))
        perp = [s for s in par_angle.get((angle + 90) % 180, [])]
        for v0 in sorted(faces):
            for ep in epaisseurs:
                v1 = next((q for q in faces if abs(q - v0 - ep) <= TOL), None)
                if v1 is None:
                    continue
                axe = (v0 + v1) / 2
                # les deux faces ensemble ; une jonction (un autre mur qui arrive) n'interrompt pas la bande
                murs = unir(inter(unir(faces[v0]), unir(faces[v1])), jonction)
                # les jambages : les traits en travers, d'une face à l'autre
                jamb = []
                for s in perp:
                    (a0, b0), (a1, b1) = d.uv(s[0], s[1]), d.uv(s[2], s[3])
                    if abs(min(b0, b1) - v0) <= TOL + 0.1 and abs(max(b0, b1) - v1) <= TOL + 0.1:
                        jamb.append((a0 + a1) / 2)
                jamb = sorted(set(round(j, 2) for j in jamb))
                ouv = [(a, b) for a, b in zip(jamb, jamb[1:])
                       if 20 <= b - a <= ouv_max and sum(y - x for x, y in inter([(a, b)], murs)) < 1.0]
                if murs and (ouv or max(b - a for a, b in murs) > ep + 1.0):
                    out.append([d, axe, ep, murs, ouv])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--echange", required=True)
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--zone", required=True)
    ap.add_argument("--calques", required=True)
    ap.add_argument("--trait", type=float, default=1.56)
    ap.add_argument("--epaisseurs", default="6.0,9.0")
    ap.add_argument("--ouverture-max", type=float, default=112.0, help="points (112 = 6'-3\" à 18 pt = 1 pi)")
    ap.add_argument("--jonction", type=float, default=11.0, help="points : le vide d'un mur qui arrive en travers")
    ap.add_argument("--mini", type=float, default=0.25, help="pieds : un écart plus court ne se dit pas")
    ap.add_argument("--largeurs", action="store_true")
    ap.add_argument("--etiquettes", default="")
    ap.add_argument("--sauf", default="")
    ap.add_argument("--image")
    ap.add_argument("--dxf")
    ap.add_argument("--murs", default="MURS-INT")
    ap.add_argument("--muet", action="store_true")
    a = ap.parse_args()
    zone = [float(v) for v in a.zone.split(",")]
    e = json.loads(open(a.echange, encoding="utf-8").read())
    pi = next(1 / p["calibration"]["scale_factor"] for p in e["pages"] if p["page"] == a.page)
    vus = a.calques.split(",")
    cals = {c["cle"]: c["nom"] for c in e["calques"] if any(c["cle"] == v or c["nom"].startswith(v + " ") for v in vus)}
    if len(cals) != len(vus):
        print("calques trouvés : %s ; demandés : %s" % (cals, vus))
        return 2
    page = fitz.open(a.plan)[a.page - 1]
    if a.dxf:
        f = json.loads(open(a.dxf, encoding="utf-8").read())
        if f["page"] != a.page or abs(f["taille"][0] - page.rect.width) > 0.5:
            print("--dxf : la feuille %s est la page %d, pas la %d" % (f["feuille"], f["page"], a.page))
            return 2
        segs, larg = lire_calques(a.dxf, zone, a.murs.split(",")), Counter()
    else:
        segs, larg = lire_traits(page, zone, a.trait)
    if a.largeurs:
        print("largeurs de trait dans la zone :", sorted(larg.items()))
    polys, arcs, ep = lire_polygones(a.dxf, zone, a.murs.split(",")) if a.dxf else ([], [], None)
    M = murs_et_ouvertures(segs, ep or [float(v) for v in a.epaisseurs.split(",")], a.ouverture_max, a.jonction)
    if a.dxf:
        # deux faces de deux murs voisins ne font pas un mur : le milieu de la bande est dans un polygone, ou elle tombe
        for m in M:
            m[3] = [(x, y) for x, y in m[3] if any(dans(polys, *m[0].xy(x + (y - x) * k, m[1])) for k in (0.25, 0.5, 0.75))]
        M = [m for m in M if m[3]]
        print("épaisseurs au dessin (po) : %s ; portes battantes : %d" % (
            ", ".join("%g" % (round(v / pi * 12 * 8) / 8) for v in ep), len(arcs)))
    sauf = [(s.strip()[0], float(s.strip()[1:])) for s in a.sauf.split(",") if s.strip()]
    for s in sauf:
        if s[0] not in "xy" or not any(nom_axe(m[0], m[1])[0] == s[0] and abs(abs(m[1]) - s[1]) <= 1.0 for m in M):
            print("--sauf %s%.1f : aucun mur à cet axe" % s)
            return 2
    ecartes = [m for m in M if any(nom_axe(m[0], m[1])[0] == s[0] and abs(abs(m[1]) - s[1]) <= 1.0 for s in sauf)]
    M = [m for m in M if m not in ecartes]
    traces = []
    for m in e["mesures"]:
        if (m["page"] == a.page and m["calque_cle"] in cals and m["type"] == "polyline"
                and m["label"].startswith(tuple(a.etiquettes.split(","))) and not m["metadata"].get("isDeduction")):
            p = [(q["x"], q["y"]) for q in m["points"]]
            traces += [(m["cle"], p[i], p[i + 1]) for i in range(len(p) - 1)]
    print("page %d : %d faces de murs ; calques %s ; %d tracés%s" % (
        a.page, len(segs), ", ".join(cals.values()), len({t[0] for t in traces}),
        "" if a.muet else ", %.2f pi" % (sum(math.dist(t[1], t[2]) for t in traces) / pi)))
    ecarts, couvert = [], defaultdict(list)
    # 1. le tracé -> le mur
    for cle, p, q in traces:
        sur, L = [], math.dist(p, q)
        for i, (d, axe, ep, murs, ouv) in enumerate(M):
            (u0, v0), (u1, v1) = d.uv(*p), d.uv(*q)
            if abs(v0 - axe) > TOL_AXE or abs(v1 - axe) > TOL_AXE:
                continue
            iv = (min(u0, u1), max(u0, u1))
            couvert[i].append(iv)
            # le bout d'un tracé entre dans l'épaisseur du mur qu'il rejoint : la bande s'allonge d'une jonction
            sur += [(x - iv[0], y - iv[0]) for x, y in
                    inter([iv], unir([(m0 - a.jonction, m1 + a.jonction) for m0, m1 in murs] + list(ouv), a.jonction))]
        hors = moins([(0, L)], unir(sur))
        n = sum(y - x for x, y in hors) / pi
        if n >= a.mini:
            ecarts.append(("HORS MUR", cle, n, p, q))
    # 2. le plan -> le tracé
    for i, (d, axe, ep, murs, ouv) in enumerate(M):
        c = unir([(x - ep, y + ep) for x, y in couvert[i]])
        for genre, iv in (("MUR SANS TRACÉ", murs), ("OUVERTURE NON TRAVERSÉE", ouv)):
            for x, y in moins(iv, c):
                if (y - x) / pi >= a.mini:
                    ecarts.append((genre, "%s, mur de %.1f po" % (nom_axe(d, axe), ep / pi * 12), (y - x) / pi, d.xy(x, axe),
                                   d.xy(y, axe)))
    # 3. chaque porte battante -> un tracé le long de sa position fermée (l'arc : du battant ouvert au battant fermé)
    for poignee, p in arcs:
        c = None
        for k in range(len(p) // 2, len(p) // 2 + 1):      # le centre, par trois points de l'arc
            (x1, y1), (x2, y2), (x3, y3) = p[0], p[k], p[-1]
            D = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
            if abs(D) > 1e-6:
                q1, q2, q3 = x1 * x1 + y1 * y1, x2 * x2 + y2 * y2, x3 * x3 + y3 * y3
                c = ((q1 * (y2 - y3) + q2 * (y3 - y1) + q3 * (y1 - y2)) / D,
                     (q1 * (x3 - x2) + q2 * (x1 - x3) + q3 * (x2 - x1)) / D)
        if c is None:
            continue
        ok = False
        for bout in (p[0], p[-1]):
            L = math.dist(c, bout)
            ux, uy = (bout[0] - c[0]) / L, (bout[1] - c[1]) / L
            iv = []
            for cle, g, h in traces:
                v = [abs(-(q[0] - c[0]) * uy + (q[1] - c[1]) * ux) for q in (g, h)]
                if max(v) <= 14.0:
                    u = sorted((q[0] - c[0]) * ux + (q[1] - c[1]) * uy for q in (g, h))
                    iv.append((max(0, u[0]), min(L, u[1])))
            ok = ok or sum(y - x for x, y in unir([w for w in iv if w[1] > w[0]])) >= 0.85 * L
        if not ok:
            ecarts.append(("PORTE SANS TRACÉ", "arc %s, %.0f po" % (poignee, math.dist(c, p[0]) / pi * 12),
                           math.dist(c, p[0]) / pi, c, p[len(p) // 2]))
    n_ouv = sum(len(x[4]) for x in M)
    if ecartes:
        print("écartés par --sauf (comptés à un autre calque, à prouver) : %s%s" % (
            ", ".join(nom_axe(m[0], m[1]) for m in ecartes),
            "" if a.muet else " ; %.2f pi" % (sum(y - x for m in ecartes for x, y in m[3]) / pi)))
    if a.muet:
        print("au plan : %d axes de murs ; %d ouvertures" % (len(M), n_ouv))
    else:
        print("au plan : %d axes de murs, %.2f pi ; %d ouvertures, %.2f pi" % (
            len(M), sum(y - x for m in M for x, y in m[3]) / pi, n_ouv, sum(y - x for m in M for x, y in m[4]) / pi))
    for g, nom, L, p, q in sorted(ecarts, key=lambda t: (t[0], -t[2])):
        print("  %-24s %-28s %s   (%.1f ; %.1f) -> (%.1f ; %.1f)" % (
            g, nom, "" if a.muet else "%6.2f pi" % L, p[0], p[1], q[0], q[1]))
    for g in ("HORS MUR", "MUR SANS TRACÉ", "OUVERTURE NON TRAVERSÉE") + (("PORTE SANS TRACÉ",) if a.dxf else ()):
        print("  total %-24s %sen %d endroits" % (g, "" if a.muet else "%6.2f pi " % sum(t[2] for t in ecarts if t[0] == g),
                                                  sum(1 for t in ecarts if t[0] == g)))
    if a.image:
        sh = page.new_shape()
        for cle, p, q in traces:
            sh.draw_line(fitz.Point(p), fitz.Point(q))
        sh.finish(color=(0.1, 0.35, 0.9), width=1.6, stroke_opacity=0.6)
        for g, nom, L, p, q in ecarts:
            sh.draw_line(fitz.Point(p), fitz.Point(q))
            sh.finish(color=(0.9, 0, 0) if g == "HORS MUR" else (1, 0.5, 0) if g == "MUR SANS TRACÉ"
                      else (0.7, 0, 0.8) if g == "PORTE SANS TRACÉ" else (0, 0.6, 0.2),
                      width=3.2, stroke_opacity=0.75)
        sh.commit()
        page.get_pixmap(matrix=fitz.Matrix(2.4, 2.4), clip=fitz.Rect(*zone)).save(a.image)
        print("image :", a.image, "(bleu : les tracés ; rouge : hors mur ; orange : mur sans tracé ; vert : ouverture)")
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
