# -*- coding: utf-8 -*-
"""Les pièces arrivées au 02, au 04 et au 05 que le fichier vivant ne nomme pas (lecture seule).

Une recherche par date manque une pièce rangée pendant qu'on relit ; ce script ne se fie pas à une heure de départ
serrée : il compare chaque pièce au texte du fichier vivant, par son numéro entre crochets (« [a1825981] »), sinon par
le début de son nom.

Usage, depuis le dossier de Clara :
    python -X utf8 scripts/pieces_pas_nommees.py [--depuis AAAA-MM-JJ] [NNN ...]
Sans numéro : projets_suivis.txt. Sans date : les 7 derniers jours (création ou modification, la plus récente).
Une pièce listée n'est pas toujours un oubli : son contenu peut être au fichier vivant sans son numéro. Elle se lit,
puis on le dit ou on l'ajoute. Code 0 : lu au complet ; code 2 : un dossier ou un fichier vivant introuvable."""
import argparse
import datetime
import os
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.append(str(ICI))
import chemins_clara as chemins  # noqa: E402 — le Dossier Clients du dossier partagé
try:
    CLIENTS = Path(chemins.dossier_clients(str(ICI)))
except FileNotFoundError:
    CLIENTS = ICI.parent.parent.parent / "Dossier Clients"
SOUS = ("02. Soumissions fournisseurs", "04. Contrat", "05. Communication")


def heure_arrivee(p):
    s = os.stat(p)
    return max(getattr(s, "st_birthtime", s.st_ctime), s.st_mtime), getattr(s, "st_birthtime", s.st_ctime)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("projets", nargs="*")
    a.add_argument("--depuis")
    o = a.parse_args()
    depuis = datetime.datetime.strptime(o.depuis, "%Y-%m-%d") if o.depuis else datetime.datetime.now() - datetime.timedelta(days=7)
    suivis = ICI.parent / "projets_suivis.txt"
    numeros = o.projets or (re.findall(r"^\d{3}$", suivis.read_text(encoding="utf-8"), re.M) if suivis.is_file() else [])
    if not numeros:
        print("Aucun projet : nommer les numéros, ou les écrire dans projets_suivis.txt (un par ligne).")
        return 0
    code = 0
    print("Pièces arrivées depuis le %s, pas nommées au fichier vivant :" % depuis.strftime("%Y-%m-%d %H:%M"))
    for n in sorted(numeros):
        d = next(iter(CLIENTS.glob(n + ".*")), None)
        v = d / "03. Soumission Client" / "fichier_vivant_projet.md" if d else None
        if not v or not v.is_file():
            print("=== %s : dossier ou fichier vivant introuvable" % n)
            code = 2
            continue
        texte = v.read_text(encoding="utf-8")
        tot, manque = 0, []
        for s in SOUS:
            for r, _, fichiers in os.walk(d / s):
                if "Anciennes versions" in r:
                    continue
                for x in fichiers:
                    arrivee, creation = heure_arrivee(os.path.join(r, x))
                    if arrivee < depuis.timestamp():
                        continue
                    tot += 1
                    m = re.search(r"\[([0-9a-f]{8})\]", x)
                    cle = m.group(1) if m else Path(x).stem[:45]
                    if cle not in texte:
                        manque.append((creation, s[:2], x))
        print("=== %s : %d pièce(s) neuve(s), %d pas nommée(s)" % (n, tot, len(manque)))
        for c, s, x in sorted(manque):
            print("    %s | arrivée %s | %s" % (s, datetime.datetime.fromtimestamp(c).strftime("%Y-%m-%d %H:%M"), x[:170]))
    print("=== FIN")
    return code


if __name__ == "__main__":
    sys.exit(main())
