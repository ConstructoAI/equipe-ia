# -*- coding: utf-8 -*-
"""Une version allégée d'un jeu de plans PDF trop lourd pour un courriel — pour les demandes de prix.

    python scripts\\alleger_plan.py "<plan.pdf>" "<sortie.pdf>" [dpi]          # dpi : 200 par défaut

Chaque feuille est rendue en gris à `dpi`, ramenée à 4 teintes FIXES (blanc pur, gris clair, gris foncé, noir), puis
insérée TELLE QUELLE dans le PDF de sortie : les données PNG 2 bits (IDAT, prédicteur PNG) deviennent l'image de la
page, sans ré-encodage. Un jeu vectoriel lourd en sort plusieurs fois plus léger, net à la lecture des cotes ; une
recompression sans perte, elle, n'y gagne rien.

À SAVOIR :
  - La sortie est faite d'IMAGES : plus de texte cherchable. La mention « POUR APPROBATION… » se vérifie donc sur
    l'ORIGINAL (plein texte, puis au rendu), jamais sur la version allégée.
  - Contrôler deux feuilles au rendu (PyMuPDF, puis Read sur l'image) avant de joindre quoi que ce soit.
  - `courriels_fournisseurs.py … --plans` n'attache que des fichiers de « 01. Plans » : y déposer la sortie, sous un
    nom propre au fournisseur (« <Client> (Plan) rév. X.pdf »), avec le oui de la personne.
  - Pièges payés : insert_image(stream=PNG) RÉ-ENCODE l'image (deux fois plus lourde) ; update_stream(compress=False)
    RETIRE /Filter — on le remet, avec /DecodeParms, juste après. Une quantification « médiane » grise le fond blanc :
    d'où la table fixe ci-dessous.
Lecture seule sur le PDF d'origine ; n'écrit que la sortie.
"""
import io
import os
import struct
import sys

sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import fitz  # PyMuPDF
from PIL import Image

LUT = [255 if v >= 230 else 190 if v >= 160 else 110 if v >= 70 else 0 for v in range(256)]
PAL = [255, 255, 255, 190, 190, 190, 110, 110, 110, 0, 0, 0]


def idat(png):
    """Les données compressées d'un PNG (ses blocs IDAT bout à bout)."""
    pos, out = 8, b""
    while pos < len(png):
        n, typ = struct.unpack(">I4s", png[pos:pos + 8])
        if typ == b"IDAT":
            out += png[pos + 8:pos + 8 + n]
        pos += 12 + n
    return out


def alleger(src, dst, dpi=200):
    pal = Image.new("P", (1, 1))
    pal.putpalette(PAL + [0, 0, 0] * 252)
    d = fitz.open(src)
    out = fitz.open()
    for i, p in enumerate(d):
        g = Image.open(io.BytesIO(p.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY).tobytes("png"))).convert("L").point(LUT)
        q = g.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE)
        b = io.BytesIO()
        q.save(b, "PNG", optimize=True, bits=2)
        w, h = q.size
        page = out.new_page(width=p.rect.width, height=p.rect.height)
        x = out.get_new_xref()
        out.update_object(x, "<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace [/Indexed /DeviceRGB 3 <%s>]"
                             " /BitsPerComponent 2 >>" % (w, h, bytes(PAL).hex()))
        out.update_stream(x, idat(b.getvalue()), compress=False)
        out.xref_set_key(x, "Filter", "/FlateDecode")  # update_stream(compress=False) l'a retiré
        out.xref_set_key(x, "DecodeParms", "<< /Predictor 15 /Colors 1 /BitsPerComponent 2 /Columns %d >>" % w)
        out.xref_set_key(page.xref, "Resources", "<< /XObject << /Im0 %d 0 R >> >>" % x)
        c = out.get_new_xref()
        out.update_object(c, "<< >>")
        out.update_stream(c, ("q %.4f 0 0 %.4f 0 0 cm /Im0 Do Q" % (p.rect.width, p.rect.height)).encode())
        out.xref_set_key(page.xref, "Contents", "%d 0 R" % c)
        print("  p.%-3d %5.2f Mo" % (i + 1, len(b.getvalue()) / 1e6), flush=True)
    out.set_metadata({"title": (d.metadata or {}).get("title") or os.path.basename(src),
                      "subject": "Version allégée (%d dpi, 4 teintes de gris) de %s" % (dpi, os.path.basename(src))})
    out.save(dst, garbage=4)
    print("Écrit : %s — %.2f Mo, %d feuille(s) (original : %.2f Mo)"
          % (dst, os.path.getsize(dst) / 1e6, out.page_count, os.path.getsize(src) / 1e6))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    if os.path.exists(sys.argv[2]):
        sys.exit("La sortie existe déjà : %s — rien n'est écrasé." % sys.argv[2])
    alleger(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 200)
