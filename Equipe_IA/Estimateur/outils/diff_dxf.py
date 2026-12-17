# -*- coding: utf-8 -*-
r"""Ce qui change d'une révision d'un plan .dwg à la suivante, au vecteur.

Pourquoi : une nouvelle révision d'un plan fait sa revue d'impact, le jour même. La part de Mathieu demande de
savoir, feuille par feuille, ce qui a bougé au dessin, sans s'en remettre à la liste écrite de la révision.

Il lit deux DXF (l'ODA les tire des .dwg) et n'écrit que le rapport et les images demandés. Aucune quantité, aucun prix.

C:/Dev/Dessinateur/_ENV/venv/Scripts/python.exe -I -X utf8 outils/diff_dxf.py AVANT.dxf APRES.dxf
      [--images DOSSIER --pdf APRES.pdf] [--calques MURS-INT,TOIT] [--long] [--pas 36000]

Une entité est reconnue à sa poignée, puis à son contenu : même poignée et même contenu, inchangée ; même contenu sous une
autre poignée, inchangée ; même poignée et autre contenu, MODIFIÉE ; le reste, RETIRÉE ou AJOUTÉE.
Le contenu : le calque, le type, les points au centième de pouce, le texte, la cote affichée et ses deux bouts.
Sa limite : un motif de hachure se compare par son contour (le rectangle) et son nom ; un bloc, par son nom, sa place, son
échelle et ses attributs, pas par son dessin ; le papier (le cartouche) se compare à part, par ses textes.
"""
import argparse
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.tools.text import plain_text

GEOMETRIE = ("MURS-EXT", "MURS-INT", "OUVERTURES", "VITRAGE", "TOIT", "FONDATION", "DALLE", "STRUCTURE", "ESCALIERS",
             "PLAFONDS", "COUPE")


def a2(v):
    return round(float(v) + 0.0, 2) + 0.0


def contenu(e):
    """(la signature, les points au modèle, le texte lisible)"""
    t, c = e.dxftype(), e.dxf.layer
    if t == "LINE":
        p = sorted([(a2(e.dxf.start[0]), a2(e.dxf.start[1])), (a2(e.dxf.end[0]), a2(e.dxf.end[1]))])
        return (c, t, tuple(p)), p, ""
    if t == "LWPOLYLINE":
        p = [(a2(x), a2(y)) for x, y in e.get_points("xy")]
        return (c, t, bool(e.closed), tuple(p)), p + (p[:1] if e.closed else []), ""
    if t in ("ARC", "CIRCLE"):
        x, y, r = a2(e.dxf.center[0]), a2(e.dxf.center[1]), a2(e.dxf.radius)
        g = (a2(e.dxf.start_angle), a2(e.dxf.end_angle)) if t == "ARC" else (0.0, 360.0)
        g1 = g[1] + (360 if g[1] <= g[0] else 0)
        p = [(x + r * math.cos(math.radians(g[0] + (g1 - g[0]) * i / 12)),
              y + r * math.sin(math.radians(g[0] + (g1 - g[0]) * i / 12))) for i in range(13)]
        return (c, t, x, y, r, g), p, ""
    if t == "TEXT":
        q = e.dxf.align_point if (e.dxf.halign or e.dxf.valign) and e.dxf.hasattr("align_point") else e.dxf.insert
        s = plain_text(e.dxf.text)
        return (c, t, s, a2(q[0]), a2(q[1]), a2(e.dxf.height), a2(e.dxf.rotation)), [(q[0], q[1])], s
    if t == "MTEXT":
        s = e.plain_text().replace("\n", " / ")
        q = e.dxf.insert
        return (c, t, s, a2(q[0]), a2(q[1])), [(q[0], q[1])], s
    if t == "DIMENSION":
        try:
            m = e.get_measurement()
            m = a2(m.magnitude if hasattr(m, "magnitude") else m)
        except Exception:
            m = None
        s = plain_text(e.dxf.get("text", "") or "") or "<>"
        pts = [e.dxf.get(k) for k in ("defpoint2", "defpoint3", "defpoint")]
        p = [(a2(q[0]), a2(q[1])) for q in pts if q is not None]
        return (c, t, s, m, tuple(p)), p[:2] or p, "%s (mesure %s po)" % (s, m)
    if t == "INSERT":
        q = e.dxf.insert
        s = e.dxf.name + " " + " ".join(a.dxf.text for a in e.attribs)
        return ((c, t, s, a2(q[0]), a2(q[1]), a2(e.dxf.xscale), a2(e.dxf.yscale), a2(e.dxf.rotation)),
                [(q[0], q[1])], s.strip())
    b = bbox.extents([e], fast=True)
    if not b.has_data:
        return (c, t, "vide"), [], ""
    p = [(a2(b.extmin[0]), a2(b.extmin[1])), (a2(b.extmax[0]), a2(b.extmin[1])), (a2(b.extmax[0]), a2(b.extmax[1])),
         (a2(b.extmin[0]), a2(b.extmax[1]))]
    n = (e.dxf.get("pattern_name", "") if t == "HATCH" else "")
    return (c, t, n, tuple(p)), p + p[:1], n


def lire(chemin):
    doc = ezdxf.readfile(chemin)
    d = {}
    for e in doc.modelspace():
        s, p, x = contenu(e)
        d[e.dxf.handle] = (s, p, x)
    feuilles = [n for n in doc.layout_names_in_taborder() if n != "Model"]
    papier = {}
    for n in feuilles:
        lay = doc.layout(n)
        c = Counter()
        for e in lay:
            if e.dxftype() in ("TEXT", "MTEXT", "INSERT"):
                x = contenu(e)[2]
                if x:
                    c[x] += 1
        papier[n] = c
    return doc, d, feuilles, papier


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("avant")
    ap.add_argument("apres")
    ap.add_argument("--images")
    ap.add_argument("--pdf")
    ap.add_argument("--calques", default="")
    ap.add_argument("--long", action="store_true", help="chaque entité, et non les premières de chaque calque")
    ap.add_argument("--pas", type=float, default=36000.0, help="l'écart entre deux feuilles au modèle, en pouces")
    a = ap.parse_args()
    d0, A, f0, pa = lire(a.avant)
    d1, B, f1, pb = lire(a.apres)
    print("avant : %d entités, %d feuilles ; après : %d entités, %d feuilles" % (len(A), len(f0), len(B), len(f1)))
    if f0 != f1:
        print("ATTENTION, les feuilles ne sont pas les mêmes :", f0, f1)
    k0, k1 = {x.dxf.name for x in d0.layers}, {x.dxf.name for x in d1.layers}
    print("calques ajoutés : %s ; retirés : %s" % (sorted(k1 - k0) or "aucun", sorted(k0 - k1) or "aucun"))

    reste0 = {h for h in A if h not in B or B[h][0] != A[h][0]}
    reste1 = {h for h in B if h not in A or A[h][0] != B[h][0]}
    par = defaultdict(list)
    for h in reste0:
        par[A[h][0]].append(h)
    for h in sorted(reste1):                     # le même contenu sous une autre poignée : inchangée
        s = B[h][0]
        if par.get(s):
            reste0.discard(par[s].pop())
            reste1.discard(h)
    mods = sorted(h for h in reste0 & reste1 if A[h][0][:2] == B[h][0][:2])
    ret = sorted(reste0 - set(mods))
    ajo = sorted(reste1 - set(mods))
    if not (mods or ret or ajo):
        print("au modèle : rien ne change")

    def feuille(p):
        if not p:
            return "?"
        k = int(math.floor((sum(q[0] for q in p) / len(p) + a.pas / 2) / a.pas))
        return f1[k] if 0 <= k < len(f1) else "hors feuille"

    vus = set(a.calques.split(",")) if a.calques else None
    T = defaultdict(lambda: defaultdict(lambda: {"modifiée": [], "retirée": [], "ajoutée": []}))
    for h in mods:
        T[feuille(B[h][1])][A[h][0][0]]["modifiée"].append(h)
    for h in ret:
        T[feuille(A[h][1])][A[h][0][0]]["retirée"].append(h)
    for h in ajo:
        T[feuille(B[h][1])][B[h][0][0]]["ajoutée"].append(h)

    def lieu(p):
        x, y = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
        return "(%.0f ; %.0f)" % (x, y)

    def dim(p):
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        return "%.1f x %.1f po" % (max(xs) - min(xs), max(ys) - min(ys))

    ordre = {n: i for i, n in enumerate(f1)}
    for f in sorted(T, key=lambda n: ordre.get(n, 99)):
        print("\n=== %s" % f)
        for c in sorted(T[f], key=lambda n: (n not in GEOMETRIE, n)):
            if vus and c not in vus:
                continue
            t = T[f][c]
            print("  %-12s %s" % (c, " ; ".join("%d %s%s" % (len(t[g]), g, "s" if len(t[g]) > 1 else "")
                                              for g in ("modifiée", "retirée", "ajoutée") if t[g])))
            n = 0
            for g in ("modifiée", "retirée", "ajoutée"):
                for h in t[g]:
                    n += 1
                    if n > 12 and not a.long:
                        continue
                    if g == "modifiée":
                        s0, s1, p0, p1 = A[h][2], B[h][2], A[h][1], B[h][1]
                        quoi = ("« %s » -> « %s »" % (s0, s1) if s0 != s1 else
                                "%s : %s %s -> %s %s" % (A[h][0][1], lieu(p0), dim(p0), lieu(p1), dim(p1)))
                    else:
                        _, p, s = (A if g == "retirée" else B)[h]
                        quoi = ("« %s » %s" % (s, lieu(p)) if s else "%s %s %s" % (
                            (A if g == "retirée" else B)[h][0][1], lieu(p) if p else "", dim(p) if p else ""))
                    print("      %-9s %-6s %s" % (g, h, quoi[:230]))
            if n > 12 and not a.long:
                print("      … et %d autres (--long)" % (n - 12))
    print("\n=== Au papier (le cartouche, les textes)")
    memes = Counter()
    for f in f1:
        m, p = pa.get(f, Counter()) - pb[f], pb[f] - pa.get(f, Counter())
        if m or p:
            memes[(tuple(sorted(m.elements())), tuple(sorted(p.elements())))] += 1
            if memes[(tuple(sorted(m.elements())), tuple(sorted(p.elements())))] == 1:
                print("  %s : retiré %s ; ajouté %s" % (f, [x[:150] for x in m.elements()], [x[:150] for x in p.elements()]))
    if memes:
        print("  (les mêmes changements, sur d'autres feuilles : %s)" % [v for v in memes.values()])
    else:
        print("  rien ne change")

    print("\n=== En bref, la géométrie seulement (les calques qui portent une mesure)")
    for f in f1:
        g = {c: sum(len(v) for v in T[f][c].values()) for c in GEOMETRIE if c in T[f]}
        co = sum(len(v) for v in T[f]["COTES"].values()) if "COTES" in T[f] else 0
        print("  %-6s %s%s" % (f, ", ".join("%s %d" % x for x in g.items()) or "rien", " ; cotes %d" % co if co else ""))

    if a.images:
        import pymupdf
        Path(a.images).mkdir(parents=True, exist_ok=True)
        pdf = pymupdf.open(a.pdf)
        for num, f in enumerate(f1):
            if f not in T or not any(c in GEOMETRIE or c == "COTES" for c in T[f]):
                continue
            page, lay = pdf[num], d1.layout(f)
            larg = lay.dxf.paper_width / 25.4
            if lay.dxf.plot_rotation in (1, 3):
                larg = lay.dxf.paper_height / 25.4
            ech, H = page.rect.width / larg, page.rect.height
            vues = []
            for v in lay.query("VIEWPORT"):
                if v.dxf.get("id", 0) != 1 and v.dxf.view_height:
                    s = v.dxf.height / v.dxf.view_height
                    vues.append((v.dxf.center, v.dxf.width, v.dxf.height, v.dxf.view_center_point, s))
            sh, fait = page.new_shape(), 0
            for c in T[f]:
                if c not in GEOMETRIE and c != "COTES":
                    continue
                for g, src, coul in (("retirée", A, (0.9, 0, 0)), ("modifiée", A, (1, 0.5, 0)), ("ajoutée", B, (0, 0.6, 0.2)),
                                     ("modifiée", B, (0, 0.3, 0.9))):
                    for h in T[f][c][g]:
                        p = src[h][1]
                        for cen, w, ht, mod, s in vues:
                            if len(p) < 2 or not any(abs(x - mod[0]) <= w / s / 2 and abs(y - mod[1]) <= ht / s / 2
                                                     for x, y in p):
                                continue
                            q = [pymupdf.Point((cen[0] + (x - mod[0]) * s) * ech, H - (cen[1] + (y - mod[1]) * s) * ech)
                                 for x, y in p]
                            sh.draw_polyline(q)
                            sh.finish(color=coul, width=2.6, stroke_opacity=0.6)
                            fait += 1
            if fait:
                sh.commit()
                page.get_pixmap(dpi=100).save(str(Path(a.images) / (f + ".png")))
        print("images : %s (rouge : retiré ; vert : ajouté ; orange -> bleu : modifié, avant -> après)" % a.images)
    return 0


if __name__ == "__main__":
    sys.exit(main())
