# -*- coding: utf-8 -*-
r"""Lit un DXF de Jessica et en sort, par feuille, la géométrie utile à un métré, en points du PDF. Il se lance par
preparer_dwg.py ; il n'écrit que dans le dossier de sortie donné.

Aucune quantité : des traits, des textes, des cotes écrites, chacun avec son calque, sa poignée et sa position.

C:/Dev/Dessinateur/_ENV/venv/Scripts/python.exe -I -X utf8 outils/lire_dxf.py <plan.dxf> <plan.pdf> <dossier de sortie>
Il lui faut ezdxf et pymupdf : le Python de l'atelier de Jessica (C:\Dev\Dessinateur\_ENV\venv) les a ; celui du
poste, seulement si on les y a installés (pip install ezdxf).

Ce que chaque feuille donne (`A-103.json`) :
  - `fenetres` : les fenêtres de la présentation (le rectangle au papier, le centre au modèle, l'échelle) ;
  - `traits` : [calque, type, poignée, fenêtre, fermé, [[x, y], …]] en points du PDF, la page telle que PyMuPDF la lit ;
  - `textes` : [calque, texte, x, y, hauteur, angle] ;
  - `cotes` : [texte affiché, la mesure en pouces, la poignée, les deux points mesurés].
Et `repere.json` : le passage modèle → page de chaque fenêtre, avec l'écart vérifié sur les traits du PDF.
"""
import json
import math
import statistics
import sys
from pathlib import Path

import ezdxf
import pymupdf as fitz
from ezdxf.tools.text import plain_text

if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
DXF, PDF, SORTIE = sys.argv[1], sys.argv[2], Path(sys.argv[3])
SORTIE.mkdir(parents=True, exist_ok=True)
doc = ezdxf.readfile(DXF)
msp = doc.modelspace()
pdf = fitz.open(PDF)
noms = [n for n in doc.layout_names_in_taborder() if n != "Model"]
if len(noms) != len(pdf):
    raise SystemExit("le DXF a %d feuilles, le PDF %d pages" % (len(noms), len(pdf)))


def pas_arc(c, r, a0, a1):
    if a1 <= a0:
        a1 += 360
    n = max(6, int((a1 - a0) / 7.5))
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def points(e):
    t = e.dxftype()
    if t == "LINE":
        return [tuple(e.dxf.start)[:2], tuple(e.dxf.end)[:2]], False
    if t == "LWPOLYLINE":
        return [(x, y) for x, y in e.get_points("xy")], bool(e.closed)
    if t == "ARC":
        return pas_arc(e.dxf.center, e.dxf.radius, e.dxf.start_angle, e.dxf.end_angle), False
    if t == "CIRCLE":
        return pas_arc(e.dxf.center, e.dxf.radius, 0, 360), True
    return None, False


# --- le modèle, une seule fois
traits, textes, cotes = [], [], []
for e in msp:
    t = e.dxftype()
    if t in ("LINE", "LWPOLYLINE", "ARC", "CIRCLE"):
        p, f = points(e)
        traits.append((e.dxf.layer, t, e.dxf.handle, f, p))
    elif t == "TEXT":
        p = e.dxf.align_point if (e.dxf.halign or e.dxf.valign) and e.dxf.hasattr("align_point") else e.dxf.insert
        textes.append((e.dxf.layer, plain_text(e.dxf.text), p[0], p[1], e.dxf.height, e.dxf.rotation))
    elif t == "MTEXT":
        textes.append((e.dxf.layer, e.plain_text().replace("\n", " / "), e.dxf.insert[0], e.dxf.insert[1],
                       e.dxf.char_height, e.dxf.rotation))
    elif t == "INSERT":
        textes.append(("BLOC:" + e.dxf.name, " ".join(a.dxf.text for a in e.attribs), e.dxf.insert[0], e.dxf.insert[1], 0,
                       e.dxf.rotation))
    elif t == "DIMENSION":
        try:
            m = e.get_measurement()
            m = float(m) if not hasattr(m, "magnitude") else m.magnitude
        except Exception:
            m = None
        a = e.dxf.get("defpoint2")
        b = e.dxf.get("defpoint3")
        if a is None or b is None:
            continue
        tx = e.dxf.get("text", "") or ""
        cotes.append((plain_text(tx) if tx else "<>", m, e.dxf.handle, tuple(a)[:2], tuple(b)[:2], e.dxf.layer))

repere = {}
for num, nom in enumerate(noms):
    lay = doc.layout(nom)
    page = pdf[num]
    W, H = page.rect.width, page.rect.height
    larg, haut = lay.dxf.paper_width / 25.4, lay.dxf.paper_height / 25.4      # le DXF garde le papier en millimètres
    if lay.dxf.plot_rotation in (1, 3):
        larg, haut = haut, larg
    ech = W / larg
    vues = []
    for v in lay.query("VIEWPORT"):
        if v.dxf.get("id", 0) == 1 or not v.dxf.view_height:
            continue
        s = v.dxf.height / v.dxf.view_height
        vues.append({"papier": [v.dxf.center[0], v.dxf.center[1], v.dxf.width, v.dxf.height],
                     "modele": [v.dxf.view_center_point[0], v.dxf.view_center_point[1]], "s": s})
    vues.sort(key=lambda q: -q["papier"][2] * q["papier"][3])

    def vers_page(v, x, y):
        px = v["papier"][0] + (x - v["modele"][0]) * v["s"]
        py = v["papier"][1] + (y - v["modele"][1]) * v["s"]
        return px * ech, H - py * ech

    def dedans(v, x, y, marge=0.0):
        return (abs(x - v["modele"][0]) <= v["papier"][2] / v["s"] / 2 + marge
                and abs(y - v["modele"][1]) <= v["papier"][3] / v["s"] / 2 + marge)

    sortie = {"feuille": nom, "page": num + 1, "taille": [W, H], "fenetres": vues, "traits": [], "textes": [], "cotes": []}
    for k, v in enumerate(vues):
        for cal, t, h, f, p in traits:
            if any(dedans(v, x, y) for x, y in p):
                sortie["traits"].append([cal, t, h, k, f, [[round(c, 3) for c in vers_page(v, x, y)] for x, y in p]])
        for cal, tx, x, y, ht, rot in textes:
            if dedans(v, x, y):
                a, b = vers_page(v, x, y)
                sortie["textes"].append([cal, tx, round(a, 2), round(b, 2), round(ht * v["s"] * ech, 2), round(rot, 1)])
        for tx, m, h, a, b, cal in cotes:
            if dedans(v, *a) or dedans(v, *b):
                sortie["cotes"].append([tx, None if m is None else round(m, 4), h,
                                        [round(c, 3) for c in vers_page(v, *a)], [round(c, 3) for c in vers_page(v, *b)]])

    # --- l'écart : les sommets des murs et de la fondation, contre les sommets des traits du PDF
    som = set()
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                som.add((round(it[1].x, 2), round(it[1].y, 2)))
                som.add((round(it[2].x, 2), round(it[2].y, 2)))
            elif it[0] == "re":
                r = it[1]
                for c in ((r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)):
                    som.add((round(c[0], 2), round(c[1], 2)))
    grille = {}
    for x, y in som:
        grille.setdefault((int(x // 4), int(y // 4)), []).append((x, y))
    ec, dxy = [], []
    for cal, t, h, k, f, p in sortie["traits"]:
        if cal in ("MURS-INT", "MURS-EXT", "FONDATION", "TOIT", "COUPE") and k == 0:
            for x, y in p[:8]:
                best = None
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        for a, b in grille.get((int(x // 4) + i, int(y // 4) + j), ()):
                            dd = math.hypot(a - x, b - y)
                            if best is None or dd < best[0]:
                                best = (dd, a - x, b - y)
                ec.append(best[0] if best else 9.99)
                if best:
                    dxy.append((best[1], best[2]))
    sortie["ecart_median_pt"] = round(statistics.median(ec), 3) if ec else None
    sortie["ecart_90_pt"] = round(sorted(ec)[int(len(ec) * 0.9)], 3) if ec else None
    dec = [round(statistics.median(c), 3) for c in zip(*dxy)] if dxy else None
    repere[nom] = {"decalage_median_pt": dec, "page": num + 1, "taille": [W, H], "rotation": page.rotation, "papier_po": [round(larg, 2), round(haut, 2)],
                   "fenetres": vues, "sommets": len(ec), "ecart_median_pt": sortie["ecart_median_pt"],
                   "ecart_90_pt": sortie["ecart_90_pt"]}
    (SORTIE / (nom + ".json")).write_text(json.dumps(sortie, ensure_ascii=False), encoding="utf-8")
    print("%-6s p. %2d  %5.0f x %4.0f pt, rot %3d  papier %.1f x %.1f po  échelle page %.3f pt/po  fenêtres %d  traits %5d  "
          "textes %4d  cotes %3d  | écart médian %s, 90 %% %s pt, décalage %s (%d sommets)" % (
              nom, num + 1, W, H, page.rotation, larg, haut, ech, len(vues), len(sortie["traits"]), len(sortie["textes"]),
              len(sortie["cotes"]), sortie["ecart_median_pt"], sortie["ecart_90_pt"], dec, len(ec)))
(SORTIE / "repere.json").write_text(json.dumps(repere, ensure_ascii=False, indent=1), encoding="utf-8")
