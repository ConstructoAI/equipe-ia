r"""Ajoute UNE ligne au journal des gestes du poste, dans le dossier de Clara : en ajout seulement, UTF-8 sans BOM, sans
octet de contrôle, et DANS LA FIN DE LIGNE DU FICHIER, sans jamais la mélanger. La fin de ligne est celle de la majorité
des lignes du fichier ; aucune ligne vide n'est ajoutée.

    python scripts/journal_ajout.py <fichier de la ligne> [journal]

Chaque poste a son journal des gestes : `Equipe_IA\Clara\journal_autonomie_<clé du poste>.md` (la clé du poste est
celle du profil de l'entreprise ; scripts/poste_local.py la donne). La ligne s'écrit d'abord dans un fichier, par
l'outil Write : le Bash du poste avale les barres obliques inverses d'un heredoc.

Le dossier de Clara est le voisin de ce dossier (Equipe_IA\Clara, à côté de Equipe_IA\scripts). Un journal de poste
absent est refusé : l'Eve du poste le crée. Code 0 : ajoutée ; 1 : refusée (plusieurs lignes, un octet de contrôle, un
BOM, un journal absent), rien n'est écrit.
"""
import os
import re
import sys

sys.dont_write_bytecode = True


def journal_du_poste(cle):
    """Le nom du journal des gestes d'un poste, d'après sa clé."""
    return "journal_autonomie_%s.md" % cle


def _session_du_poste():
    """La clé du poste par scripts/poste_local.py, la seule source ; à défaut (une copie d'essai seule dans un dossier),
    lue sur place : POSTE_SESSION, sinon la première ligne de %LOCALAPPDATA%\\EquipeIA\\poste.txt, sinon USERNAME.
    """
    ici = os.path.dirname(os.path.abspath(__file__))
    if ici not in sys.path:
        sys.path.insert(0, ici)
    try:
        import poste_local
        return poste_local.session()
    except ImportError:
        pass
    s = (os.environ.get("POSTE_SESSION") or "").strip().lower()
    if s:
        return s
    try:
        with open(os.path.join(os.environ.get("LOCALAPPDATA") or ".", "EquipeIA", "poste.txt"),
                  encoding="utf-8-sig") as f:
            s = f.readline().replace("\x00", "").strip().lower()
    except (OSError, ValueError):
        s = ""
    return s or (os.environ.get("USERNAME") or "").strip().lower()


if len(sys.argv) < 2:
    sys.exit("usage : journal_ajout.py <fichier de la ligne> [journal]")
if sys.argv[1] in ("-h", "--help", "/?"):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(__doc__)
    sys.exit(0)
src = sys.argv[1]
if len(sys.argv) > 2:
    dst = sys.argv[2]
else:
    session = (os.environ.get("FIL_POSTE") or _session_du_poste() or "").lower()
    if not re.fullmatch(r"[a-z0-9]+", session):
        sys.exit("refusé : poste inconnu (session « %s ») ; donne le chemin du journal en 2e argument" % session)
    ici = os.path.dirname(os.path.abspath(__file__))  # <Equipe_IA>\scripts
    clara = os.path.join(os.path.dirname(ici), "Clara")  # <Equipe_IA>\Clara
    if not os.path.isdir(clara):
        sys.exit("refusé : le dossier de Clara est introuvable (%s)" % clara)
    dst = os.path.join(clara, journal_du_poste(session))
    if not os.path.exists(dst):
        sys.exit("refusé : le journal de ce poste, %s, n'existe pas encore ; l'Eve du poste le crée" % dst)
t = open(src, encoding="utf-8").read().strip("\r\n")
if t.startswith("\ufeff"):
    sys.exit("refusé : la ligne commence par un BOM")
if "\n" in t or "\r" in t:
    sys.exit("refusé : une seule ligne")
if any(ord(c) < 32 for c in t):
    sys.exit("refusé : un octet de contrôle")
with open(dst, "rb") as f:
    contenu = f.read()
crlf = contenu.count(b"\r\n")
lf = contenu.count(b"\n") - crlf
if crlf == 0 and lf == 0:
    nl = b"\n"
    print("avis : aucune fin de ligne dans le journal ; LF par défaut")
else:
    nl = b"\r\n" if crlf > lf else b"\n"
    if crlf and lf:
        print("avis : journal mélangé (%d CRLF, %d LF) ; j'écris comme la majorité" % (crlf, lf))
pre = b"" if (contenu == b"" or contenu.endswith(b"\n")) else nl
with open(dst, "ab") as f:
    f.write(pre + t.encode("utf-8") + nl)
print("ajoutée :", len(t), "caractères, en", "CRLF" if nl == b"\r\n" else "LF")
