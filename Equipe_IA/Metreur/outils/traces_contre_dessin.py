# -*- coding: utf-8 -*-
r"""Les tracés d'un métré d'avant, contre le dessin d'une nouvelle révision.

Pourquoi : un plan révisé ne se refait pas en aveugle. Chaque tracé du métré d'avant est confronté au dessin qu'il suivait
et au dessin neuf (les deux feuilles sorties par lire_dxf.py, dans le même repère de page) :
  - TIENT : ses arêtes suivent encore un trait, et rien n'a changé à côté ;
  - À REVOIR : un trait de géométrie a changé sur lui ou tout près (moins de --pres points), ou ses arêtes ont perdu leur
    trait ;
Un tracé qui ne suivait aucun trait (l'axe d'une cloison, une ligne de calcul) se juge aux traits à moins de --autour points
de lui, la demi-épaisseur d'un mur : rien n'y a changé, il tient.
Il ne mesure rien : il dit quoi regarder. Un texte changé (une hauteur, une composition, un nombre écrit) ne se voit pas
ici : la liste de la révision et diff_dxf.py le disent. Aucune quantité, aucun prix ; il n'écrit rien.

python -B -X utf8 traces_contre_dessin.py --echange <échange d'avant>.json --avant <feuilles d'avant> --apres <feuilles>
       [--pres 2.0] [--calques-du-dessin MURS-EXT,…] [--tout]
"""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

GEOMETRIE = ("MURS-EXT", "MURS-INT", "OUVERTURES", "VITRAGE", "TOIT", "FONDATION", "DALLE", "STRUCTURE", "ESCALIERS",
             "PLAFONDS", "COUPE", "0")


def segments(feuille, calques):
    """{(calque, segment arrondi)} et leur liste, pour une feuille."""
    out = {}
    for cal, genre, poignee, vue, ferme, p in feuille["traits"]:
        if calques and cal not in calques:
            continue
        for a, b in zip(p, p[1:] + (p[:1] if ferme else [])):
            if math.dist(a, b) < 0.3:
                continue
            q = sorted([(round(a[0] * 4) / 4, round(a[1] * 4) / 4), (round(b[0] * 4) / 4, round(b[1] * 4) / 4)])
            out[(cal, tuple(q[0]), tuple(q[1]))] = (a, b)
    return out


def grille(segs, pas=24.0):
    g = defaultdict(list)
    for a, b in segs:
        n = max(1, int(math.dist(a, b) / (pas / 2)))
        vus = set()
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            vus.add((int(x // pas), int(y // pas)))
        for c in vus:
            g[c].append((a, b))
    return g


def distance(g, x, y, pas=24.0):
    i, j, m = int(x // pas), int(y // pas), 99.0
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for a, b in g.get((i + di, j + dj), ()):
                L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
                t = max(0.0, min(1.0, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / L2)) if L2 else 0.0
                m = min(m, math.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])))
    return m


def echantillons(m):
    p = [(q["x"], q["y"]) for q in m["points"]]
    if m["type"] == "count" or len(p) < 2:
        return p, []
    aretes = list(zip(p, p[1:] + (p[:1] if m["type"] == "area" else [])))
    pts = []
    for a, b in aretes:
        n = max(1, int(math.dist(a, b) / 4.0))
        pts += [(a[0] + (b[0] - a[0]) * (i + 0.5) / n, a[1] + (b[1] - a[1]) * (i + 0.5) / n) for i in range(n)]
    return pts, aretes


def main():
    ap = argparse.ArgumentParser()
    for o in ("--echange", "--avant", "--apres"):
        ap.add_argument(o, required=True)
    ap.add_argument("--pres", type=float, default=2.0, help="points : un trait changé à moins de cela touche le tracé")
    ap.add_argument("--sur", type=float, default=0.75, help="points : un tracé « sur » un trait")
    ap.add_argument("--autour", type=float, default=7.0, help="points : pour un tracé qui ne suit aucun trait")
    ap.add_argument("--calques-du-dessin", default="")
    ap.add_argument("--tout", action="store_true", help="dire aussi chaque tracé qui tient")
    a = ap.parse_args()
    cal = set(a.calques_du_dessin.split(",")) if a.calques_du_dessin else set(GEOMETRIE)
    e = json.loads(Path(a.echange).read_text(encoding="utf-8"))
    noms = {c["cle"]: c["nom"] for c in e["calques"]}

    def feuilles(d):
        r = json.loads((Path(d) / "repere.json").read_text(encoding="utf-8"))
        return {v["page"]: json.loads((Path(d) / (n + ".json")).read_text(encoding="utf-8")) for n, v in r.items()}

    F0, F1 = feuilles(a.avant), feuilles(a.apres)
    etat, par = {}, defaultdict(Counter)
    detail = defaultdict(list)
    for page in sorted({m["page"] for m in e["mesures"]}):
        s0, s1 = segments(F0[page], cal), segments(F1[page], cal)
        bouge = [s0[k] for k in s0.keys() - s1.keys()] + [s1[k] for k in s1.keys() - s0.keys()]
        g0, g1, gb = grille(s0.values()), grille(s1.values()), grille(bouge)
        for m in (m for m in e["mesures"] if m["page"] == page):
            pts, aretes = echantillons(m)
            if not pts:
                continue
            if aretes:
                f0 = sum(distance(g0, *p) <= a.sur for p in pts) / len(pts)
                f1 = sum(distance(g1, *p) <= a.sur for p in pts) / len(pts)
                fb = sum(distance(gb, *p) <= (a.pres if f0 >= 0.5 else a.autour) for p in pts) / len(pts)
                q = "À REVOIR" if fb >= 0.08 or (f0 >= 0.5 and f1 < f0 - 0.08) else "TIENT"
            else:
                f0 = f1 = None
                fb = sum(distance(gb, *p) <= 9.0 for p in pts) / len(pts)      # un point vise un objet : 6 po autour
                q = "À REVOIR" if fb else "TIENT"
            etat[m["cle"]] = q
            par[(page, F1[page]["feuille"])][q] += 1
            detail[q].append((F1[page]["feuille"], noms[m["calque_cle"]], m["cle"], m["type"], m["label"],
                              f0, f1, fb, len(m["points"])))
    print("%d mesures : %s" % (len(etat), dict(Counter(etat.values()))))
    for (page, f), c in sorted(par.items()):
        print("  %-6s p. %2d : %s" % (f, page, ", ".join("%s %d" % x for x in sorted(c.items()))))
    for q in ("À REVOIR",) + (("TIENT",) if a.tout else ()):
        print("\n=== %s" % q)
        av = None
        for f, n, cle, t, lab, f0, f1, fb, k in sorted(detail[q], key=lambda x: (x[1], x[0], x[2])):
            if n != av:
                print("  %s" % n[:110])
                av = n
            print("      %-6s %-6s %-8s %-34s %s" % (f, cle, t, lab[:34], "points près d'un trait changé : %.0f %%" % (100 * fb)
                                                  if f0 is None else "sur un trait : %.0f %% -> %.0f %% ; trait changé tout près : "
                                                  "%.0f %%" % (100 * f0, 100 * f1, 100 * fb)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
