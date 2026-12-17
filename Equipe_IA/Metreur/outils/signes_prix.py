# Compte les signes de prix d'un PDF ou d'un texte SANS rien en afficher : avant de lire une pièce, savoir si elle porte
# un prix. Sortie : le nombre de montants (« 0 $ », « $0 ») et de mots de prix.
#   python -B -X utf8 outils/signes_prix.py <pièce.pdf ou texte> [...]
import re
import sys
from pathlib import Path

MONTANT = re.compile(r"\d\s*\$|\$\s*\d")
MOT = re.compile(r"(?i)\b(prix|co[uû]ts?|price|cost|total|sous-total|taxes?|tps|tvq)\b")
USAGE = "Compte les signes de prix d'un PDF ou d'un texte SANS rien en afficher : avant de lire une pièce, savoir si elle porte\nun prix. Sortie : le nombre de montants (« 0 $ », « $0 ») et de mots de prix.\npython -B -X utf8 outils/signes_prix.py <pièce.pdf ou texte> [...]"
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
    print(f"{p.name} : {len(t.split())} mots, {len(MONTANT.findall(t))} montant(s), {len(MOT.findall(t))} mot(s) de prix")
