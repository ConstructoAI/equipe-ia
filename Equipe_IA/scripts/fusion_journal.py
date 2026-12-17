"""Fusionner dans JOURNAL.md les lignes que des copies en conflit de OneDrive sont seules à porter.

JOURNAL.md n'a qu'un écrivain, le poste qui mène (journal.py) ; une copie en conflit naît encore quand le même journal
est écrit sur deux ordinateurs avant que OneDrive ait synchronisé : OneDrive garde l'une des versions sous ce nom et
range l'autre à côté, sous « JOURNAL-<nom de l'ordinateur>….md » (« JOURNAL_<poste>-….md » pour le journal d'un
poste). Ce script recopie dans JOURNAL.md les seules lignes absentes, puis
met les copies fusionnées à la corbeille (jamais effacées pour de bon). Une copie de JOURNAL.md est d'abord mise de
côté, hors OneDrive (%LOCALAPPDATA%\\EquipeIA). La liste des copies en conflit, sans rien écrire : journal_conflits.py.

Ce qui se fusionne : les puces (« - … ») des blocs « ### Séance » et « ### En suspens » de chaque journée. Une puce se
compare sans sa case (« - [ ] » et « - [x] » valent la même ligne : un suspens coché ici n'est pas recopié décoché).
Les tableaux de « ### Courriels » se régénèrent : ils ne se fusionnent pas. Une journée absente de JOURNAL.md n'est
pas inventée : elle se dit, et sa copie reste.

    python scripts/fusion_journal.py                       # simulation : ce qui serait ajouté, copie par copie
    python scripts/fusion_journal.py --ecrire              # fusionne, puis met les copies fusionnées à la corbeille
    python scripts/fusion_journal.py --motif "JOURNAL-<POSTE>*.md"   # les copies d'un seul ordinateur
    python scripts/fusion_journal.py --motif "JOURNAL_<poste>-*.md"  # les copies du journal d'un poste
    python scripts/fusion_journal.py --sans-suspens-avant AAAA-MM-JJ   # les suspens plus vieux restent dans les copies
    python scripts/fusion_journal.py --ecrire --garder-copies          # fusionne sans toucher aux copies

Par défaut, le motif prend toutes les copies en conflit (« JOURNAL-*.md », dans le dossier de JOURNAL.md). Les mettre
à la corbeille est un geste en lot : il se confirme d'abord (règle 5).

Deux garde-fous : une puce dont les 60 premiers caractères sont déjà dans le même bloc est une version ANCIENNE d'une
ligne corrigée depuis : elle ne se recopie pas (sinon, un doublon) ; et --sans-suspens-avant laisse dans les copies
les suspens d'avant une date (des suivis devenus sans objet, qui se rouvriraient). Ce qui est écarté se dit, et reste
dans la copie mise de côté.
"""
import argparse
import datetime
import glob
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entreprise  # noqa: E402

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOURNAL = os.path.join(ICI, "JOURNAL.md")
CAVE = entreprise.dossier_local()  # %LOCALAPPDATA%\EquipeIA : hors OneDrive, propre au poste
RE_JOUR = re.compile(r"^## (\d{4}-\d{2}-\d{2})\b")
RE_BLOC = re.compile(r"^### (Séance|En suspens)\s*$")
RE_AUTRE = re.compile(r"^#{1,3} ")
RE_CASE = re.compile(r"^- \[[ xX]\] ")


def cle(ligne):
    """La ligne sans sa case ni ses espaces de fin : « - [x] A » et « - [ ] A » valent « A »."""
    t = ligne.rstrip()
    t = RE_CASE.sub("", t)
    if t.startswith("- "):
        t = t[2:]
    return t.strip()


def lire(chemin):
    with open(chemin, encoding="utf-8", newline="") as f:
        return f.read()


def blocs(texte):
    """{(jour, bloc): [puces]} et, pour JOURNAL.md, {(jour, bloc): index de la ligne après la dernière puce}."""
    lignes = texte.split("\n")
    puces, fin = {}, {}
    jour = bloc = None
    for i, l in enumerate(lignes):
        m = RE_JOUR.match(l)
        if m:
            jour, bloc = m.group(1), None
            continue
        m = RE_BLOC.match(l)
        if m and jour:
            bloc = m.group(1)
            puces.setdefault((jour, bloc), [])
            fin[(jour, bloc)] = i + 1
            continue
        if RE_AUTRE.match(l):
            bloc = None
            continue
        if jour and bloc:
            if l.startswith("- "):
                puces[(jour, bloc)].append(l.rstrip())
                fin[(jour, bloc)] = i + 1
            elif l.startswith("<!--") and not l.startswith("<!-- /"):
                # La balise d'ouverture seulement : la balise de fin (« <!-- /seance:… --> ») ne fait pas avancer le
                # point d'insertion, sinon les lignes fusionnées tomberaient hors du bloc.
                fin[(jour, bloc)] = max(fin[(jour, bloc)], i + 1)
    return lignes, puces, fin


def main():
    p = argparse.ArgumentParser(description="Fusionner dans JOURNAL.md les lignes des copies en conflit de OneDrive.")
    p.add_argument("--motif", default="JOURNAL-*.md",
                   help="les copies à fusionner, dans le dossier de JOURNAL.md (par défaut : toutes, « JOURNAL-*.md »)")
    p.add_argument("--ecrire", action="store_true")
    p.add_argument("--sans-suspens-avant", metavar="AAAA-MM-JJ", default="",
                   help="les suspens des journées d'avant cette date restent dans les copies")
    p.add_argument("--garder-copies", action="store_true",
                   help="fusionner sans mettre les copies à la corbeille (un lot : il se confirme d'abord, règle 5)")
    a = p.parse_args()

    copies = sorted(glob.glob(os.path.join(ICI, a.motif)), key=os.path.getmtime)
    copies = [c for c in copies if os.path.basename(c) != "JOURNAL.md"]
    texte = lire(JOURNAL)
    lignes, puces_j, fin_j = blocs(texte)
    connues = {k: {cle(x) for x in v} for k, v in puces_j.items()}

    a_ajouter = {}  # (jour, bloc) -> [puces], dans l'ordre de leur première copie
    deja = set()
    sans_jour = {}
    ecartees = {}
    for c in copies:
        _, puces_c, _ = blocs(lire(c))
        n = 0
        for k, v in puces_c.items():
            for x in v:
                cx = cle(x)
                if not cx or cx in connues.get(k, set()) or (k, cx) in deja:
                    continue
                if k not in puces_j:
                    sans_jour.setdefault(os.path.basename(c), set()).add(k)
                    continue
                if any(y[:60] == cx[:60] for y in connues.get(k, set())):
                    ecartees.setdefault("version ancienne d'une ligne corrigée", set()).add((k, cx[:90]))
                    continue
                if a.sans_suspens_avant and k[1] == "En suspens" and k[0] < a.sans_suspens_avant:
                    ecartees.setdefault("suspens d'avant le %s" % a.sans_suspens_avant, set()).add((k, cx[:90]))
                    continue
                deja.add((k, cx))
                a_ajouter.setdefault(k, []).append(x)
                n += 1
        print("%-40s %4d ligne(s) absente(s) de JOURNAL.md" % (os.path.basename(c), n))
    total = sum(len(v) for v in a_ajouter.values())
    print("\nEn tout : %d ligne(s) à ajouter, dans %d bloc(s) : %s" % (
        total, len(a_ajouter), ", ".join("%s %s (%d)" % (j, b, len(v)) for (j, b), v in sorted(a_ajouter.items()))))
    for c, ks in sans_jour.items():
        print("⚠ %s porte des journées absentes de JOURNAL.md, laissée telle quelle : %s" % (c, sorted(ks)))
    for motif, xs in ecartees.items():
        print("\nÉcartées (%s) : %d" % (motif, len(xs)))
        for (j, b), x in sorted(xs):
            print("   %s %-10s %s" % (j, b, x))
    if not a.ecrire:
        print("\nSIMULATION — rien n'est écrit. --ecrire pour fusionner, puis mettre les copies à la corbeille.")
        return 0

    os.makedirs(CAVE, exist_ok=True)
    copie = os.path.join(CAVE, "JOURNAL.avant-fusion-%s.md" % datetime.datetime.now().strftime("%Y%m%d-%H%M"))
    shutil.copy2(JOURNAL, copie)
    print("JOURNAL.md mis de côté :", copie)
    # Insérer du bas vers le haut, pour que les index restent justes.
    for k in sorted(a_ajouter, key=lambda k: fin_j[k], reverse=True):
        i = fin_j[k]
        lignes[i:i] = a_ajouter[k]
    if lire(JOURNAL) != texte:
        sys.exit("refus : JOURNAL.md a changé pendant la fusion ; relancer")
    with open(JOURNAL, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lignes))
    print("JOURNAL.md : %d ligne(s) ajoutée(s)." % total)
    if a.garder_copies:
        print("Les %d copie(s) restent en place (--garder-copies) ; les mettre à la corbeille se confirme d'abord."
              % len(copies))
        return 0
    from win32com.shell import shell, shellcon
    for c in copies:
        if os.path.basename(c) in sans_jour:
            continue
        r = shell.SHFileOperation((0, shellcon.FO_DELETE, c, None,
                                   shellcon.FOF_ALLOWUNDO | shellcon.FOF_NOCONFIRMATION | shellcon.FOF_SILENT, None, None))
        print("à la corbeille :" if r[0] == 0 else "ÉCHEC de la corbeille :", os.path.basename(c))
    return 0


if __name__ == "__main__":
    sys.exit(main())
