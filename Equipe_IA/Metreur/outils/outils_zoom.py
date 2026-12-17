# -*- coding: utf-8 -*-
"""Un agrandissement d'une région d'une page d'un rendu, en PNG, pour la regarder (lecture seule du PDF).
Usage : python -I -B -X utf8 outils_zoom.py <rendu.pdf> <page> <x0> <y0> <x1> <y1> <ppp> <sortie.png> [non-tournees]
Les points en points PDF de la page AFFICHÉE (origine en haut à gauche) : get_pixmap prend son clip ainsi. Sur une page
droite (0°), ce sont aussi ceux de l'échange ; sur une page tournée (270°), ajouter « non-tournees »
pour donner des points de l'échange (la page NON tournée) : le rectangle passe alors par page.rotation_matrix."""
import sys

import fitz

if len(sys.argv) < 9 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
pdf, pno, x0, y0, x1, y1, dpi, out = sys.argv[1:9]
d = fitz.open(pdf)
pg = d[int(pno) - 1]
r = fitz.Rect(float(x0), float(y0), float(x1), float(y1))
if len(sys.argv) > 9 and sys.argv[9] == "non-tournees":
    r = r * pg.rotation_matrix
pg.get_pixmap(dpi=int(dpi), clip=r).save(out)
print(out, "page", pno, "rotation", pg.rotation, "rect affiché", pg.rect, "clip", r)
