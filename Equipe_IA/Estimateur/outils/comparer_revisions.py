r"""Compare, feuille par feuille, deux jeux de plans PDF de même format : la révision de mon dernier métré (A) et la
nouvelle (B), pour la part de Mathieu à la revue d'impact d'une révision (le savoir, § 2 et § 6). UN MODÈLE (sur deux
révisions tirées du même DWG modifié, le décalage est nul ; les sorties vont au dossier de travail, par exemple
C:\Dev\Metres\<NNN>-revue\). Il ne recale qu'un décalage de ±24 px : un plan redessiné, à une autre échelle ou mis
en page autrement, ne se superpose pas (le décalage trouvé le dit ; regarder alors les feuilles côte à côte).
Lecture seule. Rend chaque page en gris, recale la seconde sur la première (le décalage entier qui superpose le mieux
l'encre), puis marque l'encre de l'une sans l'autre (après une dilatation de tolérance). Sort, par page : la part
d'encre changée et les zones changées (en pouces, depuis le coin haut gauche), et une image de différence
(rouge : seulement dans A ; bleu : seulement dans B ; gris : commun).
Usage : python -I -B -X utf8 comparer_revisions.py <A.pdf> <B.pdf> <dossier_sortie> [dpi]
"""
import os
import sys

import fitz
import numpy as np

if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
A, B, SORTIE = sys.argv[1], sys.argv[2], sys.argv[3]
DPI = int(sys.argv[4]) if len(sys.argv) > 4 else 36
os.makedirs(SORTIE, exist_ok=True)


def encre(page):
    pix = page.get_pixmap(dpi=DPI, colorspace=fitz.csGRAY, alpha=False)
    g = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    return g < 160


def dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx == 0 and dy == 0:
                continue
            s = np.roll(np.roll(m, dy, axis=0), dx, axis=1)
            out |= s
    return out


def recale(a, b, maxd=24):
    # le décalage (dy, dx) de b qui recouvre le plus l'encre de a ; sur des masques réduits d'abord
    best = (-1, 0, 0)
    af = a.astype(np.float32)
    for dy in range(-maxd, maxd + 1, 2):
        for dx in range(-maxd, maxd + 1, 2):
            s = (af * np.roll(np.roll(b, dy, axis=0), dx, axis=1)).sum()
            if s > best[0]:
                best = (s, dy, dx)
    _, by, bx = best
    for dy in range(by - 2, by + 3):
        for dx in range(bx - 2, bx + 3):
            s = (af * np.roll(np.roll(b, dy, axis=0), dx, axis=1)).sum()
            if s > best[0]:
                best = (s, dy, dx)
    return best[1], best[2]


def zones(m, cell):
    # les cases (cell x cell px) où il y a du changement, regroupées en rectangles par voisinage
    h, w = m.shape
    gh, gw = (h + cell - 1) // cell, (w + cell - 1) // cell
    grille = np.zeros((gh, gw), dtype=np.int64)
    for i in range(gh):
        for j in range(gw):
            grille[i, j] = m[i * cell:(i + 1) * cell, j * cell:(j + 1) * cell].sum()
    vu = np.zeros_like(grille, dtype=bool)
    out = []
    for i in range(gh):
        for j in range(gw):
            if grille[i, j] > 3 and not vu[i, j]:
                pile, cases = [(i, j)], []
                vu[i, j] = True
                while pile:
                    y, x = pile.pop()
                    cases.append((y, x))
                    for yy in range(y - 1, y + 2):
                        for xx in range(x - 1, x + 2):
                            if 0 <= yy < gh and 0 <= xx < gw and not vu[yy, xx] and grille[yy, xx] > 3:
                                vu[yy, xx] = True
                                pile.append((yy, xx))
                ys = [c[0] for c in cases]
                xs = [c[1] for c in cases]
                total = sum(grille[c] for c in cases)
                out.append((total, min(xs) * cell / DPI, min(ys) * cell / DPI, (max(xs) + 1) * cell / DPI,
                            (max(ys) + 1) * cell / DPI))
    out.sort(reverse=True)
    return out


da, db = fitz.open(A), fitz.open(B)
print(f"A : {A} ({da.page_count} p.) ; B : {B} ({db.page_count} p.) ; {DPI} ppp")
for n in range(min(da.page_count, db.page_count)):
    a, b = encre(da[n]), encre(db[n])
    h = min(a.shape[0], b.shape[0])
    w = min(a.shape[1], b.shape[1])
    a, b = a[:h, :w], b[:h, :w]
    dy, dx = recale(a, b)
    b = np.roll(np.roll(b, dy, axis=0), dx, axis=1)
    seulA = a & ~dilate(b, 1)
    seulB = b & ~dilate(a, 1)
    ink = max(1, int(a.sum()))
    img = np.full((h, w, 3), 255, dtype=np.uint8)
    img[a & b] = (170, 170, 170)
    img[seulA] = (220, 0, 0)
    img[seulB] = (0, 60, 255)
    fitz.Pixmap(fitz.csRGB, w, h, img.tobytes(), False).save(os.path.join(SORTIE, f"diff_p{n + 1:02d}.png"))
    z = zones(seulA | seulB, max(4, DPI // 3))
    print(f"\np{n + 1:02d} : décalage ({dy}, {dx}) px ; encre A {ink} ; seulement A {int(seulA.sum())} "
          f"({100 * seulA.sum() / ink:.1f} %) ; seulement B {int(seulB.sum())} ({100 * seulB.sum() / ink:.1f} %) ; "
          f"{len(z)} zone(s)")
    for t, x0, y0, x1, y1 in z[:8]:
        print(f"   {t:6d} px  x {x0:5.1f}-{x1:5.1f} po, y {y0:5.1f}-{y1:5.1f} po")
