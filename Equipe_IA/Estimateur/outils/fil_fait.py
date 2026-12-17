r"""Marque un relais « fait » au fil (Equipe_IA\scripts\fil.py fait) avec un texte lu dans un fichier UTF-8, comme
fil_passer.py pour « passer » : le shell ne voit jamais le texte, et une cote en pouces (« 11'-0" ») ne casse pas la
commande. Le texte fait 1 200 caractères au plus (au-delà, le détail va dans un fichier, et le texte y renvoie).

Usage, depuis le dossier de Mathieu : python -I -B -X utf8 outils/fil_fait.py <numéro> <par> <fichier du texte>
  ex. : ... fil_fait.py 12 estimateur fait.txt      (un numéro nu vise le journal de ce poste)
fil.py se trouve depuis l'emplacement de ce fichier (Equipe_IA\Estimateur\outils → Equipe_IA\scripts), jamais d'après le
dossier courant. Le code de sortie est celui de fil.py.
"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
# Equipe_IA\scripts : deux niveaux au-dessus de ce fichier (Equipe_IA\Estimateur\outils\x.py).
SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts")
if len(sys.argv) < 4:
    sys.exit("usage : fil_fait.py <numéro> <par> <fichier du texte>")
numero, par, fichier = sys.argv[1:4]
texte = open(fichier, encoding="utf-8").read().strip()
print("longueur du texte :", len(texte))
if len(texte) > 1200:
    sys.exit("refusé : plus de 1 200 caractères ; rien n'est marqué")
r = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(SCRIPTS, "fil.py"), "fait", numero, "--par", par,
                    "--texte", texte],
                   capture_output=True, text=True, encoding="utf-8")
print((r.stdout or "")[:300], (r.stderr or "")[:400])
sys.exit(r.returncode)
