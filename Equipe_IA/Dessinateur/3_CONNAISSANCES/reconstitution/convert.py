#!/usr/bin/env python3
"""Reconstitution CAO des feuilles du plan de maison (PDF vectoriel -> DXF par calques, à l'échelle réelle en pouces)."""
import math, re, sys, warnings
warnings.filterwarnings("ignore")
import fitz
import ezdxf
from ezdxf.enums import TextEntityAlignment

SRC = "plans_source.pdf"  # chemin du PDF des plans à convertir
OUT = sys.argv[1]
ONLY = [int(a) for a in sys.argv[2:]] or [2, 3, 4, 5, 6]

S = 100.0 / 72.0         # pouces réels par point du PDF : dessin à l'échelle 1:50 (vérifié sur les cotes imprimées), feuille réduite de moitié
PW, PH = 792.0, 612.0    # page affichée (paysage), en points

SHEETS = {
    2: (1, "feuille-1_elevations-facade-droit", ["ÉLÉVATIONS", "FAÇADE ET CÔTÉ DROIT"], '1:50'),
    3: (2, "feuille-2_elevations-arriere-gauche", ["ÉLÉVATIONS", "ARRIÈRE ET CÔTÉ GAUCHE"], '1:50'),
    4: (3, "feuille-3_plan-des-fondations", ["PLAN DES", "FONDATIONS"], '1:50'),
    5: (4, "feuille-4_plan-du-rez-de-chaussee", ["PLAN DU", "REZ-DE-CHAUSSÉE"], '1:50'),
    6: (5, "feuille-5_coupes-de-murs", ["COUPES DE MURS", "ET DÉTAILS"], "INDIQUÉE"),
}

# Épaisseurs de trait (pt du PDF) -> (calque, graisse DXF en 1/100 mm sur papier ANSI C)
WEIGHTS = [  # seuil minimal, calque, graisse
    (1.0, "TRAIT-FORT", 70),
    (0.6, "TRAIT-NORMAL", 50),
    (0.43, "TRAIT-MOYEN", 35),
    (0.3, "TRAIT-FIN", 25),
    (0.0, "TRAIT-TRES-FIN", 18),
]
COTE_RE = re.compile(r"""^\s*(\d+\s*')?\s*-?\s*(\d+(\s+\d+/\d+)?|\d+/\d+)?\s*"?\s*$""")
COTE_RE2 = re.compile(r"""^\d+'(-\d+(\s?\d+/\d+)?")?$|^\d+(\s?\d+/\d+)?"$|^\d+'\s*-\s*\d+"$""")
TAG_RE = re.compile(r"^\d+\s*L?\s*x\s*\d+\s*[LH]?$", re.I)

LAYERS = {
    "TRAIT-FORT": "Traits forts : coupes, symboles, contours principaux",
    "TRAIT-NORMAL": "Traits normaux : murs, contours d'éléments",
    "TRAIT-MOYEN": "Traits moyens : détails et hachures principales",
    "TRAIT-FIN": "Traits fins : cotes, lignes d'attache, repères",
    "TRAIT-TRES-FIN": "Traits très fins : textures et motifs",
    "REMPLISSAGE": "Remplissages pleins : pointes de flèches, points de béton",
    "TEXTE-COTES": "Cotes en pieds-pouces",
    "TEXTE-OUVERTURES": "Étiquettes de portes et fenêtres",
    "TEXTE-NOTES": "Notes, pièces et légendes",
    "TEXTE-TITRES": "Titres de dessins",
    "CADRE": "Cadre de la feuille",
    "CARTOUCHE": "Cartouche",
}


def layer_for_width(w):
    for thr, name, lw in WEIGHTS:
        if w >= thr:
            return name, lw
    return WEIGHTS[-1][1], WEIGHTS[-1][2]


def convert(pno):
    num, fname, titre, echelle = SHEETS[pno]
    doc = fitz.open(SRC)
    page = doc[pno - 1]
    rm = page.rotation_matrix

    def P(pt):
        q = fitz.Point(pt) * rm
        return (q.x * S, (PH - q.y) * S)

    def in_cart(x, y):  # coordonnées non pivotées
        return x <= 238.0 and y >= 690.0

    dxf = ezdxf.new("R2010", setup=True)
    dxf.units = 1
    dxf.header["$INSUNITS"] = 1
    dxf.header["$MEASUREMENT"] = 0
    msp = dxf.modelspace()
    for n, d in LAYERS.items():
        lay = dxf.layers.add(n)
        lay.description = d
        lay.color = 7
    dxf.styles.add("PLAN", font="arial.ttf")

    drawings = page.get_drawings()
    n_lines = n_hatch = n_text = 0
    for d in drawings:
        r = d["rect"]
        w = d.get("width") or 0.0
        if w >= 1.9:      # cadre : redessiné plus bas
            continue
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if in_cart(cx, cy):
            continue
        stroke = d.get("color") is not None and d["type"] in ("s", "fs")
        fill = d.get("fill") is not None and d["type"] in ("f", "fs")
        # reconstitue les tracés (suites de segments connectés)
        runs, cur = [], []
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if cur and abs(cur[-1][0] - a.x) < 0.02 and abs(cur[-1][1] - a.y) < 0.02:
                    cur.append((b.x, b.y))
                else:
                    if len(cur) > 1:
                        runs.append(cur)
                    cur = [(a.x, a.y), (b.x, b.y)]
            elif it[0] == "qu":
                if len(cur) > 1:
                    runs.append(cur)
                cur = []
                q = it[1]
                runs.append([(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)])
            elif it[0] == "re":
                if len(cur) > 1:
                    runs.append(cur)
                cur = []
                q = it[1]
                runs.append([(q.x0, q.y0), (q.x1, q.y0), (q.x1, q.y1), (q.x0, q.y1), (q.x0, q.y0)])
            elif it[0] == "c":
                p1, p2, p3, p4 = it[1:5]
                pts = []
                for k in range(9):
                    t = k / 8
                    x = (1 - t) ** 3 * p1.x + 3 * (1 - t) ** 2 * t * p2.x + 3 * (1 - t) * t * t * p3.x + t ** 3 * p4.x
                    y = (1 - t) ** 3 * p1.y + 3 * (1 - t) ** 2 * t * p2.y + 3 * (1 - t) * t * t * p3.y + t ** 3 * p4.y
                    pts.append((x, y))
                if len(cur) > 1:
                    runs.append(cur)
                cur = []
                runs.append(pts)
        if len(cur) > 1:
            runs.append(cur)
        for run in runs:
            pts = [P(p) for p in run]
            closed = len(pts) > 2 and abs(pts[0][0] - pts[-1][0]) < 0.05 and abs(pts[0][1] - pts[-1][1]) < 0.05
            if closed:
                pts = pts[:-1]
            if fill:
                if len(pts) >= 3:
                    h = msp.add_hatch(color=7, dxfattribs={"layer": "REMPLISSAGE"})
                    h.paths.add_polyline_path(pts, is_closed=True)
                    n_hatch += 1
            if stroke:
                lname, lw = layer_for_width(w)
                attr = {"layer": lname, "lineweight": lw}
                if len(pts) == 2:
                    msp.add_line(pts[0], pts[1], dxfattribs=attr)
                else:
                    msp.add_lwpolyline(pts, close=closed, dxfattribs=attr)
                n_lines += 1

    # textes
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            dx, dy = l["dir"]
            # direction affichée
            ddx = rm.a * dx + rm.c * dy
            ddy = rm.b * dx + rm.d * dy
            ang = math.degrees(math.atan2(-ddy, ddx))
            for s in l["spans"]:
                t = s["text"]
                if not t.strip():
                    continue
                ox, oy = s["origin"]
                if in_cart(ox, oy):
                    continue
                x0, y0, x1, y1 = s["bbox"]
                bw, bh = x1 - x0, y1 - y0
                if abs(dx) > 0.95:
                    L = bw
                elif abs(dy) > 0.95:
                    L = bh
                else:
                    L = max(bw * math.sqrt(2) - bh, 1.0)
                size = s["size"] * S * 0.72
                p0 = P((ox, oy))
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                p1 = (p0[0] + ca * L * S, p0[1] + sa * L * S)
                tt = t.strip()
                if COTE_RE2.match(tt):
                    ly = "TEXTE-COTES"
                elif TAG_RE.match(tt):
                    ly = "TEXTE-OUVERTURES"
                elif s["size"] >= 7.5:
                    ly = "TEXTE-TITRES"
                else:
                    ly = "TEXTE-NOTES"
                e = msp.add_text(t.rstrip().upper(), height=size, dxfattribs={"layer": ly, "style": "PLAN", "rotation": ang})
                if L * S > 0.5 and len(t.strip()) > 1:
                    e.set_placement(p0, p1, align=TextEntityAlignment.FIT)
                else:
                    e.set_placement(p0, align=TextEntityAlignment.LEFT)
                n_text += 1

    # cadre et cartouche de reconstitution
    def rect_disp(x0u, y0u, x1u, y1u):
        pts = [P((x0u, y0u)), P((x1u, y0u)), P((x1u, y1u)), P((x0u, y1u))]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    fx0, fy0, fx1, fy1 = rect_disp(20.16, 11.76, 591.72, 688.08)      # zone de dessin
    cx0, cy0, cx1, cy1 = rect_disp(20.16, 693.72, 591.72, 774.0)      # colonne de droite
    for (a, b, c, e) in ((fx0, fy0, fx1, fy1), (cx0, cy0, cx1, cy1)):
        msp.add_lwpolyline([(a, b), (c, b), (c, e), (a, e)], close=True, dxfattribs={"layer": "CADRE", "lineweight": 100})
    kx0, ky0, kx1, ky1 = rect_disp(20.16, 693.72, 237.6, 774.0)       # emplacement du cartouche
    cartouche(msp, kx0, ky0, kx1, ky1, num, titre, echelle)
    return dxf, (fx0, fy0, cx1, cy1), fname, (n_lines, n_hatch, n_text)


def cartouche(msp, x0, y0, x1, y1, num, titre, echelle):
    """Cartouche neutre. y0 = bas, y1 = haut (axe y vers le haut)."""
    A = {"layer": "CARTOUCHE", "lineweight": 50}
    T = {"layer": "CARTOUCHE", "style": "PLAN"}
    W = x1 - x0

    def line(ya):
        msp.add_line((x0, ya), (x1, ya), dxfattribs=A)

    def txt(s, x, y, h, bold=False):
        msp.add_text(s, height=h, dxfattribs=T).set_placement((x, y), align=TextEntityAlignment.LEFT)

    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": "CARTOUCHE", "lineweight": 70})
    rows = [  # (hauteur, étiquette)
        (30, "FEUILLE"), (22, "ÉCHELLE"), (22, "DATE"), (36, "DESSIN"), (34, "RÉVISION"),
        (50, "PROJET"), (50, "SOURCE"), (30, "DESSINÉ PAR"),
    ]
    tot = sum(h for h, _ in rows)
    y = y0
    k = 1.0
    if tot > (y1 - y0):
        k = (y1 - y0) / tot
    pos = {}
    for h, lab in rows:
        h *= k
        pos[lab] = (y, y + h)
        y += h
        if y < y1 - 1e-6:
            line(y)
    pad = 3.0
    def label(lab, off=0):
        a, b = pos[lab]
        txt(lab, x0 + pad, b - 5.5, 2.4)
    for _, lab in rows:
        label(lab)
    a, b = pos["FEUILLE"];       txt(str(num), x0 + W - 38, a + 6, 18)
    a, b = pos["ÉCHELLE"];       txt(echelle, x0 + pad, a + 3.5, 4.2)
    a, b = pos["DATE"];          txt("NOVEMBRE 2026", x0 + pad, a + 10, 3.6); txt("Émission : 2026-11-04", x0 + pad, a + 3.5, 3.0)
    a, b = pos["DESSIN"];        txt(titre[0], x0 + pad, b - 14.5, 4.6); txt(titre[1] if len(titre) > 1 else "", x0 + pad, b - 22.5, 3.8)
    a, b = pos["RÉVISION"];      txt("0 — Émission initiale", x0 + pad, b - 13, 3.2); txt("(document d'exemple)", x0 + pad, b - 18.5, 3.0)
    a, b = pos["PROJET"]
    for i, s in enumerate(("MARIE TREMBLAY", "JEAN GAGNON", "123 RUE DES ÉRABLES", "VILLE-EXEMPLE (QC)")):
        txt(s, x0 + pad, b - 12.5 - 7.4 * i, 4.0)
    a, b = pos["SOURCE"]
    for i, s in enumerate(("Données fictives :", "plans d'exemple,", "non valides pour permis", "ni pour chantier.")):
        txt(s, x0 + pad, b - 12.5 - 6.3 * i, 3.1)
    a, b = pos["DESSINÉ PAR"];   txt("Entreprise Exemple", x0 + pad, a + 8, 4.0); txt("site web à indiquer", x0 + pad, a + 2.5, 3.0)


if __name__ == "__main__":
    for pno in ONLY:
        dxf, ext, fname, counts = convert(pno)
        dxf.saveas(f"{OUT}/{fname}.dxf")
        print(pno, fname, counts, [round(v) for v in ext])
