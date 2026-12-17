# Les lignes d'une pièce où tombe un mot de prix, TOUS les chiffres masqués par « # » : pour savoir de quoi il s'agit
# (un prix, ou un total de feuilles) sans voir aucun montant.
#   python -B -X utf8 outils/mots_prix_masques.py <pièce.pdf ou texte> [...]
import re
import sys
from pathlib import Path

MOT = re.compile(r"(?i)\b(prix|co[uû]ts?|price|cost|total|sous-total|taxes?|tps|tvq)\b")
USAGE = "Les lignes d'une pièce où tombe un mot de prix, TOUS les chiffres masqués par « # » : pour savoir de quoi il s'agit\n(un prix, ou un total de feuilles) sans voir aucun montant.\npython -B -X utf8 outils/mots_prix_masques.py <pièce.pdf ou texte> [...]"
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(USAGE)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for f in sys.argv[1:]:
    p = Path(f)
    if p.suffix.lower() == ".pdf":
        import fitz
        t = "\n".join(pg.get_text() for pg in fitz.open(p))
    else:
        t = p.read_text(encoding="utf-8", errors="replace")
    print("==", p.name)
    for ligne in t.splitlines():
        if MOT.search(ligne):
            print("  ", re.sub(r"\d", "#", ligne.strip())[:160])
