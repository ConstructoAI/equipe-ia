# -*- coding: utf-8 -*-
r"""Du dessin vers le métré, pour le revêtement : chaque trait de latte (ou de bardeau de mur) dessiné aux élévations est-il
dans une mesure de revêtement de l'échange ? (Un revêtement ou un mur de pignon monte jusqu'à la rive : un tracé qui
s'arrête sous la rive des pignons oublie une bande.)

Les traits gris horizontaux de la couleur des lattes se lisent au PDF ; ceux du toit (bardeaux d'asphalte) ont la même couleur :
on les reconnaît à leur écartement, ou on les écarte par une zone nommée au fichier des zones. Chaque trait se découpe au pas de
1 pt ; un morceau hors de toute mesure brute (les déductions ne comptent pas : une latte n'est pas dessinée dans une fenêtre) est
« sans mesure ». Sortie : une image par page (vert : mesuré ; rouge : dessiné sans mesure ; bleu : le tracé), et la liste des
amas rouges avec leur aire approchée (longueur × écartement).

Usage : python -I -X utf8 -B lattes_contre_faces.py <plan.pdf> <échange.json> <dossier de sortie> <variable> <page>:<x0,y0,x1,y1>[:pt/pi] …
Des quantités seulement."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import fitz

GRIS, LARG = 0.65, 0.6


def dedans(x, y, poly):
    n, oui = len(poly), False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            oui = not oui
    return oui


def principal(pdf, echange, sortie, var, zones):
    e = json.loads(Path(echange).read_text(encoding="utf-8"))
    doc, sortie = fitz.open(pdf), Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    total = 0
    for z in zones:
        morceaux = z.split(":")
        pg, boite, ppp = int(morceaux[0]), fitz.Rect(*[float(v) for v in morceaux[1].split(",")]), float(morceaux[2])
        nom = morceaux[3] if len(morceaux) > 3 else "p%d" % pg
        page = doc[pg - 1]
        polys = [(m["cle"], [(p["x"], p["y"]) for p in m["points"]]) for m in e["mesures"]
                 if m["page"] == pg and m["type"] == "area" and m["label"] == var and not m["metadata"].get("isDeduction")]
        traits = []
        for g in page.get_drawings():
            col, w = g.get("color"), g.get("width") or 0
            if not col or abs(col[0] - GRIS) > .03 or abs(w - LARG) > .1:
                continue
            for it in g["items"]:
                if it[0] == "l" and abs(it[1].y - it[2].y) < .15 and abs(it[1].x - it[2].x) > 2:
                    x0, x1, y = min(it[1].x, it[2].x), max(it[1].x, it[2].x), it[1].y
                    if boite.x0 <= (x0 + x1) / 2 <= boite.x1 and boite.y0 <= y <= boite.y1:
                        traits.append((y, x0, x1))
        traits.sort()
        # l'écartement au voisin le plus proche qui le recouvre : les bardeaux du toit sont serrés
        def ecart(t):
            e0 = [abs(t[0] - u[0]) for u in traits if abs(t[0] - u[0]) > .3 and min(t[2], u[2]) - max(t[1], u[1]) > 3]
            return min(e0) if e0 else None
        rouge, vert, ecarts = [], [], defaultdict(int)
        for t in traits:
            k = ecart(t)
            ecarts[round(k, 1) if k else None] += 1
            x = t[1] + .5
            debut, etat = t[1], None
            while x <= t[2] + .01:
                ok = any(dedans(x, t[0] + .05, p) or dedans(x, t[0] - .05, p) for _c, p in polys)
                if etat is None:
                    etat = ok
                if ok != etat:
                    (vert if etat else rouge).append((t[0], debut, x - .5, k))
                    debut, etat = x - .5, ok
                x += 1
            (vert if etat else rouge).append((t[0], debut, t[2], k))
        rouge = [r for r in rouge if r[2] - r[1] >= 2]
        z4 = 3
        pm = page.get_pixmap(matrix=fitz.Matrix(1, 1), clip=boite)     # la page sert de fond
        sh = fitz.open()
        np = sh.new_page(width=boite.width, height=boite.height)
        np.show_pdf_page(np.rect, doc, pg - 1, clip=boite)
        for lst, coul, w in ((vert, (0, .6, .15), .7), (rouge, (.9, 0, 0), 1.6)):
            for y, a, b, _k in lst:
                np.draw_line((a - boite.x0, y - boite.y0), (b - boite.x0, y - boite.y0), color=coul, width=w)
        for _c, p in polys:
            q = [fitz.Point(x - boite.x0, y - boite.y0) for x, y in p]
            np.draw_polyline(q + [q[0]], color=(0, .2, .9), width=.8)
        f = sortie / ("lattes_%s.png" % nom)
        np.get_pixmap(matrix=fitz.Matrix(z4, z4)).save(f)
        # les amas rouges : les traits voisins (moins de 1,5 écartement) qui se recouvrent
        amas = []
        for r in sorted(rouge):
            for a in amas:
                if any(abs(r[0] - s[0]) <= 13 and min(r[2], s[2]) - max(r[1], s[1]) > -2 for s in a):
                    a.append(r)
                    break
            else:
                amas.append([r])
        print("=== %s (p. %d) : %d traits ; écartements %s" % (nom, pg, len(traits), dict(sorted(
            ((k, v) for k, v in ecarts.items() if v > 5), key=lambda x: -x[1]))))
        for a in sorted(amas, key=lambda a: -sum(s[2] - s[1] for s in a)):
            lg = sum(s[2] - s[1] for s in a)
            pas = sorted(s[3] or 8.4 for s in a)[len(a) // 2]
            aire = lg * pas / ppp / ppp
            if aire < .3:
                continue
            total += 1
            print("  x %.0f–%.0f, y %.0f–%.0f : %d traits, pas %.1f pt, environ %.1f pi²" % (
                min(s[1] for s in a), max(s[2] for s in a), min(s[0] for s in a), max(s[0] for s in a), len(a), pas, aire))
        print("   image :", f)
    print("amas sans mesure :", total)


if __name__ == "__main__":
    if len(sys.argv) < 6:
        raise SystemExit(__doc__)
    principal(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
