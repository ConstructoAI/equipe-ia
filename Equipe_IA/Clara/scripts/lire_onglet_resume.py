"""Lecture seule (GET) du Résumé du dossier (l'onglet « Résumé » d'une soumission), par les fonctions de
resume_projet.py ; son texte va dans un fichier. Aucun jeton affiché (soumission_base le lit lui-même).

Usage, depuis le dossier de Clara : python scripts/lire_onglet_resume.py 101 <sortie.md>
Avant de rédiger un Résumé, partir de ce texte, pas de resumes/<NNN>_resume.md : l'onglet peut porter une version
plus récente que le fichier local."""
import os
import sys

sys.dont_write_bytecode = True
if len(sys.argv) != 3:
    sys.exit(__doc__)
NNN, SORTIE = sys.argv[1], sys.argv[2]
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402
sys.path.append(chemins.scripts_communs(ICI))
import resume_projet as rp          # noqa: E402
import soumission_base as sb        # noqa: E402
srv = sb.Serveur(sb.SITE)
code, rep = srv.appel("GET", rp.ROUTE_RESUME % NNN)
if code != 200:
    sys.exit("lecture refusée (%s)" % code)
actuel = rp.resume_de(rep)
if not actuel:
    sys.exit("aucun résumé à l'onglet")
open(SORTIE, "w", encoding="utf-8", newline="").write((actuel.get("texte") or "").strip() + "\n")
print("versions :", actuel.get("nombreVersions"), "| la dernière :", actuel.get("le"), "par", actuel.get("par"),
      "|", len(actuel.get("texte") or ""), "caractères ->", SORTIE)
