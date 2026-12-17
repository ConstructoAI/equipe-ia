#!/usr/bin/env python3
"""Rendus PDF/SVG/PNG de chaque feuille, PDF multipage et DXF combiné (feuilles décalées de 1500 unités)."""
import sys, fitz, ezdxf
from ezdxf.addons import Importer
from feuille import rendu, W
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
F = ["A-000_perspectives", "A-101_plan-rez-de-chaussee", "A-102_plan-etage", "A-103_plan-fondations", "A-104_plan-toiture-charpente",
     "A-201_elevations-ouest-est", "A-202_elevations-sud-nord", "A-301_coupe-1", "A-302_coupe-2", "A-303_details", "A-401_tableaux"]
for n in F:
    rendu(f"{OUT}/{n}.dxf", png=f"{OUT}/{n}.png", pdf=f"{OUT}/{n}.pdf", svg=f"{OUT}/{n}.svg", dpi=110)
    print("rendu", n)
pdf = fitz.open()
for n in F:
    pdf.insert_pdf(fitz.open(f"{OUT}/{n}.pdf"))
pdf.save(f"{OUT}/plan-test_feuilles.pdf", deflate=True, garbage=3)
dst = ezdxf.new("R2010", setup=True); dst.units = 1; dst.header["$INSUNITS"] = 1
for i, n in enumerate(F):
    src = ezdxf.readfile(f"{OUT}/{n}.dxf")
    imp = Importer(src, dst)
    ents = list(src.modelspace())
    imp.import_entities(ents, dst.modelspace())
    imp.finalize()
    for e in list(dst.modelspace())[-len(ents):]:
        try:
            e.translate(i * 1500, 0, 0)
        except Exception:
            pass
dst.saveas(f"{OUT}/plan-test_feuilles-combinees.dxf")
print("audit combiné:", len(ezdxf.readfile(f"{OUT}/plan-test_feuilles-combinees.dxf").audit().errors))
