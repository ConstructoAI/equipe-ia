import ezdxf, glob
from ezdxf.addons import Importer
files = sorted(glob.glob("feuille-*.dxf"))
tgt = ezdxf.new("R2010", setup=True)
tgt.units = 1
tgt.header["$INSUNITS"] = 1
for i, f in enumerate(files):
    src = ezdxf.readfile(f)
    dx = i * 1200.0
    for e in list(src.modelspace()):
        e.translate(dx, 0, 0)
    imp = Importer(src, tgt)
    imp.import_tables()
    imp.import_modelspace()
    imp.finalize()
tgt.saveas("plans-maison-exemple_toutes-feuilles.dxf")
d = ezdxf.readfile("plans-maison-exemple_toutes-feuilles.dxf")
aud = d.audit()
print(len(d.modelspace()), "entités", len(aud.errors), "erreurs", sorted(l.dxf.name for l in d.layers))
