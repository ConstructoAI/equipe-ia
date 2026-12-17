"""journal_conflits.py — les lignes de JOURNAL.md perdues dans une copie en conflit de OneDrive.

JOURNAL.md n'a qu'un écrivain, le poste qui mène (journal.py) ; une copie en conflit naît encore quand il est écrit sur
deux ordinateurs avant que OneDrive ait synchronisé : OneDrive garde l'une des deux versions sous le nom JOURNAL.md et
range l'autre à côté, sous « JOURNAL-<POSTE>-<N>.md » (le nom de l'ordinateur). Les lignes que seule la copie porte
sont perdues pour le journal, sans un mot.

Ce script ne fait que LIRE : pour chaque copie en conflit récente, il liste
  - les lignes absentes de JOURNAL.md (à remettre par journal.py seance / suspens) ;
  - les suspens cochés dans la copie et encore ouverts dans JOURNAL.md (à recocher par journal.py suspens --fait).
Un suspens ouvert dans la copie et coché dans JOURNAL.md n'est pas signalé : c'est la suite normale.
Il n'efface jamais une copie : la ranger ou la supprimer se décide.

    python scripts/journal_conflits.py              # les copies d'aujourd'hui
    python scripts/journal_conflits.py --jours 3    # celles des 3 derniers jours

À lancer au contrôle des 30 minutes, ou dès qu'une écriture du journal dit « ATTENTION » (journal.py). Pour remettre
les lignes perdues d'un coup plutôt qu'une à une : fusion_journal.py (simulation, puis --ecrire).
"""
import argparse, datetime, glob, os, re, sys, time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOURNAL = os.path.join(RACINE, "JOURNAL.md")
CASE = re.compile(r"^(\s*- )\[( |x)\] (.*)$")


def lire(chemin, essais=20, pause=3):
    """Lire en attendant que OneDrive ait rapatrié le fichier (OSError 22)."""
    for essai in range(essais):
        try:
            with open(chemin, encoding="utf-8") as f:
                return f.read()
        except OSError:
            if essai == essais - 1:
                raise
            time.sleep(pause)


def entrees(txt):
    """La partie des journées (après <!-- entrees -->), ou tout le texte."""
    i = txt.find("<!-- entrees -->")
    return txt[i:] if i >= 0 else txt


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--jours", type=int, default=1, help="l'âge des copies regardées, en jours (1 : aujourd'hui)")
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    limite = datetime.datetime.combine(datetime.date.today() - datetime.timedelta(days=a.jours - 1),
                                       datetime.time.min).timestamp()
    copies = sorted((c for c in glob.glob(os.path.join(RACINE, "JOURNAL-*.md")) if os.path.getmtime(c) >= limite),
                    key=os.path.getmtime)
    if not copies:
        print("Aucune copie en conflit de JOURNAL.md depuis %s." % datetime.date.fromtimestamp(limite))
        return 0

    journal = lire(JOURNAL)
    lignes = set(journal.splitlines())
    # Une ligne remise après coup porte souvent une note en fin (« Ligne remise : … ») : elle compte comme présente
    # si JOURNAL.md a une ligne qui commence par ses 150 premiers caractères.
    debuts = {l[:150] for l in lignes if len(l) >= 150}
    total = 0
    for c in copies:
        quand = datetime.datetime.fromtimestamp(os.path.getmtime(c)).strftime("%Y-%m-%d %H:%M")
        perdues, recocher, jour = [], [], ""
        for l in entrees(lire(c)).splitlines():
            if l.startswith("## "):
                jour = l[3:13]
            if not l.strip() or l.startswith("<!--") or l in lignes or (len(l) >= 150 and l[:150] in debuts):
                continue
            m = CASE.match(l)
            if m:
                ouvert = "%s[ ] %s" % (m.group(1), m.group(3))
                coche = "%s[x] %s" % (m.group(1), m.group(3))
                if m.group(2) == " " and coche in lignes:
                    continue  # coché depuis : la suite normale
                if m.group(2) == "x" and ouvert in lignes:
                    recocher.append((jour, m.group(3)))
                    continue
            perdues.append((jour, l))
        print("== %s (copie du %s) : %d ligne(s) perdue(s), %d suspens à recocher"
              % (os.path.basename(c), quand, len(perdues), len(recocher)))
        for jour, l in perdues:
            print("   PERDUE  [%s] %s" % (jour, l[:220]))
        for jour, l in recocher:
            print("   RECOCHER [%s] %s" % (jour, l[:200]))
        total += len(perdues) + len(recocher)
    print("Rien à remettre." if total == 0 else
          "À remettre : journal.py seance / suspens (mot pour mot), puis suspens --fait pour les cochés.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
