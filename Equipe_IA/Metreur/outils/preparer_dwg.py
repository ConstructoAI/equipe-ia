# -*- coding: utf-8 -*-
r"""Un plan en .dwg, prêt à relever en une commande.

Pourquoi : un métré peut se faire sur un plan .dwg (celui de Jessica, ou celui d'un concepteur). Le .dwg garde ce que le
PDF perd : les
murs, les ouvertures, le toit, les cotes et les textes, chacun à son calque. Cette commande :
  1. copie le .dwg et le PDF de référence dans <dossier>\reference\ (rien d'écrasé) et vérifie leur sha256 ; un écart
     avec le relais de Clara arrête tout (code 2) ;
  2. convertit le .dwg en DXF par l'ODA File Converter ;
  3. sort chaque feuille en points du PDF (lire_dxf.py : <dossier>\feuilles\A-103.json et repere.json), et dit l'écart
     entre le dessin et le PDF livré ;
  4. avec --avant, dit ce qui change depuis la révision d'avant (diff_dxf.py : le rapport et les images).
Elle ne compte rien et n'écrit rien hors du dossier donné. Aucun prix.

python -B -X utf8 outils/preparer_dwg.py --dwg "<plan>.dwg" --pdf "<plan>.pdf"           (depuis le dossier de Mathieu)
       --sha-dwg <sha256> --sha-pdf <sha256> --dossier C:/Dev/Metres/<NNN>-<plan> --nom R09 [--avant <révision d'avant>.dxf]
Les deux empreintes peuvent être abrégées (12 caractères au moins). Code 0 : prêt ; 2 : une erreur, rien à relever.

Ce qu'il lui faut sur le poste :
  - l'ODA File Converter (gratuit, de l'Open Design Alliance, sous sa licence : à télécharger de son site et à
    installer par la personne du poste) : la variable ODA_CONVERTER, sinon C:\Program Files\ODA\ODAFileConverter*\ ;
  - un Python qui a ezdxf et pymupdf, pour lire_dxf.py et diff_dxf.py : la variable PYTHON_EZDXF, sinon celui de
    l'atelier de Jessica (C:\Dev\Dessinateur\_ENV\venv), sinon celui-ci, s'il a ezdxf.
"""
import argparse
import glob
import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent


def python_ezdxf():
    """Un Python qui a ezdxf : PYTHON_EZDXF, puis celui de l'atelier de Jessica, puis celui-ci ; le premier trouvé."""
    for c in (os.environ.get("PYTHON_EZDXF", ""), r"C:\Dev\Dessinateur\_ENV\venv\Scripts\python.exe"):
        if c and Path(c).is_file():
            return Path(c)
    return Path(sys.executable) if importlib.util.find_spec("ezdxf") else Path("(un Python qui a ezdxf : PYTHON_EZDXF)")


def chemin_oda():
    """ODAFileConverter.exe : ODA_CONVERTER, puis l'installation courante ; le fichier nommé, jamais un dossier."""
    candidats = [os.environ.get("ODA_CONVERTER", "")]
    candidats += sorted(glob.glob(r"C:\Program Files\ODA\ODAFileConverter*\ODAFileConverter.exe"), reverse=True)
    for c in candidats:
        if c and Path(c).is_file():
            return Path(c)
    return Path("(ODAFileConverter.exe : ODA_CONVERTER)")


PYTHON = python_ezdxf()
ODA = chemin_oda()


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arret(texte):
    print("ARRÊT : " + texte)
    raise SystemExit(2)


def main():
    ap = argparse.ArgumentParser()
    for o in ("--dwg", "--pdf", "--sha-dwg", "--sha-pdf", "--dossier", "--nom"):
        ap.add_argument(o, required=True)
    ap.add_argument("--avant")
    a = ap.parse_args()
    for p in (PYTHON, ODA, Path(a.dwg), Path(a.pdf)):
        if not p.is_file():
            arret("introuvable : %s" % p)
    if a.avant and not Path(a.avant).is_file():
        arret("introuvable : %s" % a.avant)
    d = Path(a.dossier)
    if not str(d.resolve()).lower().startswith("c:\\dev\\metres\\"):
        arret("le dossier de travail est sous C:\\Dev\\Metres\\, jamais dans OneDrive : %s" % d)
    ref, tmp, dxf = d / "reference", d / "reference" / "dwg", d / "reference" / "dxf"
    for x in (ref, tmp, dxf):
        x.mkdir(parents=True, exist_ok=True)

    # 1. les copies et leurs empreintes
    for source, attendu, cible in ((a.dwg, a.sha_dwg, tmp / (a.nom + ".dwg")), (a.pdf, a.sha_pdf, ref / (a.nom + ".pdf"))):
        s = sha(source)
        if len(attendu) < 12 or not s.startswith(attendu.lower()):
            arret("l'empreinte de « %s » est %s ; le relais dit %s" % (Path(source).name, s, attendu))
        if cible.exists():
            if sha(cible) != s:
                arret("%s existe déjà, avec un autre contenu : rien d'écrasé" % cible)
        else:
            shutil.copy2(source, cible)
            if sha(cible) != s:
                arret("la copie %s n'est pas égale à sa source" % cible)
        print("%s : sha256 %s, égal au relais" % (cible, s))

    # 2. la conversion
    sortie = dxf / (a.nom + ".dxf")
    if not sortie.exists():
        subprocess.run([str(ODA), str(tmp), str(dxf), "ACAD2018", "DXF", "0", "0", a.nom + ".dwg"], timeout=600)
        if not sortie.exists():
            erreurs = list(dxf.glob("*.err"))
            arret("l'ODA n'a pas rendu %s %s" % (sortie, erreurs))
    print("%s : %d octets" % (sortie, sortie.stat().st_size))

    # 3. les feuilles ; 4. la comparaison
    r = subprocess.run([str(PYTHON), "-I", "-X", "utf8", str(ICI / "lire_dxf.py"), str(sortie), str(ref / (a.nom + ".pdf")),
                        str(d / "feuilles")])
    if r.returncode:
        arret("lire_dxf.py a échoué (code %d)" % r.returncode)
    if a.avant:
        c = d / "comparer"
        c.mkdir(exist_ok=True)
        rapport = c / ("%s_vers_%s.txt" % (Path(a.avant).stem, a.nom))
        r = subprocess.run([str(PYTHON), "-I", "-X", "utf8", str(ICI / "diff_dxf.py"), a.avant, str(sortie), "--long",
                            "--images", str(c / ("images_%s_%s" % (Path(a.avant).stem, a.nom))), "--pdf",
                            str(ref / (a.nom + ".pdf"))], capture_output=True, encoding="utf-8")
        rapport.write_text(r.stdout + ("\n--- erreurs\n" + r.stderr if r.returncode else ""), encoding="utf-8")
        if r.returncode:
            arret("diff_dxf.py a échoué : voir %s" % rapport)
        print("la comparaison : %s\n%s" % (rapport, r.stdout[r.stdout.index("=== En bref"):]))
    print("PRÊT : %s" % d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
