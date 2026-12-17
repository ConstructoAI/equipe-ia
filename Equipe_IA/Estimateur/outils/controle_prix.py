# -*- coding: utf-8 -*-
r"""Le contrôle des signes de prix dans les livrables du métré (le savoir, § 3 et § 5) : AVANT toute copie au dossier du
projet, sur chaque livrable, par ce script — jamais par un motif tapé dans le Bash.

Cherche, dans chaque fichier texte (json, md, txt) et dans chaque cellule texte des classeurs (xlsx) :
  - un MONTANT : un chiffre suivi de « $ » (ou « $ » suivi d'un chiffre) ;
  - le mot « prix », « coût », « cout », « taux », « price », « cost », sauf les mentions admises : la clé « prix » à
    null du bloc catalogue de l'échange (format d'EG), « prix » : « aucun … », et les avertissements « aucun prix »,
    « aucun taux », « aucun coût ».
Code de sortie 0 si aucun montant et aucune mention non admise.

Usage (depuis metre\, dans le dossier de travail, où ce modèle est copié) :
    python -X utf8 -s -B outils\controle_prix.py FICHIER [FICHIER …]
"""
import re
import sys
from pathlib import Path

MONTANT = re.compile(r"\d\s*\$|\$\s*\d")
MOT = re.compile(r"(?i)\b(prix|co[uû]ts?|taux|price|cost)\b")
ADMIS = re.compile(r"(?i)(\"prix\"\s*:\s*(null|\"aucun)|aucun(e)?\s+(prix|taux|co[uû]t)|sans\s+(aucun\s+)?(prix|taux)|"
                   r"aucun prix|ni prix|sans prix|\[retiré\])")


def textes(chemin):
    p = Path(chemin)
    if p.suffix.lower() == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(p, read_only=True)
        for ws in wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str):
                        yield "%s!%s" % (p.name, ws.title), v
    else:
        for i, ligne in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            yield "%s:%d" % (p.name, i), ligne


def main(fichiers):
    mauvais = 0
    for f in fichiers:
        n_m, n_w = 0, 0
        for ou, t in textes(f):
            for m in MONTANT.finditer(t):
                n_m += 1
                print("  MONTANT  %s : …%s…" % (ou, t[max(0, m.start() - 50):m.end() + 30]))
            for m in MOT.finditer(t):
                fen = t[max(0, m.start() - 25):m.end() + 25]
                if ADMIS.search(fen):
                    continue
                n_w += 1
                print("  MOT      %s : …%s…" % (ou, t[max(0, m.start() - 50):m.end() + 40]))
        print("%s : %d montant(s), %d mention(s) non admise(s)" % (f, n_m, n_w))
        mauvais += n_m + n_w
    print("PRIX : %s" % ("aucun" if not mauvais else "%d signe(s) à nettoyer" % mauvais))
    return 0 if not mauvais else 1


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
        print(__doc__)
        sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
    sys.exit(main(sys.argv[1:]))
