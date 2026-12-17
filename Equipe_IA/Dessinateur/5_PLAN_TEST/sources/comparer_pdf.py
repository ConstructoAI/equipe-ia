#!/usr/bin/env python3
"""Contrôle de non-régression : compare deux PDF de plans, page par page, à 100 ppp.

Usage : python comparer_pdf.py nouveau.pdf reference.pdf [dossier_des_images]. Une page au-dessus de 0,05 % de pixels différents
est signalée et, si un dossier est donné, son image de différences y est écrite. Différence ne veut pas dire erreur : regardez-la.
"""
import sys
import numpy as np
import pymupdf as fitz

a, b = fitz.open(sys.argv[1]), fitz.open(sys.argv[2])
sortie = sys.argv[3] if len(sys.argv) > 3 else None
print("pages", a.page_count, b.page_count)
for i in range(min(a.page_count, b.page_count)):
    pa = a[i].get_pixmap(dpi=100, colorspace=fitz.csGRAY)
    pb = b[i].get_pixmap(dpi=100, colorspace=fitz.csGRAY)
    if (pa.w, pa.h) != (pb.w, pb.h):
        print(f"page {i + 1:2d} : formats différents")
        continue
    x = np.frombuffer(pa.samples, dtype=np.uint8).reshape(pa.h, pa.w).astype(int)
    y = np.frombuffer(pb.samples, dtype=np.uint8).reshape(pb.h, pb.w).astype(int)
    d = np.abs(x - y) > 40
    ys, xs = np.where(d)
    zone = f"x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}" if len(xs) else "-"
    drapeau = "  << à regarder" if d.mean() > 0.0005 else ""
    print(f"page {i + 1:2d} : {d.mean() * 100:6.3f} % de pixels différents | zone {zone}{drapeau}")
    if sortie and drapeau:
        fitz.Pixmap(fitz.csGRAY, pa.w, pa.h, np.where(d, 0, 255).astype(np.uint8).tobytes(), False).save(f"{sortie}/diff_p{i + 1}.png")
