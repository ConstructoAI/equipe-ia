#!/usr/bin/env python3
"""Reconstitue le dossier de livraison, les archives .zip et la page web à partir de out/.
Remplace livrer.sh de la trousse : aucun besoin de la commande zip ni de bash, donc utilisable aussi sous Windows.
L'estimation n'est copiée que si elle a été produite."""
import glob, os, shutil, subprocess, sys, zipfile

L = "livraison"
for d in ("dxf", "pdf", "3d", "sources", "estimation"):
    shutil.rmtree(os.path.join(L, d), ignore_errors=True)
    os.makedirs(os.path.join(L, d))
for f in glob.glob("out/A-*.dxf") + ["out/persp_no_c.png", "out/persp_se_c.png", "out/plan-test_feuilles-combinees.dxf"]:
    shutil.copy(f, f"{L}/dxf/")
shutil.copy("out/plan-test_feuilles.pdf", f"{L}/pdf/")
for f in ("out/plan-test.glb", "out/plan-test_3d.dxf"):
    shutil.copy(f, f"{L}/3d/")
for f in ("out/estimation.md", "out/estimation.json"):
    if os.path.exists(f):
        shutil.copy(f, f"{L}/estimation/")
SRC = ["modele.py", "feuille.py", "nomenclature.py", "plan_geom.py", "controles.py", "controles_recoupement.py", "tester_page.py", "comparer_pdf.py", "plan.py", "plan2.py", "toiture.py", "elevations.py",
       "coupes.py", "details.py", "perspectives.py", "tableaux.py", "batch.py", "build3d.py", "build3d_layers.py", "shots.py", "livrer.py", "build_page.py",
       "page.html.tpl", "scripts/estimation.py", "LISEZMOI.md"]
for f in SRC:
    shutil.copy(f, f"{L}/sources/")
os.makedirs(f"{L}/sources/polices", exist_ok=True)
for f in glob.glob("polices/*"):
    shutil.copy(f, f"{L}/sources/polices/")
shutil.copy("LISEZMOI.md", f"{L}/LISEZMOI.md")


def archive(nom, exclure=()):
    with zipfile.ZipFile(nom, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rac, _d, fics in os.walk(L):
            for fic in fics:
                p = os.path.join(rac, fic)
                arc = os.path.relpath(p, L).replace(os.sep, "/")
                if not any(arc.startswith(e) for e in exclure):
                    z.write(p, arc)


archive("plan-test_livrables.zip")
archive("plan-test_livrables_sans-pdf.zip", exclure=("pdf/",))     # intégrée à la page ; le PDF est publié à côté
subprocess.run([sys.executable, "-W", "ignore", "build_page.py"], check=True)
for f in ("plan-test_livrables.zip", "plan-test_livrables_sans-pdf.zip", "plan-test.html", "out/plan-test_feuilles.pdf"):
    print(f, round(os.path.getsize(f) / 1e6, 2), "Mo")
