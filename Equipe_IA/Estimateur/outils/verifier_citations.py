# -*- coding: utf-8 -*-
r"""Les citations et les numéros d'un texte, retrouvés à leur source avant l'envoi.

Pourquoi : affirmer sans avoir rouvert la source (une condition citée de mémoire, une décision lue de travers, un compte
dit avant d'être vérifié) est l'erreur qui revient le plus. La règle « relire à la source avant d'écrire » existe ; cet
outil la fait respecter.

Ce qu'il fait, en lecture seule :
  1. chaque « citation » de quatre mots ou plus est cherchée mot pour mot dans les fichiers communs (le fil de tous les
     postes, qui_fait_quoi.md, parcours_client.md, le savoir de l'Estimateur, ses consignes) et dans ceux donnés en
     plus ;
     « […] » et « … » coupent une citation en morceaux, chacun cherché ; introuvable = à relire. Les lignes du fil de
     celui qui écrit ne comptent pas : une phrase retrouvée chez lui ne prouve rien ;
  2. chaque relais cité (le préfixe d'un poste, deux lettres fixées au profil de l'entreprise, puis son numéro : « AB123 »)
     est montré avec son début, pour voir d'un coup d'œil si c'est le bon ;
  3. chaque décision numérotée (« nº » suivi de son numéro) est comptée dans les mêmes fichiers ; aucune mention = à
     relire.
Il ne dit pas si une citation est bien comprise : il dit seulement qu'elle existe, et où.

Usage : python -I -B -X utf8 outils/verifier_citations.py <fichier du texte> [autre source …] [--moi estimateur]
  --moi : le nom au fil de celui qui écrit (estimateur, clara, eric, adjointe…) ; ses propres lignes ne prouvent pas ce
          qu'il cite
Code de sortie : 0, tout est retrouvé ; 3, au moins une chose introuvable. fil_passer.py l'appelle avant chaque envoi.
Les fichiers se trouvent depuis l'emplacement de ce fichier (Equipe_IA\Estimateur\outils → Equipe_IA), jamais d'après le
dossier courant.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parent.parent.parent          # Equipe_IA
CLARA = RACINE / "Clara"
SOURCES = [CLARA / "qui_fait_quoi.md", CLARA / "parcours_client.md", CLARA / "SAVOIR_ESTIMATEUR.md",
           RACINE / "Estimateur" / "CLAUDE.md"]


def prefixes():
    """Les préfixes des postes au fil (deux lettres, au profil de l'entreprise) ; aucun si le profil ne se lit pas."""
    try:
        sys.path.insert(0, str(RACINE / "scripts"))
        import entreprise  # noqa: E402 (le profil seulement : aucun jeton)
        return sorted({entreprise.prefixe_du_fil(p.get("cle", "")) for p in entreprise.postes()} - {""})
    except Exception:
        return []


def norme(t):
    """Les blancs, les apostrophes, les guillemets intérieurs et le gras ne comptent pas ; la casse non plus."""
    t = re.sub(r"<[^>]{1,200}>", " ", t)
    t = t.replace("\u2019", "'").replace("\u00a0", " ").replace("\u202f", " ").replace("**", "").replace("`", "")
    t = re.sub(r"[«»“”]", " ", t)
    t = re.sub(r"\s+", " ", t).strip().lower()
    return t.replace("( ", "(").replace(" )", ")")


def mes_noms(moi):
    """Le nom au fil de celui qui écrit, et ses anciens noms (entreprise.ANCIENS_NOMS) : ses lignes d'avant aussi sont
    les siennes. Si entreprise.py ne s'importe pas, son nom seul."""
    try:
        if str(RACINE / "scripts") not in sys.path:
            sys.path.insert(0, str(RACINE / "scripts"))
        import entreprise  # noqa: E402 (le profil seulement : aucun jeton)
        moi = entreprise.nom_actuel(moi)
        return {moi} | {a for a, n in entreprise.ANCIENS_NOMS.items() if n == moi}
    except Exception:
        return {moi}


def sans_mes_lignes(nom, t, noms):
    """Le fil sans les relais de celui qui écrit (« estimateur → … » ; noms : mes_noms) : ils ne peuvent pas prouver ce
    qu'il cite."""
    if not nom.endswith(".log"):
        return t
    return "\n".join(ln for ln in t.splitlines() if not any("| %s → " % n in ln for n in noms))


def morceaux(citation):
    """Une citation coupée par […], [ajout] ou … : chaque morceau de quatre mots ou plus."""
    out = []
    for m in re.split(r"\[[^\]]*\]|…|\.\.\.", citation):
        m = norme(m).strip(" .,;:!?")
        if len(m.split()) >= 4:
            out.append(m)
    return out


def verifier(texte, autres=(), moi="estimateur"):
    textes = {}
    for f in SOURCES + [Path(a) for a in autres] + sorted(CLARA.glob("fil_du_parcours_*.log")):
        if f.exists():
            textes[f.name] = f.read_text(encoding="utf-8", errors="replace")
    noms = mes_noms(moi)
    normes = {n: norme(sans_mes_lignes(n, t, noms)) for n, t in textes.items()}
    absents = []
    for c in re.findall(r"«\s*(.+?)\s*»", texte, flags=re.S):
        for m in morceaux(c):
            ou = [n for n, t in normes.items() if m in t]
            if not ou:
                absents.append("citation : « %s »" % m)
            else:
                print("  retrouvée (%s) : « %s »" % (", ".join(ou[:3]), m[:90]))
    pref = prefixes()
    relais = re.findall(r"\b(?:%s)\d{1,5}\b" % "|".join(map(re.escape, pref)), texte) if pref else []
    for num in dict.fromkeys(relais):
        lignes = [ln for n, t in textes.items() if n.endswith(".log") for ln in t.splitlines()
                  if "| #%s |" % num in ln]
        if not lignes:
            absents.append("relais : %s" % num)
        else:
            p = [x.strip() for x in lignes[0].split("|")]
            print("  %s : %s, %s, %s : %s" % (num, p[0][:16], p[3] if len(p) > 3 else "", p[4] if len(p) > 4 else "",
                                              " ".join(p[6:])[:150]))
    for n in dict.fromkeys(re.findall(r"nº\s?(\d{2,4})\b", texte)):
        motif = re.compile(r"(?<![\d-])%s(?!\d)" % re.escape(n))
        ou = sorted(((len(motif.findall(t)), f) for f, t in textes.items() if motif.search(t)), reverse=True)
        if not ou:
            absents.append("décision : nº %s" % n)
        else:
            print("  nº %s : %s" % (n, ", ".join("%s (%d)" % (f, k) for k, f in ou[:3])))
    return absents


if __name__ == "__main__":
    args, moi = sys.argv[1:], "estimateur"
    if "--moi" in args:
        i = args.index("--moi")
        moi = args[i + 1]
        del args[i:i + 2]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if args else 2)
    abs_ = verifier(Path(args[0]).read_text(encoding="utf-8"), args[1:], moi)
    for a in abs_:
        print("  INTROUVABLE, à relire à sa source — %s" % a)
    print("citations et numéros : %s" % ("%d introuvable(s)" % len(abs_) if abs_ else "tout est retrouvé"))
    sys.exit(3 if abs_ else 0)
