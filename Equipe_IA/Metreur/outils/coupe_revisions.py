r"""Une zone d'une feuille, deux révisions au même cadrage : A (en haut), la différence au milieu (rouge : seulement
dans A ; bleu : seulement dans B ; gris : commun), B (en bas). Pour regarder de près une zone que comparer_revisions.py
a trouvée changée (le savoir, § 6). UN MODÈLE (ses coupes vont au dossier de travail, par exemple
C:\Dev\Metres\<NNN>-revue\coupes\). Lecture seule.
Usage : python -I -B -X utf8 coupe_revisions.py <A.pdf> <B.pdf> <page> <x0> <y0> <x1> <y1> <dpi> <sortie.png> [--sans-diff]
(la page comptée depuis 1 ; les coordonnées en pouces depuis le coin haut gauche de la feuille ; 40 à 70 ppp suffisent
pour une feuille ARCH D entière, plus pour lire une cote)
"""
import sys

import fitz
import numpy as np

sys.dont_write_bytecode = True
args = [a for a in sys.argv[1:] if a != "--sans-diff"]
SANS_DIFF = "--sans-diff" in sys.argv
if len(args) != 9:
    sys.exit(__doc__)
A, B = args[0], args[1]
page = int(args[2]) - 1
x0, y0, x1, y1 = (float(v) * 72 for v in args[3:7])
dpi = int(args[7])
sortie = args[8]
clip = fitz.Rect(x0, y0, x1, y1)


def rend(chemin):
    d = fitz.open(chemin)
    pix = d[page].get_pixmap(dpi=dpi, clip=clip, colorspace=fitz.csGRAY, alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)


a, b = rend(A), rend(B)
h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
a, b = a[:h, :w], b[:h, :w]
ia, ib = a < 160, b < 160
bandes = [np.stack([a] * 3, axis=2)]
if not SANS_DIFF:
    d = np.full((h, w, 3), 255, dtype=np.uint8)
    d[ia & ib] = (190, 190, 190)
    d[ia & ~ib] = (220, 0, 0)
    d[ib & ~ia] = (0, 60, 255)
    bandes.append(d)
bandes.append(np.stack([b] * 3, axis=2))
sep = np.full((6, w, 3), (0, 160, 0), dtype=np.uint8)
img = bandes[0]
for bd in bandes[1:]:
    img = np.concatenate([img, sep, bd], axis=0)
img = np.ascontiguousarray(img)
fitz.Pixmap(fitz.csRGB, img.shape[1], img.shape[0], img.tobytes(), False).save(sortie)
print(sortie, img.shape[1], "x", img.shape[0])
