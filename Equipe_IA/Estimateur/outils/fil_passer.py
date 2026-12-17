r"""Passe un relais au fil (Equipe_IA\scripts\fil.py passer) avec un texte lu dans un fichier UTF-8. Le shell ne voit
jamais le texte : une cote en pouces (« 6'-8" ») casserait la commande, et rien ne serait écrit. Le texte fait 1 200
caractères au plus (au-delà, le détail va dans un fichier, et le texte y renvoie).

Les citations et les numéros du texte sont d'abord retrouvés à leur source (verifier_citations.py, à côté) : une chose
introuvable arrête l'envoi ; relue à sa source (ou un texte du plan, une phrase que Mathieu propose), relancer avec --vu.

Usage, depuis le dossier de Mathieu :
    python -I -B -X utf8 outils/fil_passer.py <de> <a> <projet> <etape> <fichier du texte> [--info] [--vu]
  ex. : ... fil_passer.py estimateur toutes 101 3 relais.txt     (une annonce sans projet : projet « — », étape « — »)
  --info : une annonce qui ne demande rien ; elle se voit au suivi et ne reste jamais « ouverte », donc il n'y a rien
           à fermer à la passation.
  --vu   : les citations et les numéros signalés ont été relus à leur source.
fil.py se trouve depuis l'emplacement de ce fichier (Equipe_IA\Estimateur\outils → Equipe_IA\scripts), jamais d'après le
dossier courant. Le code de sortie est celui de fil.py.
"""
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
# Equipe_IA\scripts : deux niveaux au-dessus de ce fichier (Equipe_IA\Estimateur\outils\x.py).
SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts")
args = [x for x in sys.argv[1:] if x not in ("--info", "--vu")]
info = "--info" in sys.argv[1:]
if len(args) != 5:
    sys.exit("usage : fil_passer.py <de> <a> <projet> <etape> <fichier du texte> [--info] [--vu]")
de, a, projet, etape, fichier = args
texte = open(fichier, encoding="utf-8").read().strip()
print("longueur du texte :", len(texte))
if len(texte) > 1200:
    sys.exit("refusé : plus de 1 200 caractères ; rien n'est passé")
v = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).with_name("verifier_citations.py")),
                    fichier, "--moi", de], capture_output=True, text=True, encoding="utf-8")
print("\n".join(ln[:200] for ln in (v.stdout + v.stderr).splitlines()))
if v.returncode and "--vu" not in sys.argv[1:]:
    sys.exit("refusé : une citation ou un numéro à relire à sa source ; rien n'est passé (relu : relancer avec --vu)")
cmd = [sys.executable, "-B", "-X", "utf8", os.path.join(SCRIPTS, "fil.py"), "passer", "--de", de, "--a", a,
       "--projet", projet, "--etape", etape, "--texte", texte] + (["--info"] if info else [])
r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
print((r.stdout or "")[:200], (r.stderr or "")[:400])
sys.exit(r.returncode)
