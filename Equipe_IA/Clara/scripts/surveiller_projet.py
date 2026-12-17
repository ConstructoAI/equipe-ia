# -*- coding: utf-8 -*-
"""Ce qui bouge dans les projets que Clara suit — pour son Monitor, en LECTURE seule, sans rien classer (la veille et le
classement sont à Eve, l'Adjointe).

    python scripts\\surveiller_projet.py              # les projets de projets_suivis.txt (un NNN par ligne)
    python scripts\\surveiller_projet.py 101 102      # ces projets-là (une Clara qui n'écrit pas projets_suivis.txt)
    python scripts\\surveiller_projet.py --une-fois   # l'état de départ, puis s'arrête (pour essayer)

Facultatif (CLAUDE.md de Clara, « Ton rythme ») : là où la personne du poste veut un suivi continu de ses projets, le
lancer par l'outil Monitor, timeout_ms 900000 (15 minutes), commande `python "scripts\\surveiller_projet.py" 2>&1`,
depuis le dossier de Clara ; à chaque expiration, le réarmer. Les contrôles de Clara, eux, ne dépendent pas de lui. Les
dossiers se trouvent par chemins_clara.py, depuis l'emplacement de ce script. Une ligne par changement, préfixée du
numéro du projet :
  - les fichiers, toutes les 60 s : 05. Communication (et ses sous-dossiers), 01. Plans, 02. Soumissions fournisseurs
    (et ses sections), 03. Soumission Client (nouveaux fichiers seulement : le fichier vivant, Clara le retouche) ;
  - la base, toutes les 300 s : les demandes de prix du projet (statut, suivi), ses soumissions client (révision, date
    de mise à jour), et la révision du calendrier.
"""
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
ICI = os.path.dirname(os.path.abspath(__file__))
CLARA = os.path.dirname(ICI)
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402
try:
    CLIENTS = chemins.dossier_clients(ICI)
except FileNotFoundError:
    CLIENTS = os.path.normpath(os.path.join(ICI, "..", "..", "..", "Dossier Clients"))
GESTION = chemins.gestion(ICI)
GENERAL = os.path.dirname(CLIENTS)
SUIVIS = os.path.join(CLARA, "projets_suivis.txt")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
SOUS = [("05. Communication", 1), ("01. Plans", 0), ("02. Soumissions fournisseurs", 1), ("03. Soumission Client", 0)]


def dire(texte):
    print(texte, flush=True)


def projets_demandes(args):
    nums = [a for a in args if re.fullmatch(r"\d{3}", a)]
    if not nums and os.path.exists(SUIVIS):
        with open(SUIVIS, encoding="utf-8-sig") as fh:
            nums = [l.strip() for l in fh if re.fullmatch(r"\d{3}", l.strip())]
    dossiers = {}
    for n in nums:
        trouves = [d for d in os.listdir(CLIENTS) if d.startswith(n + ". ") and os.path.isdir(os.path.join(CLIENTS, d))]
        if len(trouves) == 1:
            dossiers[n] = os.path.join(CLIENTS, trouves[0])
        else:
            dire("%s · ERREUR · dossier introuvable ou ambigu (%d trouvé(s))" % (n, len(trouves)))
    return dossiers


def instantane(dossiers):
    vu = {}
    for n, racine in dossiers.items():
        for sous, prof in SOUS:
            base = os.path.join(racine, sous)
            if not os.path.isdir(base):
                continue
            for e in os.scandir(base):
                if e.is_file():
                    vu[e.path] = (n, e.stat().st_mtime)
                elif e.is_dir() and prof >= 1:
                    try:
                        for e2 in os.scandir(e.path):
                            if e2.is_file():
                                vu[e2.path] = (n, e2.stat().st_mtime)
                    except OSError:
                        pass
    return vu


def lancer(args):
    r = subprocess.run([sys.executable] + args, cwd=GESTION, env=ENV, capture_output=True, text=True,
                       encoding="utf-8", timeout=170)
    return r.stdout


def etat_base(dossiers):
    e = {}
    for n in dossiers:
        cur = None
        for ligne in lancer([r"scripts\demandes_base.py", "liste", "--projet", n]).splitlines():
            m = re.match(r"\s+nº (\d+)\s+\S+", ligne)
            if m:
                cur = "%s · demande %s" % (n, m.group(1))
                e[cur] = " ".join(ligne.split())
            elif cur and ligne.strip().startswith("→"):
                e[cur] += " | suivi : " + ligne.strip()[1:].strip()
    for ligne in lancer([r"scripts\soumission_base.py", "liste"]).splitlines():
        m = re.match(r"\s+n° (\d+)\s+(\d{3})\s", ligne)
        if m and m.group(2) in dossiers:
            e["%s · soumission %s" % (m.group(2), m.group(1))] = " ".join(ligne.split())
    c = re.search(r"rev (\d+)", lancer([r"scripts\calendrier_en_ligne.py", "lire"]))
    if c:
        e["calendrier"] = "révision " + c.group(1)
    return e


def main():
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        return
    dossiers = projets_demandes(sys.argv[1:])
    if not dossiers:
        dire("SURVEILLANCE · aucun projet suivi (projets_suivis.txt vide) : rien à surveiller")
        return
    fichiers = instantane(dossiers)
    try:
        base = etat_base(dossiers)
    except Exception as ex:
        base = {}
        dire("ERREUR · lecture de la base au départ : %s" % ex)
    dire("SURVEILLANCE · en place pour %s : %d fichiers, %d éléments de la base"
         % (", ".join(sorted(dossiers)), len(fichiers), len(base)))
    if "--une-fois" in sys.argv:
        return
    dernier = time.time()
    while True:
        time.sleep(60)
        try:
            neuf = instantane(dossiers)
            for chemin, (n, mtime) in sorted(neuf.items()):
                rel = os.path.relpath(chemin, dossiers[n])
                if chemin not in fichiers:
                    dire("%s · NOUVEAU FICHIER · %s" % (n, rel))
                elif mtime != fichiers[chemin][1] and not rel.startswith("03. Soumission Client"):
                    dire("%s · FICHIER MODIFIÉ · %s" % (n, rel))
            for chemin in sorted(set(fichiers) - set(neuf)):
                n = fichiers[chemin][0]
                dire("%s · FICHIER RETIRÉ · %s" % (n, os.path.relpath(chemin, dossiers[n])))
            fichiers = neuf
        except Exception as ex:
            dire("ERREUR · fichiers : %s" % ex)
        if time.time() - dernier >= 300:
            dernier = time.time()
            try:
                b = etat_base(dossiers)
                for k in sorted(set(base) | set(b)):
                    if b.get(k) is not None and base.get(k) != b.get(k):
                        dire("BASE · %s : %s" % (k, b[k]))
                if b:
                    # Une lecture partielle (un projet en délai, une base lente) ne fait rien oublier : sans cette
                    # fusion, chaque élément revenu à la lecture suivante sortirait comme un changement. Une demande
                    # retirée reste donc connue ; elle n'est pas signalée non plus.
                    base.update(b)
            except Exception as ex:
                dire("ERREUR · base : %s" % ex)


if __name__ == "__main__":
    main()
