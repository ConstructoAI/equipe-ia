#!/usr/bin/env python3
"""Reconstitue le dossier de livraison, les archives .zip et la page web à partir de out/.
Sans la commande zip ni bash : fonctionne aussi sous Windows. L'estimation n'est copiée que si elle a été produite.
Adaptez NOM et les noms de perspectives à chaque maison."""
import glob, os, shutil, subprocess, sys, zipfile

NOM = "chalet-exemple"            # préfixe de la page et des archives
NOM_3D = "maison-exemple"         # préfixe du GLB, du DXF 3D et du PDF
L = "livraison"
for d in ("dxf", "pdf", "3d", "sources", "estimation"):
    shutil.rmtree(os.path.join(L, d), ignore_errors=True)
    os.makedirs(os.path.join(L, d))
for f in glob.glob("out/A-*.dxf") + glob.glob("out/persp_*_c.png") + glob.glob(f"out/{NOM_3D}_feuilles-combinees.dxf"):
    shutil.copy(f, f"{L}/dxf/")
shutil.copy(f"out/{NOM_3D}_feuilles.pdf", f"{L}/pdf/")
for f in (f"out/{NOM_3D}.glb", f"out/{NOM_3D}_3d.dxf"):
    shutil.copy(f, f"{L}/3d/")
for f in ("out/estimation.md", "out/estimation.json"):
    if os.path.exists(f):
        shutil.copy(f, f"{L}/estimation/")
for f in glob.glob("*.py") + ["page.html.tpl", "livrer.sh", "scripts/estimation.py", "estimation.py", "LISEZMOI.md"]:
    if os.path.exists(f):
        shutil.copy(f, f"{L}/sources/")
if os.path.isdir("polices"):
    shutil.copytree("polices", f"{L}/sources/polices", dirs_exist_ok=True)
if os.path.exists("LISEZMOI.md"):
    shutil.copy("LISEZMOI.md", f"{L}/LISEZMOI.md")
else:
    print("absent : LISEZMOI.md (les instructions le demandent dans l'archive)")


def archive(nom, exclure=()):
    with zipfile.ZipFile(nom, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rac, _d, fics in os.walk(L):
            for fic in fics:
                p = os.path.join(rac, fic)
                arc = os.path.relpath(p, L).replace(os.sep, "/")
                if not any(arc.startswith(e) for e in exclure):
                    z.write(p, arc)


archive(f"{NOM}_livrables.zip")
archive(f"{NOM}_livrables_sans-pdf.zip", exclure=("pdf/",))     # intégrée à la page ; le PDF est publié à côté
subprocess.run([sys.executable, "-W", "ignore", "build_page.py"], check=True)
for f in (f"{NOM}_livrables.zip", f"{NOM}_livrables_sans-pdf.zip", f"{NOM}.html", f"out/{NOM_3D}_feuilles.pdf"):
    print(f, round(os.path.getsize(f) / 1e6, 2), "Mo")
